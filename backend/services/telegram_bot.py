"""
Telegram Bot Listener (Long Polling) untuk MarketRadar.
Membuat bot Telegram (@MarketRadarIDBot) bisa membalas chat dan menjalankan perintah dasar:
- /start, /help  : Panduan perintah bot
- /status         : Status backend, database, dan scraper
- /cari <keyword> : Cari produk Tokopedia (alias: /tokopedia <keyword>)
- /tiktok <keyword>: Cari produk TikTok Shop
"""
import asyncio
import html
import os
import time
import httpx
import config  # pastikan .env dimuat lebih dulu
from database import SessionLocal
from models import SearchHistory, Product
from scraper.adapter import scrape_search
from services.quota import (
    DAILY_SEARCH_LIMIT,
    find_shared_daily_search,
    today_wib_str,
)

_bot_task: asyncio.Task | None = None
_chat_rate_log: dict[str, list[float]] = {}
_chat_daily_used: dict[str, int] = {}


def _get_chat_daily_remaining(chat_id: int | str) -> int:
    key = f"{chat_id}:{today_wib_str()}"
    used = _chat_daily_used.get(key, 0)
    return max(0, DAILY_SEARCH_LIMIT - used)


def _consume_chat_daily_quota(chat_id: int | str) -> None:
    key = f"{chat_id}:{today_wib_str()}"
    _chat_daily_used[key] = _chat_daily_used.get(key, 0) + 1


def _allow_chat_search(chat_id: int | str, limit: int = 5, window_sec: int = 60) -> bool:
    key = str(chat_id)
    now = time.time()
    recent = [t for t in _chat_rate_log.get(key, []) if now - t < window_sec]
    if len(recent) >= limit:
        _chat_rate_log[key] = recent
        return False
    recent.append(now)
    _chat_rate_log[key] = recent
    return True


def _get_token() -> str:
    return os.getenv("TELEGRAM_BOT_TOKEN", config.TELEGRAM_BOT_TOKEN or "").strip()


def _get_admin_chat_id() -> str:
    return os.getenv("TELEGRAM_ADMIN_CHAT_ID", config.TELEGRAM_ADMIN_CHAT_ID or "").strip()


def _is_configured() -> bool:
    tok = _get_token()
    return bool(tok) and "your_" not in tok.lower()


def _is_authorized(chat_id: int | str) -> bool:
    admin_id = _get_admin_chat_id()
    if not admin_id or "your_" in admin_id.lower():
        return True
    return str(chat_id) == str(admin_id)


async def _send_reply(client: httpx.AsyncClient, chat_id: int | str, text: str) -> None:
    tok = _get_token()
    url = f"https://api.telegram.org/bot{tok}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text[:4000],
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    try:
        resp = await client.post(url, json=payload, timeout=15.0)
        if resp.status_code != 200:
            print(f"[TelegramBot] sendMessage error {resp.status_code}: {resp.text[:200]}")
    except Exception as e:
        print(f"[TelegramBot] sendMessage failed: {e}")


def _format_products_reply(keyword: str, marketplace: str, res: dict) -> str:
    label = "TikTok Shop" if marketplace == "tiktok" else "Tokopedia"
    products = res.get("products") or []
    err = res.get("error")
    if not products:
        msg = err or "Tidak ada produk ditemukan."
        return (
            f"<b>Pencarian {html.escape(label)}</b>\n"
            f"Keyword: <code>{html.escape(keyword)}</code>\n\n"
            f"Gagal mengambil produk: {html.escape(str(msg))}"
        )

    lines = [
        f"<b>Hasil {html.escape(label)}</b> — <code>{html.escape(keyword)}</code> ({len(products)} produk)\n"
    ]
    for i, p in enumerate(products[:5], start=1):
        name = html.escape((p.get("name") or "Tanpa Nama")[:70])
        price = int(p.get("price") or 0)
        sold = int(p.get("sold_count") or 0)
        rating = p.get("rating") or 0
        shop = html.escape((p.get("shop_name") or "-")[:35])
        url = p.get("shopee_url") or ""
        if "shop-id.tokopedia.com" in url and p.get("name"):
            from urllib.parse import quote_plus
            url = f"https://www.tokopedia.com/search?q={quote_plus(p.get('name')[:80])}"
        elif "tiktok.com/view/product/" in url and p.get("name"):
            from urllib.parse import quote_plus
            url = f"https://www.tiktok.com/search?q={quote_plus(p.get('name')[:80])}"
        price_str = f"Rp {price:,}".replace(",", ".")
        entry = (
            f"{i}. <b>{name}</b>\n"
            f"   Harga: {price_str} | Terjual: {sold:,} | Rating: {rating} | Toko: {shop}"
        )
        if url:
            entry += f'\n   <a href="{html.escape(url, quote=True)}">Lihat Produk</a>'
        lines.append(entry)

    return "\n".join(lines)


def _get_status_reply() -> str:
    db = SessionLocal()
    try:
        total_searches = db.query(SearchHistory).count()
        total_products = db.query(Product).count()
    finally:
        db.close()

    return (
        "<b>Status MarketRadar</b>\n\n"
        f"• Backend: <b>Aktif</b>\n"
        f"• Riwayat Pencarian: <b>{total_searches}</b> keyword\n"
        f"• Total Produk Tersimpan: <b>{total_products:,}</b> produk\n\n"
        "<b>Marketplace:</b>\n"
        "• Tokopedia: Aktif (GraphQL)\n"
        "• TikTok Shop: Aktif (Apify)\n"
        "• Shopee: Diblokir anti-bot (403)"
    )


async def _handle_message(client: httpx.AsyncClient, message: dict) -> None:
    chat = message.get("chat") or {}
    chat_id = chat.get("id")
    text = (message.get("text") or "").strip()
    if not chat_id or not text:
        return

    cmd_lower = text.lower()
    parts = text.split(maxsplit=1)
    cmd = parts[0].lower().split("@")[0]
    arg = parts[1].strip() if len(parts) > 1 else ""

    if cmd in ("/start", "/help"):
        await _send_reply(
            client,
            chat_id,
            (
                "<b>Halo! MarketRadar Bot aktif.</b>\n\n"
                "Perintah yang tersedia:\n"
                "• <code>/cari &lt;keyword&gt;</code> — Cari 5 produk terlaris di Tokopedia\n"
                "• <code>/help</code> — Tampilkan panduan ini"
                + (
                    "\n\n<b>Perintah Admin:</b>\n"
                    "• <code>/status</code> — Cek status backend &amp; database\n"
                    "• <code>/tiktok &lt;keyword&gt;</code> — Cari 5 produk terlaris di TikTok Shop"
                    if _is_authorized(chat_id)
                    else ""
                )
            ),
        )
        return

    if cmd_lower in ("tes", "test", "ping", "hai", "halo", "hi"):
        await _send_reply(
            client,
            chat_id,
            "Bot <b>@MarketRadarIDBot</b> aktif dan siap! Ketik <code>/help</code> atau <code>/cari sepatu lari</code>.",
        )
        return

    if cmd in ("/status", "/tiktok") and not _is_authorized(chat_id):
        await _send_reply(
            client,
            chat_id,
            f"Perintah <code>{cmd}</code> khusus untuk admin.",
        )
        return

    if cmd == "/status":
        reply = await asyncio.to_thread(_get_status_reply)
        await _send_reply(client, chat_id, reply)
        return

    if cmd in ("/cari", "/tokopedia", "/tiktok"):
        if not arg:
            await _send_reply(
                client,
                chat_id,
                f"Masukkan kata kunci setelah perintah, contoh:\n<code>{cmd} sepatu lari</code>",
            )
            return

        if not _is_authorized(chat_id) and not _allow_chat_search(chat_id):
            await _send_reply(
                client,
                chat_id,
                "Terlalu banyak pencarian dalam 1 menit. Tunggu sebentar ya.",
            )
            return

        mp = "tiktok" if cmd == "/tiktok" else "tokopedia"
        label = "TikTok Shop" if mp == "tiktok" else "Tokopedia"

        # Cek shared daily cache dulu (0 kuota jika sudah ada di DB hari ini)
        db = SessionLocal()
        try:
            shared_search, shared_prods = find_shared_daily_search(db, arg, mp, "8", 5)
            if shared_search and shared_prods:
                cached_res = {
                    "products": [
                        {
                            "name": p.name,
                            "price": p.price,
                            "sold_count": p.sold_count,
                            "rating": p.rating,
                            "shop_name": p.shop_name,
                            "shopee_url": p.shopee_url,
                        }
                        for p in shared_prods[:5]
                    ],
                    "error": None,
                }
                reply = _format_products_reply(arg, mp, cached_res)
                await _send_reply(client, chat_id, reply)
                return
        finally:
            db.close()

        # Jika belum ada di DB hari ini, cek kuota harian 3x/hari untuk non-admin
        if not _is_authorized(chat_id) and _get_chat_daily_remaining(chat_id) <= 0:
            await _send_reply(
                client,
                chat_id,
                f"Batas riset keyword baru hari ini ({DAILY_SEARCH_LIMIT}/{DAILY_SEARCH_LIMIT}) sudah tercapai. Anda masih bisa mencari keyword yang sudah tersedia hari ini atau coba lagi besok.",
            )
            return

        await _send_reply(
            client,
            chat_id,
            f"Sedang mencari <code>{html.escape(arg)}</code> di {label}...",
        )
        res = await asyncio.to_thread(scrape_search, arg, 5, "8", mp)
        if not _is_authorized(chat_id) and (res.get("products") or []):
            _consume_chat_daily_quota(chat_id)
        reply = _format_products_reply(arg, mp, res)
        await _send_reply(client, chat_id, reply)
        return

    await _send_reply(
        client,
        chat_id,
        "Perintah belum dikenali. Ketik <code>/help</code> untuk melihat daftar perintah.",
    )


async def _poll_loop() -> None:
    tok = _get_token()
    base_url = f"https://api.telegram.org/bot{tok}"
    offset = 0
    startup_ts = int(time.time())
    print("[TelegramBot] Polling listener aktif.")

    async with httpx.AsyncClient(timeout=35.0) as client:
        while True:
            try:
                resp = await client.get(
                    f"{base_url}/getUpdates",
                    params={"offset": offset, "timeout": 25},
                )
                if resp.status_code != 200:
                    print(f"[TelegramBot] getUpdates HTTP {resp.status_code}: {resp.text[:150]}")
                    await asyncio.sleep(5)
                    continue

                data = resp.json()
                for upd in data.get("result") or []:
                    upd_id = upd.get("update_id", 0)
                    offset = max(offset, upd_id + 1)
                    msg = upd.get("message")
                    if not msg:
                        continue
                    # Lewati pesan lama sebelum server nyala (> 120 detik lalu)
                    if msg.get("date", 0) < startup_ts - 120:
                        continue
                    asyncio.create_task(_handle_message(client, msg))
            except asyncio.CancelledError:
                print("[TelegramBot] Polling listener dihentikan.")
                raise
            except Exception as e:
                print(f"[TelegramBot] Polling error: {e}")
                await asyncio.sleep(5)


def start_telegram_bot() -> None:
    global _bot_task
    if not _is_configured():
        print("[TelegramBot] Token belum dikonfigurasi, polling dilewati.")
        return
    if _bot_task is None or _bot_task.done():
        _bot_task = asyncio.create_task(_poll_loop())


async def stop_telegram_bot() -> None:
    global _bot_task
    if _bot_task and not _bot_task.done():
        _bot_task.cancel()
        try:
            await _bot_task
        except asyncio.CancelledError:
            pass
    _bot_task = None

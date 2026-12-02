"""
TikTok Shop Scraper - via Apify (`pratikdani/tiktok-shop-search-scraper`, country_code='ID').
Menggunakan rotasi token Apify + budget harian bersama dari shopee_scraper.
"""
import re
from concurrent.futures import ThreadPoolExecutor

from scraper.shopee_scraper import (
    APIFY_TIMEOUT_SECONDS,
    _alive_tokens,
    _blacklist_token,
    _get_token,
    _is_quota_error,
    _note_actor_run,
    _run_field,
    _send_quota_alert,
)

TIKTOK_SEARCH_ACTOR = "ukNOBkY1TUxHNE8os"


def _parse_price(val) -> int:
    """Parse 'Rp175.530' atau 'Rp209.23K' -> int Rupiah."""
    if not val:
        return 0
    if isinstance(val, (int, float)):
        return int(val)
    text = str(val).strip()
    upper = text.upper()
    if "K" in upper:
        m = re.search(r"([\d.,]+)", upper)
        if m:
            try:
                return int(float(m.group(1).replace(",", ".")) * 1000)
            except ValueError:
                pass
    digits = re.sub(r"[^\d]", "", text)
    return int(digits) if digits else 0


def _parse_compact_count(val) -> int:
    """Parse '264.84K' -> 264840, '1.2M' -> 1200000, '450' -> 450."""
    if not val:
        return 0
    if isinstance(val, (int, float)):
        return int(val)
    text = str(val).strip().upper().replace(",", "")
    m = re.search(r"([\d.]+)\s*([KMB]?)", text)
    if not m:
        return 0
    try:
        num = float(m.group(1))
    except ValueError:
        return 0
    suffix = m.group(2)
    if suffix == "K":
        return int(num * 1_000)
    if suffix == "M":
        return int(num * 1_000_000)
    if suffix == "B":
        return int(num * 1_000_000_000)
    return int(num)


def _parse_rating(val) -> float:
    try:
        r = float(str(val or 0).replace(",", "."))
        return round(min(max(r, 0.0), 5.0), 1)
    except (ValueError, TypeError):
        return 0.0


def _clean_title(title: str) -> str:
    if not title:
        return ""
    name = re.sub(r"<[^>]+>", "", str(title)).strip()
    return name[:80] + "..." if len(name) > 80 else name


def _calc_velocity(sold: int) -> str:
    if sold <= 0:
        return "+0.0%/jam"
    daily = sold / 30
    hourly = daily / 24
    pct = (hourly / max(daily, 1)) * 100
    return f"+{pct:.1f}%/jam"


def _step1_tiktok_search(keyword: str, limit: int) -> list:
    from apify_client import ApifyClient

    run_input = {
        "country_code": "ID",
        "keyword": keyword,
        "limit": 10,  # Actor ukNOBkY1TUxHNE8os membatasi limit <= 10
        "page": 1,
    }

    max_retries = max(len(_alive_tokens()), 1)
    last_error = None
    quota_failed = False

    for attempt in range(max_retries):
        try:
            token = _get_token()
        except RuntimeError as e:
            print(f"[TikTokSearch] {e}")
            _send_quota_alert(
                f"Semua token Apify habis kuota saat search TikTok Shop '{keyword}'."
            )
            return []

        client = ApifyClient(token)
        print(f"[TikTokSearch] Searching: '{keyword}' (limit={limit}) attempt={attempt+1} token=...{token[-8:]}")
        _note_actor_run()
        executor = ThreadPoolExecutor(max_workers=1)
        try:
            future = executor.submit(
                client.actor(TIKTOK_SEARCH_ACTOR).call,
                run_input=run_input,
                timeout_secs=APIFY_TIMEOUT_SECONDS,
            )
            run = future.result(timeout=APIFY_TIMEOUT_SECONDS + 10)
            run_status = str(_run_field(run, "status") or "").upper()
            ds_id = _run_field(run, "default_dataset_id")
            items = list(client.dataset(ds_id).iterate_items()) if ds_id else []
            if not items and run_status in ("FAILED", "TIMED-OUT", "ABORTED"):
                raise RuntimeError(f"TikTok Shop actor gagal (status={run_status})")
            print(f"[TikTokSearch] Got {len(items)} products")
            return items
        except Exception as e:
            last_error = e
            err_msg = str(e)
            print(f"[TikTokSearch] Attempt {attempt+1} failed: {err_msg[:120]}")
            if _is_quota_error(err_msg):
                quota_failed = True
                _blacklist_token(token, err_msg)
                continue
            raise
        finally:
            executor.shutdown(wait=False)

    print(f"[TikTokSearch] All {max_retries} tokens failed. Last error: {last_error}")
    if quota_failed:
        _send_quota_alert(f"Semua token Apify gagal karena KUOTA saat search TikTok Shop '{keyword}'.")
    return []


def _map_tiktok_product(item: dict) -> dict:
    pid = str(item.get("product_id") or "")
    name = _clean_title(item.get("product_name") or item.get("product_title") or "")
    price = (
        _parse_price(item.get("real_price"))
        or _parse_price(item.get("min_price"))
        or _parse_price(item.get("avg_price"))
    )
    sold = _parse_compact_count(item.get("total_sale_cnt") or item.get("total_sale_30d_cnt"))
    rating = _parse_rating(item.get("product_rating"))
    reviews = _parse_compact_count(item.get("review_count"))

    seller = item.get("seller") or {}
    shop_name = str(seller.get("seller_name") or "TikTok Shop")[:255]
    seller_id = str(seller.get("seller_id") or "")

    img = str(item.get("cover_url") or "").strip()
    if not img:
        for prop in (item.get("sale_props") or []):
            for val in (prop.get("sale_prop_values") or []):
                if val.get("image"):
                    img = str(val["image"]).strip()
                    break
            if img:
                break

    product_url = f"https://www.tiktok.com/view/product/{pid}" if pid else ""
    shop_url = f"https://www.tiktok.com/shop/store/{seller_id}" if seller_id else ""

    return {
        "name": name,
        "title": name,
        "price": price,
        "sold_count": sold,
        "sold": f"{sold} terjual",
        "rating": rating,
        "review_count": reviews,
        "shop_name": shop_name,
        "image_url": img,
        "shopee_url": product_url,
        "product_url": product_url,
        "shop_url": shop_url,
        "velocity": _calc_velocity(sold),
        "description": str(item.get("categories") or ""),
        "marketplace": "tiktok",
    }


def scrape_search_tiktok(keyword: str, user_limit: int = 10, sort_by: str = "default") -> dict:
    """Cari produk TikTok Shop Indonesia via Apify. Return format standar MarketRadar."""
    safe_limit = min(max(user_limit, 1), 20)
    empty = {
        "products": [],
        "metrics": {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"},
        "reviews": [],
        "keyword": keyword,
    }
    try:
        raw_items = _step1_tiktok_search(keyword, safe_limit)
        if not raw_items:
            return {**empty, "error": "Tidak ada produk ditemukan dari TikTok Shop."}

        products = [_map_tiktok_product(it) for it in raw_items if it.get("product_name") or it.get("product_title")]

        if sort_by == "8":
            products.sort(key=lambda p: p.get("sold_count", 0) or 0, reverse=True)
        elif sort_by == "5":
            products.sort(key=lambda p: (p.get("rating", 0) or 0, p.get("review_count", 0) or 0), reverse=True)
        elif sort_by == "best":
            for p in products:
                s = p.get("sold_count", 0) or 0
                r = p.get("rating", 0) or 0
                rv = p.get("review_count", 0) or 0
                p["_score"] = round((s * 0.4) + (r * 20 * 0.3) + (rv * 0.3), 2)
            products.sort(key=lambda p: p.get("_score", 0), reverse=True)
            for p in products:
                p.pop("_score", None)

        products = products[:safe_limit]

        total_sold = sum(p.get("sold_count", 0) or 0 for p in products)
        prices = [p.get("price", 0) or 0 for p in products if p.get("price", 0) > 0]
        avg_price = sum(prices) // len(prices) if prices else 0

        metrics = {
            "total_products": len(products),
            "avg_price": avg_price,
            "market_volume": str(total_sold),
            "top_velocity": _calc_velocity(total_sold // max(len(products), 1)),
        }
        print(f"[TikTokOK] {len(products)} products")
        return {"products": products, "metrics": metrics, "reviews": [], "error": None, "keyword": keyword}
    except Exception as e:
        print(f"[TikTokError] {e}")
        return {**empty, "error": f"Gagal mengambil data TikTok Shop: {e}"}

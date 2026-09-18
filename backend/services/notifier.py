"""
Notifier Service - Telegram Bot Alert untuk MarketRadar
Mengirim notifikasi error/alert ke admin via Telegram Bot API.
"""
import os
import httpx
from datetime import datetime, timezone


TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_ADMIN_CHAT_ID = os.getenv("TELEGRAM_ADMIN_CHAT_ID", "")


def send_admin_alert(error_type: str, details: str) -> bool:
    """
    Kirim pesan Markdown rapi ke Telegram Bot API.
    Return True jika berhasil, False jika gagal atau token belum dikonfigurasi.
    """
    if not TELEGRAM_BOT_TOKEN or "your_" in TELEGRAM_BOT_TOKEN.lower():
        print(f"[NOTIFIER] Telegram token not configured. Alert skipped: [{error_type}] {details[:100]}")
        return False

    if not TELEGRAM_ADMIN_CHAT_ID or "your_" in TELEGRAM_ADMIN_CHAT_ID.lower():
        print(f"[NOTIFIER] Telegram chat ID not configured. Alert skipped: [{error_type}] {details[:100]}")
        return False

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    message = (
        f"*🚨 MarketRadar Alert*\n\n"
        f"*Tipe Error:* `{error_type}`\n"
        f"*Waktu:* `{timestamp}`\n\n"
        f"*Detail:*\n```\n{details[:1000]}\n```\n\n"
        f"_Automatic alert from MarketRadar Backend_"
    )

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_ADMIN_CHAT_ID,
        "text": message,
        "parse_mode": "Markdown",
    }

    try:
        with httpx.Client(timeout=10.0) as client:
            resp = client.post(url, json=payload)
            if resp.status_code == 200:
                print(f"[NOTIFIER] Alert sent successfully: [{error_type}]")
                return True
            else:
                print(f"[NOTIFIER] Telegram API error {resp.status_code}: {resp.text[:200]}")
                return False
    except Exception as e:
        print(f"[NOTIFIER] Failed to send alert: {e}")
        return False

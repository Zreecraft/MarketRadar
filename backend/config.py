import os
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'marketradar.db')}"
DATABASE_URL_ASYNC = f"sqlite+aiosqlite:///{os.path.join(BASE_DIR, 'marketradar.db')}"

SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7

SHOPEE_BASE_URL = "https://shopee.co.id"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

SCRAPER_API_KEY = os.getenv("SCRAPER_API_KEY", "")

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_ADMIN_CHAT_ID = os.getenv("TELEGRAM_ADMIN_CHAT_ID", "")

# Semua token Apify (termasuk token lama)
APIFY_TOKENS = []
for i in range(1, 6):
    t = os.getenv(f"APIFY_TOKEN_SHOPEE_{i}", "")
    if t:
        APIFY_TOKENS.append(t)
# Tambah token lama juga
_old_token = os.getenv("APIFY_API_TOKEN", "")
if _old_token and _old_token not in APIFY_TOKENS:
    APIFY_TOKENS.append(_old_token)
_topo_token = os.getenv("APIFY_TOKEN_TOPO", "")
if _topo_token and _topo_token not in APIFY_TOKENS:
    APIFY_TOKENS.append(_topo_token)

# Backward compat
APIFY_TOKEN_TOPO = APIFY_TOKENS[0] if APIFY_TOKENS else ""
SHOPEE_TOKENS = APIFY_TOKENS[:]

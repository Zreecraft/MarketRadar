import os
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

_default_sqlite = f"sqlite:///{os.path.join(BASE_DIR, 'marketradar.db')}"
_raw_db_url = os.getenv("DATABASE_URL", "").strip()
if _raw_db_url.startswith("postgres://"):
    _raw_db_url = "postgresql://" + _raw_db_url[len("postgres://"):]
DATABASE_URL = _raw_db_url or _default_sqlite
IS_SQLITE = DATABASE_URL.startswith("sqlite")
DATABASE_URL_ASYNC = (
    f"sqlite+aiosqlite:///{os.path.join(BASE_DIR, 'marketradar.db')}"
    if IS_SQLITE
    else DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://", 1)
)

SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production")
if SECRET_KEY in ("change-me-in-production", "marketradar-super-secret-key-2024-change-in-production"):
    print("[Config] PERINGATAN: SECRET_KEY masih memakai nilai default! Ganti di .env sebelum production.")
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

# --- Scrape gateway (Fase A+): concurrency, budget, rate limit ---
MAX_TOKO_CONCURRENCY = int(os.getenv("MAX_TOKO_CONCURRENCY", "2"))
MAX_SHOPEE_CONCURRENCY = int(os.getenv("MAX_SHOPEE_CONCURRENCY", "3"))
# Detik maksimum menunggu giliran sebelum balik "server ramai"
SCRAPE_QUEUE_TIMEOUT = float(os.getenv("SCRAPE_QUEUE_TIMEOUT", "45"))
# Pencarian maks per user per menit
USER_RATE_LIMIT_PER_MIN = int(os.getenv("USER_RATE_LIMIT_PER_MIN", "10"))
# TTL detail produk di product_cache (jam)
SHOPEE_DETAIL_TTL_HOURS = float(os.getenv("SHOPEE_DETAIL_TTL_HOURS", "6"))
# Budget actor Apify per hari (0 = tanpa batas)
APIFY_DAILY_BUDGET = int(os.getenv("APIFY_DAILY_BUDGET", "500"))
# Fraksi budget yang memicu peringatan (0.8 = 80%)
APIFY_DAILY_WARN = float(os.getenv("APIFY_DAILY_WARN", "0.8"))
# Jitter antar-user auto-crawl (detik) supaya banyak user di jam sama tidak menumpuk
SYNC_JITTER_MAX_SECONDS = int(os.getenv("SYNC_JITTER_MAX_SECONDS", "10"))

# --- Google OAuth & SMTP (opsional untuk Login Google & Lupa Sandi) ---
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "").strip()
SMTP_HOST = os.getenv("SMTP_HOST", "").strip()
SMTP_PORT = int(os.getenv("SMTP_PORT", "587") or 587)
SMTP_USER = os.getenv("SMTP_USER", "").strip()
SMTP_PASS = os.getenv("SMTP_PASS", "").strip()
SMTP_FROM = os.getenv("SMTP_FROM", "").strip() or SMTP_USER

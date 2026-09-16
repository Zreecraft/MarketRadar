import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'marketradar.db')}"
DATABASE_URL_ASYNC = f"sqlite+aiosqlite:///{os.path.join(BASE_DIR, 'marketradar.db')}"

SECRET_KEY = "marketradar-super-secret-key-2024-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7

SHOPEE_BASE_URL = "https://shopee.co.id"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

# ScraperAPI - daftar gratis di https://www.scraperapi.com/
# Free tier: 5000 requests/bulan
SCRAPER_API_KEY = os.getenv("SCRAPER_API_KEY", "81523b10034eeaf066a08afb28004d0d")

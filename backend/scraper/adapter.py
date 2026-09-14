"""
Scraper Adapter - Interface untuk semua engine scraping.
Saat ini pakai Mock Scraper. Nanti tinggal ganti ke Scraper API / SeleniumBase.
"""
import os

# Mode: "mock" atau "live"
# Ganti ke "live" saat Scraper API sudah siap
SCRAPE_MODE = os.getenv("SCRAPE_MODE", "mock")


def get_scraper():
    """Return scraper function berdasarkan mode."""
    if SCRAPE_MODE == "live":
        try:
            from scraper.shopee import scrape_products
            return scrape_products
        except ImportError:
            pass

    # Default: pakai mock
    from services.mock_scraper import scrape_products
    return scrape_products


def scrape_products(keyword: str, max_products: int = 20) -> dict:
    """
    Interface utama untuk scraping.
    Output JSON:
    {
        "products": [...],
        "metrics": {"total_products": int, "avg_price": int, "market_volume": str, "top_velocity": str},
        "error": str | None
    }
    """
    scraper = get_scraper()
    return scraper(keyword, max_products)

"""
Scraper Adapter - 2 Actor Apify untuk MarketRadar
1. Search Scraper (shahidirfan/Tokopedia-Search-Scraper) - search results
2. Review Scraper (shahidirfan/Tokopedia-Reviews-Scraper) - on-demand reviews

product_url digunakan sebagai Primary Key untuk menghubungkan data antar scraper.
"""
import os
import re
from dotenv import load_dotenv
from services.mock_scraper import dynamic_scrape, _calc_velocity

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

APIFY_TOKEN = os.getenv("APIFY_API_TOKEN", "")

SEARCH_ACTOR = "qQffz2jfaf98kLf6k"
REVIEW_ACTOR = "xEjq9meAezEptW9Ox"


def _clean_product_url(url: str) -> str:
    """Hapus query parameters dari product URL."""
    return url.split("?")[0] if url else url


def scrape_search(keyword: str, max_products: int = 10) -> dict:
    """
    Search Scraper - ambil hasil pencarian dari Tokopedia.
    Return: {products: [...], metrics: {...}, error: str|None, keyword: str}
    """
    try:
        from apify_client import ApifyClient

        print(f"[SearchScraper] Searching: '{keyword}'")
        client = ApifyClient(APIFY_TOKEN)

        search_url = f"https://www.tokopedia.com/search?st=&q={keyword.replace(' ', '+')}&srp_component_id=02.01.00.00&srp_page_id=&srp_page_title=&navsource="

        run_input = {
            "startUrl": search_url,
            "keyword": keyword,
            "results_wanted": min(max_products, 10),
            "max_pages": 1,
            "proxyConfiguration": {"useApifyProxy": False},
        }

        run = client.actor(SEARCH_ACTOR).call(run_input=run_input)

        products = []
        for item in client.dataset(run.default_dataset_id).iterate_items():
            raw_title = item.get("title") or item.get("name")
            if not raw_title:
                continue

            raw_price = str(item.get("price", "0"))
            clean_price = int(re.sub(r"[^\d]", "", raw_price) or 0)

            raw_sold = str(item.get("sold_count") or item.get("sold") or "0")
            clean_sold = _parse_sold(raw_sold)

            raw_rating = item.get("rating")
            try:
                rating = float(raw_rating) if raw_rating else 0.0
            except (ValueError, TypeError):
                rating = 0.0

            raw_review = item.get("review_count") or item.get("review") or 0
            try:
                review_count = int(raw_review) if raw_review else 0
            except (ValueError, TypeError):
                review_count = 0

            img = item.get("image_url") or item.get("image") or ""
            if not img and item.get("image_urls"):
                imgs = item["image_urls"]
                if isinstance(imgs, list) and len(imgs) > 0:
                    img = imgs[0]

            product_url = item.get("product_url") or item.get("url") or ""
            clean_url = _clean_product_url(product_url)
            shop_name = item.get("shop_name") or "Tokopedia Store"
            shop_url = item.get("shop_url") or f"https://www.tokopedia.com/{shop_name.lower().replace(' ', '-')}"

            products.append({
                "name": str(raw_title)[:500],
                "title": str(raw_title)[:500],
                "price": clean_price,
                "sold_count": clean_sold,
                "sold": f"{clean_sold} terjual",
                "rating": round(min(max(rating, 0), 5), 1),
                "review_count": review_count,
                "shop_name": str(shop_name)[:255],
                "image_url": str(img),
                "shopee_url": clean_url,
                "product_url": clean_url,
                "shop_url": str(shop_url),
                "velocity": _calc_velocity(clean_sold),
                "description": "",
            })

            if len(products) >= max_products:
                break

        if products:
            total_sold = sum(p["sold_count"] for p in products)
            avg_price = sum(p["price"] for p in products) // len(products)
            velocities = [float(p["velocity"].replace("%/jam", "")) for p in products if p["velocity"]]
            top_vel = max(velocities) if velocities else 0

            metrics = {
                "total_products": len(products),
                "avg_price": avg_price,
                "market_volume": str(total_sold),
                "top_velocity": f"+{top_vel:.1f}%",
            }

            print(f"[SearchScraper] OK: {len(products)} produk")
            return {"products": products, "metrics": metrics, "error": None, "keyword": keyword}

        print(f"[SearchScraper] No products found")
        return {"products": [], "metrics": {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"}, "error": "Tidak ada produk ditemukan", "keyword": keyword}

    except Exception as e:
        error_msg = f"Apify Error: {str(e)}"
        print(f"[SearchScraper] {error_msg}")
        return {"products": [], "metrics": {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"}, "error": error_msg, "keyword": keyword}


def scrape_reviews(product_url: str, max_reviews: int = 10) -> list:
    """
    Review Scraper - ambil ulasan produk dari Tokopedia (on-demand).
    Return: [{username, rating, comment}, ...]
    """
    if not product_url or "tokopedia.com" not in product_url:
        return []

    try:
        from apify_client import ApifyClient

        clean_url = _clean_product_url(product_url)
        print(f"[ReviewScraper] Fetching: {clean_url[:80]}...")
        client = ApifyClient(APIFY_TOKEN)

        run_input = {
            "product_url": clean_url,
            "product_id": "",
            "results_wanted": 10,
            "max_pages": 2,
            "sort_by": "create_time desc",
        }

        run = client.actor(REVIEW_ACTOR).call(run_input=run_input)

        reviews = []
        items = list(client.dataset(run.default_dataset_id).iterate_items())[:10]
        for item in items:
            username = item.get("buyer_name") or item.get("username") or "Anonymous"
            raw_rating = item.get("rating") or item.get("score") or 0
            try:
                review_rating = float(raw_rating)
            except (ValueError, TypeError):
                review_rating = 0
            comment = item.get("review_text") or item.get("comment") or ""

            reviews.append({
                "username": str(username)[:255],
                "rating": review_rating,
                "comment": str(comment)[:2000],
            })

            if len(reviews) >= max_reviews:
                break

        print(f"[ReviewScraper] OK: {len(reviews)} reviews")
        return reviews

    except Exception as e:
        print(f"[ReviewScraper] Error: {e}")
        return []


def scrape_products(keyword: str, max_products: int = 10) -> dict:
    """Interface utama - scrape search results."""
    return scrape_search(keyword, max_products)


def _parse_sold(raw: str) -> int:
    """Parse sold count: '1,2rb terjual' -> 1200, '500+ terjual' -> 500"""
    text = raw.lower().replace("terjual", "").replace("+", "").strip()
    if not text or text == "0":
        return 0
    if "rb" in text:
        num = text.replace("rb", "").strip().replace(",", ".")
        try:
            return int(float(num) * 1000)
        except ValueError:
            return 0
    if "jt" in text:
        num = text.replace("jt", "").strip().replace(",", ".")
        try:
            return int(float(num) * 1000000)
        except ValueError:
            return 0
    cleaned = re.sub(r"[^\d]", "", text)
    return int(cleaned) if cleaned else 0

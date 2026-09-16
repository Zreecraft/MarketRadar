"""
Scraper Adapter - Apify Real-Time + Dynamic Mock Fallback
1. Coba scraping real Tokopedia via Apify Actor
2. Jika gagal, fallback ke Dynamic Mock Engine
"""
import os
import re
import random
from services.mock_scraper import dynamic_scrape, _calc_velocity

APIFY_TOKEN = os.getenv("APIFY_API_TOKEN", "apify_api_SIU9jAco3u3jgnuhJOZeomzKWOzNhq10cRx3")
APIFY_ACTOR_ID = "qQffz2jfaf98kLf6k"


def scrape_products(keyword: str, max_products: int = 20) -> dict:
    """
    Interface utama scraping.
    1. Coba Apify real-time scraping Tokopedia
    2. Jika gagal, fallback ke dynamic mock generator
    """
    # Step 1: Coba Apify real-time
    try:
        from apify_client import ApifyClient

        print(f"[Apify] Scraping Tokopedia untuk: '{keyword}'")
        client = ApifyClient(APIFY_TOKEN)

        start_url = f"https://www.tokopedia.com/search?st=&q={keyword.replace(' ', '+')}&srp_component_id=02.01.00.00&srp_page_id=&srp_page_title=&navsource="

        run_input = {
            "startUrl": start_url,
            "keyword": keyword,
            "results_wanted": min(max_products, 10),
            "max_pages": 1,
            "proxyConfiguration": {"useApifyProxy": False},
        }

        run = client.actor(APIFY_ACTOR_ID).call(run_input=run_input)

        products = []
        for item in client.dataset(run.default_dataset_id).iterate_items():
            # 1. Title
            raw_title = item.get("title")
            if not raw_title:
                continue

            # 2. Price - clean "Rp199.900" -> 199900
            raw_price = str(item.get("price", "0"))
            clean_price = int(re.sub(r"[^\d]", "", raw_price) or 0)

            # 3. Sold - clean "1,2rb terjual" -> 1200
            raw_sold = str(item.get("sold_count", "0"))
            clean_sold = _parse_sold(raw_sold)

            # 4. Rating
            raw_rating = item.get("rating")
            try:
                rating = float(raw_rating) if raw_rating else round(random.uniform(4.0, 5.0), 1)
            except (ValueError, TypeError):
                rating = round(random.uniform(4.0, 5.0), 1)

            # 4b. Review count
            raw_review = item.get("review_count") or item.get("review") or item.get("countReview") or 0
            try:
                review_count = int(raw_review) if raw_review else 0
            except (ValueError, TypeError):
                review_count = 0

            # 4c. Description
            description = item.get("description") or item.get("short_description") or item.get("product_description") or ""

            # 5. Image
            img = item.get("image_url") or ""
            if not img and item.get("image_urls"):
                imgs = item["image_urls"]
                if isinstance(imgs, list) and len(imgs) > 0:
                    img = imgs[0]

            # 6. URLs
            product_url = item.get("product_url") or ""
            shop_name = item.get("shop_name") or "Tokopedia Store"
            shop_url = item.get("shop_url") or f"https://www.tokopedia.com/{shop_name.lower().replace(' ', '-')}"

            # 6b. Generate description if empty
            if not description:
                description = f"{raw_title} dari {shop_name}. Harga Rp{clean_price:,}. Rating {rating:.1f} dari {review_count} ulasan."

            # 6c. Generate specs from product name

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
                "shopee_url": str(product_url),
                "shop_url": str(shop_url),
                "product_url": str(product_url),
                "original_url": str(product_url),
                "velocity": _calc_velocity(clean_sold),
                "description": str(description)[:2000] if description else "",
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

            print(f"[Apify] Berhasil: {len(products)} produk real Tokopedia!")
            return {"products": products, "metrics": metrics, "error": None, "keyword": keyword}

        print(f"[Apify] Tidak ada produk ditemukan, fallback ke mock")

    except Exception as e:
        print(f"[Apify Error] {e}")

    # Step 2: Fallback ke Dynamic Mock
    print(f"[Fallback] Dynamic mock untuk: {keyword}")
    return dynamic_scrape(keyword, max_products)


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

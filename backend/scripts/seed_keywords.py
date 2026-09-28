"""
Seeder Script - Scrape real data untuk 5 keywords dari Tokopedia + Shopee
Jalankan: python scripts/seed_keywords.py
"""
import sys
import os
import time
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from scraper.adapter import scrape_search
from database import SessionLocal, engine
from models import Base, SearchHistory, Product, Review

KEYWORDS = [
    "Articulated Flexi 3D",
    "Clicker Keychain",
    "Impossible Pyramid 3D",
    "Dummy 13 Action Figure",
    "Katana Lipat 3D",
]

PRODUCT_LIMIT = 15
REVIEW_LIMIT = 40
MAX_RETRIES = 3
RETRY_DELAYS = [2, 4, 8]


def ensure_tables():
    Base.metadata.create_all(bind=engine)


def seed_keyword(keyword: str, db) -> dict:
    """Scrape 1 keyword dari Tokopedia + Shopee, simpan ke DB."""
    result = {"keyword": keyword, "products": 0, "reviews": 0, "error": None}

    for attempt in range(MAX_RETRIES):
        try:
            print(f"\n[Seed] [{attempt+1}/{MAX_RETRIES}] Scraping: '{keyword}' (all marketplaces)")

            scrape_result = scrape_search(
                keyword=keyword,
                user_limit=PRODUCT_LIMIT,
                sort_by="default",
                marketplace="all",
            )

            products = scrape_result.get("products", [])
            reviews = scrape_result.get("reviews", [])
            error = scrape_result.get("error")

            if error:
                print(f"[Seed] Warning: {error}")

            if not products:
                delay = RETRY_DELAYS[attempt] if attempt < len(RETRY_DELAYS) else RETRY_DELAYS[-1]
                print(f"[Seed] No products found, retry in {delay}s...")
                time.sleep(delay)
                continue

            search_record = SearchHistory(
                user_id=1,
                keyword=keyword,
                category="Semua Kategori",
                segment="Semua Segmen",
                product_count=len(products),
                total_products=len(products),
                avg_price=sum(p.get("price", 0) for p in products) // max(len(products), 1),
                market_volume=str(sum(p.get("sold_count", 0) for p in products)),
                top_velocity="+0%",
                sort_by="default",
                marketplace="all",
            )
            db.add(search_record)
            db.commit()
            db.refresh(search_record)

            saved = 0
            for p in products:
                try:
                    product = Product(
                        search_id=search_record.id,
                        name=p.get("name", "") or "",
                        price=p.get("price", 0) or 0,
                        sold_count=p.get("sold_count", 0) or 0,
                        rating=p.get("rating", 0) or 0,
                        review_count=p.get("review_count", 0) or 0,
                        shop_name=p.get("shop_name", "") or "",
                        image_url=p.get("image_url", "") or "",
                        shopee_url=p.get("shopee_url", "") or "",
                        velocity=p.get("velocity", "0%/jam") or "0%/jam",
                        description=p.get("description", "") or "",
                        marketplace=p.get("marketplace", "tokopedia") or "tokopedia",
                    )
                    db.add(product)
                    saved += 1
                except Exception as e:
                    print(f"[Seed] Error saving product: {e}")
            db.commit()

            saved_reviews = 0
            if reviews and products:
                for rv in reviews:
                    if not rv.get("comment") and not rv.get("rating"):
                        continue
                    try:
                        db.add(Review(
                            product_id=search_record.id,
                            username=rv.get("username", "Anonymous"),
                            rating=rv.get("rating", 0),
                            comment=rv.get("comment", ""),
                            created_at=__import__("datetime").datetime.now(__import__("datetime").timezone.utc),
                        ))
                        saved_reviews += 1
                    except Exception:
                        pass
                db.commit()

            result["products"] = saved
            result["reviews"] = saved_reviews
            result["error"] = error

            topo = len([p for p in products if p.get("marketplace") == "tokopedia"])
            shopee = len([p for p in products if p.get("marketplace") == "shopee"])
            print(f"[Seed] OK: '{keyword}' - {saved} products ({topo} Toko + {shopee} Shopee), {saved_reviews} reviews")
            return result

        except Exception as e:
            delay = RETRY_DELAYS[attempt] if attempt < len(RETRY_DELAYS) else RETRY_DELAYS[-1]
            print(f"[Seed] Error: {e}, retry in {delay}s...")
            time.sleep(delay)

    result["error"] = f"Failed after {MAX_RETRIES} retries"
    print(f"[Seed] FAILED: '{keyword}' after {MAX_RETRIES} retries")
    return result


def main():
    print("=" * 60)
    print("MARKETRADAR SEEDER - Real Data Seeding")
    print(f"Keywords: {len(KEYWORDS)}")
    print(f"Products per keyword: {PRODUCT_LIMIT} Tokopedia + {PRODUCT_LIMIT} Shopee")
    print(f"Max reviews per product: {REVIEW_LIMIT}")
    print("=" * 60)

    ensure_tables()
    db = SessionLocal()

    results = []
    for i, keyword in enumerate(KEYWORDS):
        print(f"\n{'='*60}")
        print(f"[{i+1}/{len(KEYWORDS)}] Keyword: '{keyword}'")
        print(f"{'='*60}")

        result = seed_keyword(keyword, db)
        results.append(result)

        if i < len(KEYWORDS) - 1:
            print(f"\n[Seed] Waiting 3s before next keyword...")
            time.sleep(3)

    db.close()

    print(f"\n{'='*60}")
    print("SEEDING COMPLETE")
    print(f"{'='*60}")
    total_products = sum(r["products"] for r in results)
    total_reviews = sum(r["reviews"] for r in results)
    failed = [r["keyword"] for r in results if r.get("error")]

    print(f"Total products: {total_products}")
    print(f"Total reviews: {total_reviews}")
    if failed:
        print(f"Failed keywords: {', '.join(failed)}")
    else:
        print("All keywords seeded successfully!")

    print(f"\nResults:")
    for r in results:
        status = "OK" if not r.get("error") else f"ERROR: {r['error']}"
        print(f"  {r['keyword']}: {r['products']} products, {r['reviews']} reviews - {status}")


if __name__ == "__main__":
    main()

"""Fetch Tokopedia reviews untuk semua products yang eligible"""
import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from scraper.adapter import scrape_product_reviews
from database import SessionLocal
from models import Product, Review, SearchHistory
from datetime import datetime, timezone

db = SessionLocal()

# Ambil semua Tokopedia products yang punya sold > 0
products = db.query(Product).filter(
    Product.marketplace == 'tokopedia',
    Product.sold_count > 0
).all()

print(f"Tokopedia products with sold>0: {len(products)}")

eligible = [p for p in products if not db.query(Review).filter(Review.product_id == p.id).first()]
print(f"Products without reviews yet: {len(eligible)}")

updated = 0
for i, p in enumerate(eligible[:30]):
    print(f"  [{i+1}/{min(len(eligible), 30)}] {p.name[:40]}...", end=" ")
    try:
        reviews = scrape_product_reviews(p.shopee_url, limit=5)
        if reviews:
            for r in reviews:
                try:
                    created = datetime.fromisoformat(r["created_at"]) if r.get("created_at") else datetime.now(timezone.utc)
                except:
                    created = datetime.now(timezone.utc)
                db.add(Review(
                    product_id=p.id,
                    username=r.get("username", "Anonymous"),
                    rating=r.get("rating", 0),
                    comment=r.get("comment", ""),
                    created_at=created,
                ))
            p.review_count = len(reviews)
            updated += 1
            print(f"{len(reviews)} reviews")
        else:
            print("0 reviews")
    except Exception as e:
        print(f"Error: {e}")
    
    time.sleep(1)

db.commit()

# Update review_count for all products
for p in db.query(Product).filter(Product.marketplace == 'tokopedia').all():
    count = db.query(Review).filter(Review.product_id == p.id).count()
    p.review_count = count
db.commit()

db.close()
print(f"\nDone! Updated {updated} products with reviews")

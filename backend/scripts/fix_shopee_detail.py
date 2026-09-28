"""Fix Shopee sold=0 - Update dengan data detail"""
import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from scraper.shopee_scraper import _step2_detail_with_reviews, _fix_url, _parse_int
from database import SessionLocal
from models import Product, SearchHistory

db = SessionLocal()

keywords_to_fix = ['Articulated Flexi 3D', 'Impossible Pyramid 3D', 'Katana Lipat 3D']

for kw in keywords_to_fix:
    print(f"\n{'='*60}")
    print(f"Fixing: {kw}")
    print(f"{'='*60}")
    
    s = db.query(SearchHistory).filter(
        SearchHistory.keyword == kw, SearchHistory.marketplace == 'all'
    ).order_by(SearchHistory.id.desc()).first()
    
    if not s:
        continue
    
    shopee_products = db.query(Product).filter(
        Product.search_id == s.id,
        Product.marketplace == 'shopee'
    ).all()
    
    sold_zero = [p for p in shopee_products if (p.sold_count or 0) == 0]
    print(f"  Products with sold=0: {len(sold_zero)}/{len(shopee_products)}")
    
    if not sold_zero:
        print(f"  All done!")
        continue
    
    urls = [p.shopee_url for p in sold_zero if p.shopee_url]
    
    # Process in batches of 5
    for batch_start in range(0, len(urls), 5):
        batch = urls[batch_start:batch_start+5]
        print(f"  Batch {batch_start//5 + 1}: {len(batch)} products...")
        
        try:
            details, _ = _step2_detail_with_reviews(batch, max_reviews=1)
            
            for p in sold_zero[batch_start:batch_start+5]:
                url = p.shopee_url
                if not url:
                    continue
                
                for d_url, detail in details.items():
                    d_sold = _parse_int(detail.get("sold") or detail.get("historicalSold"))
                    d_shop = detail.get("shopName") or ""
                    d_stock = _parse_int(detail.get("stock"))
                    d_rating = detail.get("rating")
                    
                    if d_sold > 0:
                        p.sold_count = d_sold
                    if d_shop and d_shop != "Shopee Store":
                        p.shop_name = d_shop
                    if d_stock > 0:
                        p.stock = d_stock
                    if d_rating and p.rating == 0:
                        from scraper.shopee_scraper import _parse_float
                        p.rating = _parse_float(d_rating)
            
            db.commit()
            print(f"    Updated!")
            
        except Exception as e:
            print(f"    Error: {e}")
        
        time.sleep(2)

db.close()
print(f"\nDone!")

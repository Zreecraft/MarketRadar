"""Re-scrape untuk refresh expired image URLs"""
import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from scraper.adapter import scrape_search
from database import SessionLocal
from models import Product, SearchHistory

db = SessionLocal()

keywords = ['Articulated Flexi 3D', 'Clicker Keychain', 'Impossible Pyramid 3D', 'Dummy 13 Action Figure', 'Katana Lipat 3D']

for kw in keywords:
    print(f'\nRe-scraping: {kw}')
    
    s = db.query(SearchHistory).filter(
        SearchHistory.keyword == kw, SearchHistory.marketplace == 'all'
    ).order_by(SearchHistory.id.desc()).first()
    
    if not s:
        print(f'  Not found')
        continue
    
    try:
        result = scrape_search(kw, 15, 'default', 'all')
        new_products = result.get('products', [])
        
        existing = db.query(Product).filter(Product.search_id == s.id).all()
        existing_map = {p.shopee_url: p for p in existing}
        
        updated = 0
        for p_data in new_products:
            url = p_data.get('shopee_url', '')
            if url in existing_map:
                p = existing_map[url]
                new_img = p_data.get('image_url', '')
                if new_img and new_img != p.image_url:
                    p.image_url = new_img
                    updated += 1
        
        db.commit()
        print(f'  Updated {updated} image URLs')
        
    except Exception as e:
        print(f'  Error: {e}')
    
    time.sleep(2)

db.close()
print('\nDone!')

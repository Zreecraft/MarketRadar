from scraper.adapter import scrape_product_reviews
url = "https://www.tokopedia.com/eseskomputertasikmalaya/headset-fantech-whg03-studio-wireless-virtual-7-1-sound-multi-platform-gaming-headset-1734335552324666460"
print(f"Testing reviews for: {url[:80]}...")
reviews = scrape_product_reviews(url, limit=3)
print(f"Reviews returned: {len(reviews)}")
if reviews:
    for i, r in enumerate(reviews[:3]):
        print(f"  Review {i+1}: rating={r.get('rating')}, username={r.get('username')}, comment={r.get('comment', '')[:60]}")
else:
    print("No reviews returned")

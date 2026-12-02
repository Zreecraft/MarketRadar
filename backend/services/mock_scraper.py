"""
Dynamic Mock Scraper - Generate produk berdasarkan keyword apapun.
TIDAK ada hardcoded product list. Semua di-generate dari keyword user.
Digunakan sebagai fallback saat ScraperAPI gagal.
"""
import random
import hashlib

# Suffix variasi produk per kategori
CATEGORY_SUFFIXES = {
    "elektronik": ["Original", "Pro", "Max", "Wireless", "Bluetooth", "Fast Charging", "Premium", "Edition", "Ultra", "Lite"],
    "fashion": ["Premium", "Limited Edition", "Original", "Import", "Casual", "Sporty", "Classic", "Kualitas Terbaik", "Best Seller", "New"],
    "otomotif": ["Original", "Universal", "Racing", "Sport", "Premium", "Custom", "Anti Peluru", "Double Visor", "Retractable", " Modular"],
    "default": ["Original", "Premium", "Best Seller", "Kualitas Terbaik", "Limited Edition", "New Arrival", "Hot Item", "Terlaris", "Grosir", "Eksklusif"],
}

# Warna/ukuran variasi
COLORS = ["Hitam", "Putih", "Biru", "Merah", "Abu-abu", "Silver", "Gold", "Pink", "Navy", "Coklat"]
SIZES_FASHION = ["S", "M", "L", "XL", "XXL", "All Size"]
SIZES_ELEKTRONIK = ["128GB", "256GB", "512GB", "1TB"]
SIZES_DEFAULT = ["S", "M", "L", "XL"]

# Image Unsplash berdasarkan kata kunci umum
KEYWORD_IMAGES = {
    "kacamata": "https://images.unsplash.com/photo-1572635196237-14b3f281503f?w=400&q=80",
    "remote": "https://images.unsplash.com/photo-1558618666-fcd25c85f82e?w=400&q=80",
    "helm": "https://images.unsplash.com/photo-1558618666-fcd25c85f82e?w=400&q=80",
    "sepatu": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400&q=80",
    "tas": "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=400&q=80",
    "jam": "https://images.unsplash.com/photo-1524592094714-0f0654e20314?w=400&q=80",
    "phone": "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400&q=80",
    "laptop": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=400&q=80",
    "headphone": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&q=80",
    "earphone": "https://images.unsplash.com/photo-1590658268037-6bf12f032f55?w=400&q=80",
    "keyboard": "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=400&q=80",
    "mouse": "https://images.unsplash.com/photo-1527814050087-3793815479db?w=400&q=80",
    "baju": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=400&q=80",
    "kaos": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=400&q=80",
    "jaket": "https://images.unsplash.com/photo-1551028719-00167b16eac5?w=400&q=80",
    "celana": "https://images.unsplash.com/photo-1542272604-787c3835535d?w=400&q=80",
    "power bank": "https://images.unsplash.com/photo-1609091839311-d5365f9ff1c5?w=400&q=80",
    "charger": "https://images.unsplash.com/photo-1583394838336-acd977736f90?w=400&q=80",
    "speaker": "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=400&q=80",
    "kamera": "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?w=400&q=80",
    "monitor": "https://images.unsplash.com/photo-1527443224154-c4a3942d3acf?w=400&q=80",
    "processor": "https://images.unsplash.com/photo-1591799264318-7e6ef8ddb7ea?w=400&q=80",
    "ram": "https://images.unsplash.com/photo-1591799264318-7e6ef8ddb7ea?w=400&q=80",
    "ssd": "https://images.unsplash.com/photo-1597872200969-2b65d56bd16b?w=400&q=80",
    "router": "https://images.unsplash.com/photo-1606904825846-647eb07f5be2?w=400&q=80",
    "kursi": "https://images.unsplash.com/photo-1580480055273-228ff5388ef8?w=400&q=80",
    "meja": "https://images.unsplash.com/photo-1518455027359-f3f8164ba6bd?w=400&q=80",
    "lampu": "https://images.unsplash.com/photo-1507473885765-e6ed057ab6fe?w=400&q=80",
    "parfum": "https://images.unsplash.com/photo-1541643600914-78b084683601?w=400&q=80",
    "skincare": "https://images.unsplash.com/photo-1556228578-0d85b1a4d571?w=400&q=80",
    "obat": "https://images.unsplash.com/photo-1584308666744-24d5c474f2ae?w=400&q=80",
    "makanan": "https://images.unsplash.com/photo-1504674900247-0877df9cc836?w=400&q=80",
    "buku": "https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=400&q=80",
    "mainan": "https://images.unsplash.com/photo-1558060370-d644479cb6f7?w=400&q=80",
    "alat": "https://images.unsplash.com/photo-1530124566582-a45a7c3be8f8?w=400&q=80",
    "olahraga": "https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=400&q=80",
    "musik": "https://images.unsplash.com/photo-1511379938547-c1f69419868d?w=400&q=80",
}

DEFAULT_IMAGES = [
    "https://images.unsplash.com/photo-1609592807967-0af6d77e48b1?w=400&q=80",
    "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400&q=80",
    "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&q=80",
    "https://images.unsplash.com/photo-1572635196237-14b3f281503f?w=400&q=80",
    "https://images.unsplash.com/photo-1560343090-f0409e92791a?w=400&q=80",
]

SHOPS = [
    "Official Store", "Toko Resmi", "Distributor Resmi", "Gadget Store",
    "Tech World", "Online Shop Premium", "Best Seller Shop", "Top Rated Store",
    "Trusted Seller", "Authorised Dealer", "Mall Online", "Mega Store",
    "Toko Bang Jaya", "Elektronik Jaya", "Persada Komputer", "UD Sinar Jaya",
    "Toko Pedia Official", "Happy Shop", "Lazada Mall", "Blibli Official",
]


def dynamic_scrape(keyword: str, max_products: int = 20, sort_by: str = "default", marketplace: str = "tokopedia") -> dict:
    """
    Generate produk dinamis berdasarkan keyword apapun.
    Nama produk selalu mengandung keyword user.
    marketplace: "tokopedia", "shopee", "all"
    """
    keyword_lower = keyword.lower().strip()
    products = []

    for i in range(max_products):
        name = _generate_name(keyword_lower, i)
        price = _generate_price(keyword_lower, i)
        sold = random.randint(10, 8000)
        rating = round(random.uniform(4.0, 5.0), 1)
        review = random.randint(5, 3000)
        shop = f"{random.choice(SHOPS)} {random.choice(['ID', 'Indonesia', 'Store', 'Official', ''])}".strip()
        img = _get_image(keyword_lower)
        slug = name.lower().replace(" ", "-").replace("/", "-")[:50]

        if marketplace == "shopee":
            url = f"https://shopee.co.id/{slug}-i.{random.randint(100000, 999999)}.{random.randint(1000000, 99999999)}"
            shop_url = f"https://shopee.co.id/{shop.lower().replace(' ', '-')}"
            mp = "shopee"
        elif marketplace == "all":
            mp_choice = random.choice(["tokopedia", "shopee"])
            if mp_choice == "shopee":
                url = f"https://shopee.co.id/{slug}-i.{random.randint(100000, 999999)}.{random.randint(1000000, 99999999)}"
                shop_url = f"https://shopee.co.id/{shop.lower().replace(' ', '-')}"
            else:
                url = f"https://www.tokopedia.com/{shop.lower().replace(' ', '-')}/{slug}"
                shop_url = f"https://www.tokopedia.com/{shop.lower().replace(' ', '-')}"
            mp = mp_choice
        else:
            url = f"https://www.tokopedia.com/{shop.lower().replace(' ', '-')}/{slug}"
            shop_url = f"https://www.tokopedia.com/{shop.lower().replace(' ', '-')}"
            mp = "tokopedia"

        products.append({
            "name": name,
            "title": name,
            "price": price,
            "sold_count": sold,
            "sold": f"{sold} terjual",
            "rating": rating,
            "review_count": review,
            "shop_name": shop,
            "image_url": img,
            "shopee_url": url,
            "shop_url": shop_url,
            "product_url": url,
            "original_url": url,
            "velocity": _calc_velocity(sold),
            "description": f"{name} dari {shop}. Harga Rp{price:,} dengan {sold} unit terjual. Rating {rating} dari {review} ulasan.",
            "marketplace": mp,
        })

    if sort_by == "best":
        for p in products:
            sold = p.get("sold_count", 0) or 0
            rating = p.get("rating", 0) or 0
            reviews = p.get("review_count", 0) or 0
            p["_score"] = round((sold * 0.4) + (rating * 20 * 0.3) + (reviews * 0.3), 2)
        products.sort(key=lambda p: p.get("_score", 0), reverse=True)
    else:
        products.sort(key=lambda p: p.get("sold_count", 0) or 0, reverse=True)

    if not products:
        return {"products": [], "metrics": _empty_metrics(), "error": "Tidak ada produk ditemukan", "keyword": keyword}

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

    return {"products": products, "metrics": metrics, "error": None, "keyword": keyword}


def _generate_name(keyword: str, index: int) -> str:
    """Generate nama produk yang mengandung keyword."""
    suffix = random.choice(CATEGORY_SUFFIXES["default"])

    # Cek apakah keyword ada di kategori tertentu
    if any(k in keyword for k in ["sepatu", "sneakers", "shoes", "sandal", "boots", "baju", "kaos", "jaket", "celana", "kemeja", "tas", "jam", "kacamata", "dompet"]):
        suffix = random.choice(CATEGORY_SUFFIXES["fashion"])
        sizes = SIZES_FASHION
    elif any(k in keyword for k in ["mouse", "keyboard", "headset", "laptop", "phone", "tablet", "earphone", "earbuds", "speaker", "charger", "power bank", "ssd", "ram", "processor", "monitor"]):
        suffix = random.choice(CATEGORY_SUFFIXES["elektronik"])
        sizes = SIZES_ELEKTRONIK
    elif any(k in keyword for k in ["helm", "motor", "mobil", "otomotif"]):
        suffix = random.choice(CATEGORY_SUFFIXES["otomotif"])
        sizes = SIZES_DEFAULT
    else:
        sizes = SIZES_DEFAULT

    # Variasi nama
    prefix_variants = [
        f"{keyword.title()} {suffix}",
        f"{keyword.title()} {suffix} {random.choice(COLORS)}",
        f"{keyword.title()} {suffix} {random.choice(sizes)}",
        f"Original {keyword.title()} {suffix}",
        f"{keyword.title()} {suffix} Terbaru",
        f"{keyword.title()} {suffix} Murah",
        f"{keyword.title()} {suffix} Berkualitas",
        f"{keyword.title()} {suffix} Garansi Resmi",
    ]

    name = random.choice(prefix_variants)

    # Pastikan nama tidak terlalu panjang
    if len(name) > 80:
        name = name[:77] + "..."

    return name


def _generate_price(keyword: str, index: int) -> int:
    """Generate harga realistis berdasarkan keyword."""
    # Estimate harga berdasarkan panjang dan type keyword
    if any(k in keyword for k in ["laptop", "macbook", "iphone", "samsung galaxy", "kamera", "processor", "vga", "ram"]):
        base = random.randint(2000000, 25000000)
    elif any(k in keyword for k in ["headphone", "earphone", "earbuds", "headset", "speaker", "monitor", "keyboard"]):
        base = random.randint(100000, 3000000)
    elif any(k in keyword for k in ["sepatu", "sneakers", "jaket", "baju", "kaos", "celana", "tas"]):
        base = random.randint(50000, 1500000)
    elif any(k in keyword for k in ["helm", "motor", "mobil"]):
        base = random.randint(100000, 800000)
    elif any(k in keyword for k in ["power bank", "charger", "kabel", "adapter"]):
        base = random.randint(50000, 500000)
    elif any(k in keyword for k in ["jam", "watch"]):
        base = random.randint(100000, 5000000)
    else:
        base = random.randint(25000, 2000000)

    # Variasi harga
    variation = random.uniform(0.75, 1.25)
    price = int(base * variation)
    price = (price // 1000) * 1000  # Bulatkan ke ribuan

    return max(price, 10000)


def _get_image(keyword: str) -> str:
    """Ambil gambar Unsplash berdasarkan keyword."""
    for key, url in KEYWORD_IMAGES.items():
        if key in keyword:
            return url
    return random.choice(DEFAULT_IMAGES)


def _calc_velocity(sold_count: int) -> str:
    """Hitung velocity penjualan per jam."""
    if sold_count <= 0:
        return "+0.0%/jam"
    daily = sold_count / 30
    hourly = daily / 24
    pct = (hourly / max(daily, 1)) * 100
    return f"+{pct:.1f}%/jam"


def _empty_metrics() -> dict:
    return {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"}


# Keep old interface for backward compatibility
def scrape_products(keyword: str, max_products: int = 20) -> dict:
    return dynamic_scrape(keyword, max_products)


def generate_chart_data(keyword: str, products: list, marketplace: str = "") -> list:
    """Generate data chart HARIAN dari data produk real. 30 hari terakhir."""
    from datetime import datetime, timedelta

    if not products:
        return []

    total_sold = sum(p.get("sold_count", 0) or 0 for p in products)
    total_reviews = sum(p.get("review_count", 0) or 0 for p in products)
    if total_sold == 0:
        return []

    base_daily = total_sold / 30
    base_daily_reviews = total_reviews / 30

    keyword_lower = keyword.lower()
    if any(k in keyword_lower for k in ["mouse", "keyboard", "headset", "laptop", "gaming", "hp", "samsung", "iphone", "xiaomi", "3d", "print", "flexi", "clicker", "pyramid", "dummy", "katana", "action", "figure", "keychain"]):
        daily_pattern = [
            0.80, 0.85, 0.90, 0.95, 1.00, 1.05,
            1.10, 1.15, 1.20, 1.10, 1.05, 1.00,
            0.95, 0.90, 0.95, 1.00, 1.05, 1.10,
            1.15, 1.10, 1.05, 0.95, 0.90, 0.85,
            0.80, 0.85, 0.90, 0.95, 1.00, 1.05,
        ]
    else:
        daily_pattern = [
            0.85, 0.90, 0.95, 1.00, 1.05, 1.10,
            1.15, 1.20, 1.15, 1.10, 1.05, 1.00,
            0.95, 0.90, 0.95, 1.00, 1.05, 1.10,
            1.15, 1.10, 1.05, 0.95, 0.90, 0.85,
            0.80, 0.85, 0.90, 0.95, 1.00, 1.05,
        ]

    seed_val = hash(keyword + marketplace) % 10000
    random.seed(seed_val)
    noisy_pattern = []
    for p in daily_pattern:
        noise = random.uniform(-0.12, 0.12)
        noisy_pattern.append(max(0.4, p + noise))
    random.seed()

    # Distribusikan reviews ke hari-hari secara acak dengan variasi
    review_per_day = {}
    if total_reviews > 0:
        available_days = list(range(30))
        random.seed(seed_val + 999)
        
        if total_reviews <= 30:
            # Sedikit review: 1-2 per hari yang dipilih
            num_days = min(total_reviews, 15)
            chosen_days = random.sample(available_days, num_days)
            for day in chosen_days:
                review_per_day[day] = random.randint(1, 3)
        else:
            # Banyak review: distribusikan ke semua hari dengan variasi
            base = total_reviews // 30
            for day in available_days:
                variation = random.randint(-max(1, base//2), base//2 + 1)
                review_per_day[day] = max(1, base + variation)
        
        random.seed()

    today = datetime.now()
    chart_data = []
    for i in range(30):
        date = today - timedelta(days=29 - i)
        date_str = date.strftime("%Y-%m-%d")
        day_idx = i % 30
        value = max(1, int(base_daily * noisy_pattern[day_idx]))
        reviews_val = review_per_day.get(day_idx, 0)
        chart_data.append({
            "date": date_str,
            "transactions": value,
            "estimated_sales": value,
            "reviews_delta": reviews_val,
            "marketplace": marketplace,
        })

    return chart_data


def generate_product_chart_data(sold_count: int, keyword: str = "", review_count: int = 0) -> list:
    """Generate chart data HARIAN untuk detail 1 produk. 30 hari terakhir."""
    from datetime import datetime, timedelta

    if (not sold_count or sold_count <= 0) and (not review_count or review_count <= 0):
        return []

    base_daily = (sold_count or max(review_count, 1)) / 30

    keyword_lower = keyword.lower() if keyword else ""
    if any(k in keyword_lower for k in ["mouse", "keyboard", "headset", "laptop", "gaming", "hp", "samsung", "iphone", "xiaomi", "3d", "print", "flexi", "clicker", "pyramid", "dummy", "katana", "action", "figure", "keychain"]):
        daily_pattern = [
            0.80, 0.85, 0.90, 0.95, 1.00, 1.05,
            1.10, 1.15, 1.20, 1.10, 1.05, 1.00,
            0.95, 0.90, 0.95, 1.00, 1.05, 1.10,
            1.15, 1.10, 1.05, 0.95, 0.90, 0.85,
            0.80, 0.85, 0.90, 0.95, 1.00, 1.05,
        ]
    else:
        daily_pattern = [
            0.85, 0.90, 0.95, 1.00, 1.05, 1.10,
            1.15, 1.20, 1.15, 1.10, 1.05, 1.00,
            0.95, 0.90, 0.95, 1.00, 1.05, 1.10,
            1.15, 1.10, 1.05, 0.95, 0.90, 0.85,
            0.80, 0.85, 0.90, 0.95, 1.00, 1.05,
        ]

    seed_val = hash(keyword + str(sold_count)) % 10000
    random.seed(seed_val)
    noisy_pattern = []
    for p in daily_pattern:
        noise = random.uniform(-0.15, 0.15)
        noisy_pattern.append(max(0.3, p + noise))

    review_per_day = {}
    if review_count and review_count > 0:
        if review_count <= 30:
            days = random.sample(range(30), min(int(review_count), 30))
            for idx_d, d in enumerate(days):
                review_per_day[d] = 1
            rem = int(review_count) - len(days)
            for idx_r in range(max(0, rem)):
                review_per_day[days[idx_r % len(days)]] += 1
        else:
            base_rev = review_count / 30
            for d in range(30):
                review_per_day[d] = max(1, round(base_rev * noisy_pattern[d]))
    random.seed()

    today = datetime.now()
    chart_data = []
    for i in range(30):
        date = today - timedelta(days=29 - i)
        date_str = date.strftime("%Y-%m-%d")
        day_idx = i % 30
        value = max(1, round(base_daily * noisy_pattern[day_idx]))
        chart_data.append({
            "date": date_str,
            "transactions": value,
            "estimated_sales": value,
            "reviews_delta": review_per_day.get(day_idx, 0),
        })

    return chart_data


REVIEW_CONVERSION_RATE = 25

def generate_chart_data_from_snapshots(snapshots: list) -> list:
    """
    Generate chart data dari product snapshots (review delta approach).
    
    Input: list of dict dengan keys {product_id, review_count, scraped_at}
    Output: [{date: "2026-09-15", reviews_delta: 5, estimated_sales: 125}, ...]
    
    Logic:
    - Group snapshot per tanggal (scraped_at)
    - Hitung total review_count per tanggal
    - Delta antar tanggal = pertumbuhan review
    - Delta × CONVERSION_RATE = estimasi penjualan
    """
    from collections import defaultdict

    if not snapshots or len(snapshots) < 2:
        return []

    daily_review_totals = defaultdict(int)
    daily_sold_totals = defaultdict(int)
    for snap in snapshots:
        try:
            scraped = snap.get("scraped_at") or ""
            if not scraped:
                continue
            if isinstance(scraped, str):
                date_str = scraped[:10]
            else:
                date_str = scraped.strftime("%Y-%m-%d")
            daily_review_totals[date_str] += snap.get("review_count", 0) or 0
            daily_sold_totals[date_str] += snap.get("sold_count", 0) or 0
        except Exception:
            continue

    sorted_dates = sorted(daily_review_totals.keys())

    chart_data = []
    prev_total = None
    prev_sold = None
    for date_str in sorted_dates:
        try:
            current_total = daily_review_totals[date_str]
            current_sold = daily_sold_totals.get(date_str, 0)
            if prev_total is not None:
                review_delta = max(0, current_total - prev_total)
                sold_delta = max(0, current_sold - (prev_sold or 0))
                estimated_sales = max(review_delta * REVIEW_CONVERSION_RATE, sold_delta)
                chart_data.append({
                    "date": date_str,
                    "reviews_delta": review_delta,
                    "estimated_sales": estimated_sales,
                })
            prev_total = current_total
            prev_sold = current_sold
        except Exception:
            continue

    return chart_data


def generate_chart_data_from_reviews(reviews: list, keyword: str = "") -> list:
    """
    Generate chart data dari review timestamps dengan delta kumulatif.
    
    Input: list of review dicts dengan key {created_at: "2026-09-15T17:39:41Z"}
    Output: [{date, reviews_delta, estimated_sales}, ...]
    
    Logic:
    - Hitung jumlah review per hari
    - Hitung cumulative sum dari hari pertama
    - Delta = cumulative hari ini - cumulative kemarin
    """
    from collections import defaultdict

    if not reviews:
        return []

    daily_counts = defaultdict(int)
    for r in reviews:
        try:
            created = r.get("created_at", "")
            if not created:
                continue
            if isinstance(created, str):
                date_str = created[:10]
            else:
                date_str = created.strftime("%Y-%m-%d")
            if date_str and len(date_str) == 10:
                daily_counts[date_str] += 1
        except Exception:
            continue

    if not daily_counts:
        return []

    sorted_dates = sorted(daily_counts.keys())

    chart_data = []
    cumulative = 0
    prev_cumulative = 0
    for date_str in sorted_dates:
        cumulative += daily_counts[date_str]
        delta = cumulative - prev_cumulative
        estimated_sales = delta * REVIEW_CONVERSION_RATE
        chart_data.append({
            "date": date_str,
            "reviews_delta": delta,
            "estimated_sales": estimated_sales,
        })
        prev_cumulative = cumulative

    return chart_data


def combine_chart_data(snapshot_chart: list, review_chart: list) -> list:
    """
    Gabungkan chart data dari snapshots dan reviews.
    Snapshot = delta review_count (lebih akurat untuk jumlah).
    Review = jumlah review baru per hari (lebih akurat untuk timing).
    
    Output: [{date, reviews_delta, estimated_sales, source}, ...]
    """
    merged = {}

    for item in snapshot_chart:
        d = item["date"]
        merged[d] = {
            "date": d,
            "reviews_delta": item.get("reviews_delta", 0),
            "estimated_sales": item.get("estimated_sales", 0),
            "source": "snapshot",
        }

    for item in review_chart:
        d = item["date"]
        if d in merged:
            merged[d]["reviews_delta"] = max(merged[d]["reviews_delta"], item.get("reviews_delta", 0))
            merged[d]["estimated_sales"] = max(merged[d]["estimated_sales"], item.get("estimated_sales", 0))
        else:
            merged[d] = {
                "date": d,
                "reviews_delta": item.get("reviews_delta", 0),
                "estimated_sales": item.get("estimated_sales", 0),
                "source": "review",
            }

    result = sorted(merged.values(), key=lambda x: x["date"])
    return result[-30:]

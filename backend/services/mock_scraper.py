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


def dynamic_scrape(keyword: str, max_products: int = 20) -> dict:
    """
    Generate produk dinamis berdasarkan keyword apapun.
    Nama produk selalu mengandung keyword user.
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
        url = f"https://www.tokopedia.com/{shop.lower().replace(' ', '-')}/{slug}"
        shop_url = f"https://www.tokopedia.com/{shop.lower().replace(' ', '-')}"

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
        })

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


def generate_chart_data(keyword: str, products: list) -> list:
    """Generate data chart realistis berdasarkan keyword dan produk."""
    import math

    hours = [
        "00:00", "01:00", "02:00", "03:00", "04:00", "05:00",
        "06:00", "07:00", "08:00", "09:00", "10:00", "11:00",
        "12:00", "13:00", "14:00", "15:00", "16:00", "17:00",
        "18:00", "19:00", "20:00", "21:00", "22:00", "23:00",
    ]

    total_sold = sum(p.get("sold_count", 0) for p in products) if products else 1000
    base_hourly = total_sold / 30 / 24

    keyword_lower = keyword.lower()
    if any(k in keyword_lower for k in ["mouse", "keyboard", "headset", "laptop", "gaming", "hp", "samsung", "iphone", "xiaomi"]):
        base_pattern = [
            0.08, 0.04, 0.02, 0.02, 0.03, 0.06,
            0.12, 0.25, 0.40, 0.55, 0.70, 0.80,
            0.90, 0.75, 0.60, 0.55, 0.65, 0.85,
            1.20, 1.10, 0.95, 0.60, 0.35, 0.15,
        ]
    elif any(k in keyword_lower for k in ["sepatu", "sandal", "fashion", "baju", "kaos", "jaket", "tas"]):
        base_pattern = [
            0.10, 0.06, 0.03, 0.02, 0.04, 0.08,
            0.15, 0.35, 0.55, 0.75, 0.90, 0.95,
            1.00, 0.85, 0.70, 0.60, 0.75, 0.90,
            1.05, 0.85, 0.65, 0.45, 0.25, 0.12,
        ]
    elif any(k in keyword_lower for k in ["helm", "motor", "mobil", "otomotif"]):
        base_pattern = [
            0.07, 0.04, 0.02, 0.02, 0.03, 0.06,
            0.20, 0.45, 0.70, 0.80, 0.75, 0.65,
            0.60, 0.55, 0.50, 0.55, 0.75, 1.10,
            1.15, 0.95, 0.70, 0.45, 0.25, 0.12,
        ]
    elif any(k in keyword_lower for k in ["jam", "watch"]):
        base_pattern = [
            0.06, 0.03, 0.02, 0.02, 0.03, 0.05,
            0.10, 0.20, 0.35, 0.50, 0.65, 0.85,
            1.10, 1.05, 0.95, 0.80, 0.70, 0.65,
            0.75, 0.70, 0.55, 0.35, 0.20, 0.10,
        ]
    else:
        base_pattern = [
            0.09, 0.05, 0.03, 0.02, 0.04, 0.07,
            0.14, 0.30, 0.48, 0.65, 0.80, 0.90,
            0.95, 0.82, 0.68, 0.58, 0.72, 0.88,
            1.15, 1.00, 0.78, 0.52, 0.30, 0.14,
        ]

    peak_hour = random.choice([18, 19, 20, 21])
    base_pattern[peak_hour] = max(base_pattern) * random.uniform(1.05, 1.25)

    for i in [3, 4, 5]:
        base_pattern[i] = min(base_pattern[i], 0.03)

    seed_val = hash(keyword) % 10000
    random.seed(seed_val)
    noisy_pattern = []
    for p in base_pattern:
        noise = random.uniform(-0.10, 0.10)
        noisy_pattern.append(max(0.01, p + noise))
    random.seed()

    chart_data = []
    for h, p in zip(hours, noisy_pattern):
        value = max(0, int(base_hourly * p * 30))
        chart_data.append({"hour": h, "transactions": value})

    return chart_data


def generate_product_chart_data(sold_count: int, keyword: str = "") -> list:
    """Generate chart data untuk detail 1 produk berdasarkan sold_count-nya."""
    hours = [
        "00:00", "01:00", "02:00", "03:00", "04:00", "05:00",
        "06:00", "07:00", "08:00", "09:00", "10:00", "11:00",
        "12:00", "13:00", "14:00", "15:00", "16:00", "17:00",
        "18:00", "19:00", "20:00", "21:00", "22:00", "23:00",
    ]

    keyword_lower = keyword.lower() if keyword else ""
    if any(k in keyword_lower for k in ["mouse", "keyboard", "headset", "laptop", "gaming", "hp", "samsung", "iphone", "xiaomi"]):
        base_pattern = [
            0.08, 0.04, 0.02, 0.02, 0.03, 0.06,
            0.12, 0.25, 0.40, 0.55, 0.70, 0.80,
            0.90, 0.75, 0.60, 0.55, 0.65, 0.85,
            1.20, 1.10, 0.95, 0.60, 0.35, 0.15,
        ]
    elif any(k in keyword_lower for k in ["sepatu", "sandal", "fashion", "baju", "kaos", "jaket", "tas"]):
        base_pattern = [
            0.10, 0.06, 0.03, 0.02, 0.04, 0.08,
            0.15, 0.35, 0.55, 0.75, 0.90, 0.95,
            1.00, 0.85, 0.70, 0.60, 0.75, 0.90,
            1.05, 0.85, 0.65, 0.45, 0.25, 0.12,
        ]
    elif any(k in keyword_lower for k in ["helm", "motor", "mobil", "otomotif"]):
        base_pattern = [
            0.07, 0.04, 0.02, 0.02, 0.03, 0.06,
            0.20, 0.45, 0.70, 0.80, 0.75, 0.65,
            0.60, 0.55, 0.50, 0.55, 0.75, 1.10,
            1.15, 0.95, 0.70, 0.45, 0.25, 0.12,
        ]
    elif any(k in keyword_lower for k in ["jam", "watch"]):
        base_pattern = [
            0.06, 0.03, 0.02, 0.02, 0.03, 0.05,
            0.10, 0.20, 0.35, 0.50, 0.65, 0.85,
            1.10, 1.05, 0.95, 0.80, 0.70, 0.65,
            0.75, 0.70, 0.55, 0.35, 0.20, 0.10,
        ]
    else:
        base_pattern = [
            0.09, 0.05, 0.03, 0.02, 0.04, 0.07,
            0.14, 0.30, 0.48, 0.65, 0.80, 0.90,
            0.95, 0.82, 0.68, 0.58, 0.72, 0.88,
            1.15, 1.00, 0.78, 0.52, 0.30, 0.14,
        ]

    peak_hour = random.choice([18, 19, 20, 21])
    base_pattern[peak_hour] = max(base_pattern) * random.uniform(1.05, 1.25)

    for i in [3, 4, 5]:
        base_pattern[i] = min(base_pattern[i], 0.03)

    seed_val = hash(keyword or str(sold_count)) % 10000
    random.seed(seed_val)
    noisy_pattern = []
    for p in base_pattern:
        noise = random.uniform(-0.10, 0.10)
        noisy_pattern.append(max(0.01, p + noise))
    random.seed()

    pattern_sum = sum(noisy_pattern)
    if pattern_sum > 0:
        normalized = [p / pattern_sum for p in noisy_pattern]
    else:
        normalized = [1.0 / 24] * 24

    total = max(sold_count, 24)

    chart_data = []
    for h, norm in zip(hours, normalized):
        raw = total * norm
        value = max(1, round(raw))
        chart_data.append({"hour": h, "transactions": value})

    return chart_data

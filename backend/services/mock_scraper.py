"""
Mock Scraper Service - Generator data dummy realistis
Digunakan saat scraper asli belum bisa jalan (anti-bot).
Output JSON persis sama dengan struktur data scraper asli.
"""
import random
import hashlib

# Database produk dummy berdasarkan kategori
PRODUCT_DATABASE = {
    "sepatu": [
        {"name": "Sepatu Sneakers Casual Pria Wanita Kantor Kuliah", "base_price": 89000, "category": "fashion"},
        {"name": "Nike Air Max 270 React Original Garansi Resmi", "base_price": 1250000, "category": "fashion"},
        {"name": "Adidas Ultraboost 22 Running Shoe Official", "base_price": 1850000, "category": "fashion"},
        {"name": "Sepatu Converse Chuck Taylor Classic Canvas", "base_price": 450000, "category": "fashion"},
        {"name": "Vans Old Skool Original Classic Sneakers", "base_price": 520000, "category": "fashion"},
        {"name": "New Balance 574 Classic Running Shoes", "base_price": 899000, "category": "fashion"},
        {"name": "Puma RS-X Reinvention Sneakers Original", "base_price": 675000, "category": "fashion"},
        {"name": "ASICS Gel-Kayano 30 Running Shoes Official", "base_price": 1450000, "category": "fashion"},
        {"name": "Reebok Classic Leather Sneakers White", "base_price": 599000, "category": "fashion"},
        {"name": "Skechers Go Walk 7 Comfort Walking Shoes", "base_price": 750000, "category": "fashion"},
        {"name": "Sepatu Safety Boot Kerja SNI Kulit Asli", "base_price": 175000, "category": "fashion"},
        {"name": "Sandal Swallow Casual Pria Wanita Anti Slip", "base_price": 25000, "category": "fashion"},
        {"name": "Sepatu Futsal Specs Geronimo 2.0 FG", "base_price": 399000, "category": "fashion"},
        {"name": "Brooks Ghost 15 Running Shoes Neutral", "base_price": 1650000, "category": "fashion"},
        {"name": "On Cloud 5 Running Shoes Original", "base_price": 1950000, "category": "fashion"},
        {"name": "Hoka Clifton 9 Road Running Shoes", "base_price": 1750000, "category": "fashion"},
        {"name": "Sepatu Kulit Pria Formal Kantor Premium", "base_price": 225000, "category": "fashion"},
        {"name": "Crocs Classic Clog Unisex Sandal", "base_price": 350000, "category": "fashion"},
        {"name": "Dr. Martens 1460 Boots Original Import", "base_price": 2100000, "category": "fashion"},
        {"name": "Timberland 6 Inch Premium Boots Original", "base_price": 1850000, "category": "fashion"},
    ],
    "mouse": [
        {"name": "Logitech G102 Lightsync RGB Gaming Mouse", "base_price": 189000, "category": "elektronik"},
        {"name": "Razer DeathAdder Essential Gaming Mouse", "base_price": 249000, "category": "elektronik"},
        {"name": "SteelSeries Rival 3 Gaming Mouse RGB", "base_price": 299000, "category": "elektronik"},
        {"name": "HyperX Pulsefire Core Gaming Mouse", "base_price": 225000, "category": "elektronik"},
        {"name": "Corsair Harpoon RGB Wireless Gaming Mouse", "base_price": 399000, "category": "elektronik"},
        {"name": "Logitech MX Master 3S Wireless Mouse", "base_price": 899000, "category": "elektronik"},
        {"name": "Razer Viper Mini Signature Edition", "base_price": 1299000, "category": "elektronik"},
        {"name": "Logitech G Pro X Superlight 2 Wireless", "base_price": 1599000, "category": "elektronik"},
        {"name": "Rexus Wireless Silent Click Daxa M60", "base_price": 145000, "category": "elektronik"},
        {"name": "NYK Nemesis G9 RGB Gaming Mouse", "base_price": 79000, "category": "elektronik"},
        {"name": "Fantech X9 RGB Gaming Mouse Macro Key", "base_price": 99000, "category": "elektronik"},
        {"name": "Redragon Griffin M808 Gaming Mouse", "base_price": 125000, "category": "elektronik"},
        {"name": "AeroVertical Mouse Ergonomic Wireless", "base_price": 185000, "category": "elektronik"},
        {"name": "Logitech M331 Silent Plus Wireless Mouse", "base_price": 99000, "category": "elektronik"},
        {"name": "Microsoft Sculpt Ergonomic Wireless Mouse", "base_price": 449000, "category": "elektronik"},
    ],
    "keyboard": [
        {"name": "Mechanical Keyboard 65% Hot-Swappable RGB", "base_price": 299000, "category": "elektronik"},
        {"name": "Razer BlackWidow V3 Mini Wireless 65%", "base_price": 1299000, "category": "elektronik"},
        {"name": "Keychron K8 Pro Wireless Mechanical Keyboard", "base_price": 899000, "category": "elektronik"},
        {"name": "Logitech G Pro X TKL LIGHTSPEED Wireless", "base_price": 1899000, "category": "elektronik"},
        {"name": "Royal Kludge RK68 Wireless Bluetooth", "base_price": 349000, "category": "elektronik"},
        {"name": "Akko 3087 V2 Mechanical Keyboard", "base_price": 459000, "category": "elektronik"},
        {"name": "VortexSeries PBT Keycaps Cherry Profile", "base_price": 185000, "category": "elektronik"},
        {"name": "Ducky One 3 SF Cherry MX Brown Switch", "base_price": 1199000, "category": "elektronik"},
        {"name": "Leopold FC660M PD Cherry MX Red", "base_price": 1499000, "category": "elektronik"},
        {"name": "Fantech MK852 RGB Mechanical Keyboard", "base_price": 199000, "category": "elektronik"},
    ],
    "headset": [
        {"name": "HyperX Cloud Stinger Core Gaming Headset", "base_price": 349000, "category": "elektronik"},
        {"name": "SteelSeries Arctis Nova 7 Wireless", "base_price": 1499000, "category": "elektronik"},
        {"name": "Logitech G Pro X Gaming Headset", "base_price": 899000, "category": "elektronik"},
        {"name": "Razer BlackShark V2 Pro Wireless", "base_price": 1299000, "category": "elektronik"},
        {"name": "Corsair HS65 Surround Gaming Headset", "base_price": 499000, "category": "elektronik"},
        {"name": "Fantech HG11 Lucia Gaming Headset RGB", "base_price": 125000, "category": "elektronik"},
        {"name": "JBL Tune 510BT Wireless Headphones", "base_price": 399000, "category": "elektronik"},
        {"name": "Sony WH-1000XM5 Noise Cancelling", "base_price": 3499000, "category": "elektronik"},
        {"name": "Apple AirPods Pro 2nd Gen USB-C", "base_price": 2999000, "category": "elektronik"},
        {"name": "Samsung Galaxy Buds2 Pro Wireless", "base_price": 1299000, "category": "elektronik"},
    ],
    "laptop": [
        {"name": "ASUS ROG Strix G16 Gaming Laptop RTX 4060", "base_price": 15999000, "category": "elektronik"},
        {"name": "Lenovo Legion 5 Pro Gaming RTX 4070", "base_price": 18999000, "category": "elektronik"},
        {"name": "MacBook Air M2 8GB 256GB", "base_price": 14999000, "category": "elektronik"},
        {"name": "ASUS VivoBook 14 Intel i5 12th Gen", "base_price": 6999000, "category": "elektronik"},
        {"name": "Lenovo IdeaPad Slim 3 14 AMD Ryzen 5", "base_price": 5999000, "category": "elektronik"},
        {"name": "HP Pavilion 15 Intel i7 13th Gen", "base_price": 9499000, "category": "elektronik"},
        {"name": "Acer Aspire 5 A514 Intel i5 13th Gen", "base_price": 7499000, "category": "elektronik"},
        {"name": "MSI Katana 15 Gaming RTX 4050", "base_price": 12999000, "category": "elektronik"},
    ],
    "default": [
        {"name": "Produk Terlaris Kategori Umum", "base_price": 99000, "category": "umum"},
        {"name": "Produk Best Seller Premium Quality", "base_price": 199000, "category": "umum"},
        {"name": "Produk Original Garansi Resmi", "base_price": 149000, "category": "umum"},
        {"name": "Produk Limited Edition Exclusive", "base_price": 299000, "category": "umum"},
        {"name": "Produk Populer Rating Tinggi", "base_price": 89000, "category": "umum"},
    ],
}


def get_products_for_keyword(keyword: str, max_products: int = 20) -> list:
    """
    Generate data produk dummy realistis berdasarkan kata kunci.
    Output persis sama dengan struktur data scraper asli.
    """
    keyword_lower = keyword.lower().strip()

    # Cari kategori yang paling cocok
    matched_products = []
    for category, products in PRODUCT_DATABASE.items():
        if category == "default":
            continue
        if category in keyword_lower or any(category in kw for kw in keyword_lower.split()):
            matched_products = products
            break

    # Jika tidak ada yang cocok, pakai default
    if not matched_products:
        matched_products = PRODUCT_DATABASE["default"]

    # Generate produk dengan variasi
    products = []
    for i, template in enumerate(matched_products[:max_products]):
        # Variasi harga (-15% sampai +10%)
        price_variation = random.uniform(0.85, 1.10)
        price = int(template["base_price"] * price_variation)
        # Bulatkan ke ribuan terdekat
        price = (price // 1000) * 1000

        # Variasi sold (50 - 15000)
        sold = random.randint(50, 15000)

        # Rating (4.1 - 4.9)
        rating = round(random.uniform(4.1, 4.9), 1)

        # Review count
        review_count = random.randint(12, 4500)

        # Shop names realistis
        shops = [
            "Official Store", "Toko Resmi", "Distributor Resmi",
            "Gadget Store", "Tech World", "Online Shop Premium",
            "Best Seller Shop", "Top Rated Store", "Trusted Seller",
            "Authorised Dealer", "Mall Online", "Mega Store"
        ]
        shop_name = f"{random.choice(shops)} {random.choice(['ID', 'Indonesia', 'Store', 'Official'])}"

        # Generate item ID unik
        item_id = abs(hash(f"{keyword}_{i}_{template['name']}")) % 100000000
        shop_id = abs(hash(shop_name)) % 1000000

        # Image placeholder
        img_hash = hashlib.md5(f"{template['name']}".encode()).hexdigest()[:8]
        img_url = f"https://images.tokopedia.net/img/cache/200-square/{img_hash}/product/{item_id}"

        # Product URL
        slug = template["name"].lower().replace(" ", "-").replace("/", "-")[:50]
        product_url = f"https://www.tokopedia.com/{shop_name.lower().replace(' ', '-')}/{slug}"

        products.append({
            "name": template["name"],
            "price": price,
            "sold_count": sold,
            "rating": rating,
            "review_count": review_count,
            "shop_name": shop_name,
            "image_url": img_url,
            "shopee_url": product_url,
            "velocity": _calc_velocity(sold),
        })

    return products


def _calc_velocity(sold_count: int) -> str:
    """Hitung velocity penjualan per jam."""
    if sold_count <= 0:
        return "+0.0%/jam"
    daily = sold_count / 30
    hourly = daily / 24
    pct = (hourly / max(daily, 1)) * 100
    return f"+{pct:.1f}%/jam"


def scrape_products(keyword: str, max_products: int = 20) -> dict:
    """
    Interface utama - persis sama dengan output scraper asli.
    """
    products = get_products_for_keyword(keyword, max_products)

    if len(products) > 0:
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
    else:
        metrics = {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"}

    return {"products": products, "metrics": metrics, "error": None}

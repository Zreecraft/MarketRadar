"""
Scraper Adapter untuk MarketRadar.

- TOKOPEDIA: NATIVE GraphQL (gql.tokopedia.com) via curl_cffi -> 0% Apify.
  Lihat scraper/tokopedia_native.py. HANYA data asli: gagal -> kosong + error
  jujur (TIDAK PERNAH fallback ke mock/palsu).
- SHOPEE: hybrid Apify (actor search + detail + reviews) -> scraper/shopee_scraper.py.
  (Native Shopee diblokir IP-reputation Shopee - lihat experimental_lab/README.md.)

product_url digunakan sebagai Primary Key untuk menghubungkan data antar scraper.

Hardening:
- Hard limit backend: min(user_limit, 20) untuk search, min(limit, 40) untuk review
- Image URL cleanup (// -> https://)
- Tokopedia: HANYA data asli - gagal -> error (tanpa mock/palsu)
- Auto alert ke Telegram pada error (Shopee)
"""
import re
from datetime import datetime, timezone


def _clean_product_url(url: str) -> str:
    """Hapus query parameters dari product URL."""
    return url.split("?")[0] if url else url


def clean_product_name(title: str) -> str:
    """Bersihkan nama produk: buang duplikasi kata, potong max 80 char."""
    if not title:
        return ""
    name = str(title).strip()
    words = name.split()
    seen = set()
    clean_words = []
    for w in words:
        w_lower = w.lower()
        if w_lower in seen:
            continue
        seen.add(w_lower)
        clean_words.append(w)
    name = " ".join(clean_words)
    if len(name) > 80:
        name = name[:77] + "..."
    return name


def _fix_image_url(url: str) -> str:
    """Bersihkan URL gambar: tambahkan https: jika diawali //."""
    if not url:
        return ""
    if url.startswith("//"):
        url = "https:" + url
    return url


def _get_fallback_image(keyword: str, index: int = 0) -> str:
    """Gambar fallback Unsplash berdasarkan keyword."""
    import random
    keyword = keyword.lower()
    if any(k in keyword for k in ["sepatu", "sneakers", "shoes", "sandal", "boots"]):
        return "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400&q=80"
    if any(k in keyword for k in ["baju", "kaos", "jaket", "celana", "kemeja", "sempak", "pakaian", "dalam"]):
        return "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=400&q=80"
    if any(k in keyword for k in ["tas", "backpack", "dompet"]):
        return "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=400&q=80"
    if any(k in keyword for k in ["jam", "watch"]):
        return "https://images.unsplash.com/photo-1524592094714-0f0654e20314?w=400&q=80"
    if any(k in keyword for k in ["headphone", "earphone", "earbuds", "headset", "speaker"]):
        return "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&q=80"
    if any(k in keyword for k in ["laptop", "keyboard", "mouse", "monitor"]):
        return "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=400&q=80"
    if any(k in keyword for k in ["helm", "motor", "mobil"]):
        return "https://images.unsplash.com/photo-1558618666-fcd25c85f82e?w=400&q=80"
    if any(k in keyword for k in ["kacamata"]):
        return "https://images.unsplash.com/photo-1572635196237-14b3f281503f?w=400&q=80"
    if any(k in keyword for k in ["power bank", "charger", "kabel"]):
        return "https://images.unsplash.com/photo-1609091839311-d5365f9ff1c5?w=400&q=80"
    if any(k in keyword for k in ["skincare", "parfum", "kosmetik"]):
        return "https://images.unsplash.com/photo-1556228578-0d85b1a4d571?w=400&q=80"
    fallbacks = [
        "https://images.unsplash.com/photo-1609592807967-0af6d77e48b1?w=400&q=80",
        "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400&q=80",
        "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&q=80",
        "https://images.unsplash.com/photo-1572635196237-14b3f281503f?w=400&q=80",
    ]
    return fallbacks[index % len(fallbacks)]


def _send_scraper_alert(error_type: str, details: str):
    """Kirim alert ke Telegram via notifier service."""
    try:
        from services.notifier import send_admin_alert
        send_admin_alert(error_type, details)
    except Exception as e:
        print(f"[ScraperAdapter] Alert failed: {e}")


def scrape_search(keyword: str, user_limit: int = 10, sort_by: str = "default", marketplace: str = "tokopedia") -> dict:
    """
    Search Scraper - ambil hasil pencarian berdasarkan marketplace.
    marketplace: "tokopedia", "tiktok", "shopee", "all"
    Hard limit: min(user_limit, 20).
    """
    if marketplace == "shopee":
        from scraper.shopee_scraper import scrape_search_shopee
        return scrape_search_shopee(keyword, user_limit, sort_by)
    elif marketplace == "tiktok":
        return _scrape_search_tiktok_safe(keyword, user_limit, sort_by)
    elif marketplace == "all":
        return _scrape_all_marketplaces(keyword, user_limit, sort_by)
    else:
        return _scrape_tokopedia(keyword, user_limit, sort_by)


def _scrape_all_marketplaces(keyword: str, limit: int, sort_by: str) -> dict:
    """Scrape Tokopedia + TikTok Shop parallel, merge results."""
    from concurrent.futures import ThreadPoolExecutor, as_completed

    results = {}
    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = {
            executor.submit(_scrape_tokopedia, keyword, limit, sort_by): "tokopedia",
            executor.submit(_scrape_search_tiktok_safe, keyword, limit, sort_by): "tiktok",
        }
        for future in as_completed(futures):
            mp = futures[future]
            try:
                results[mp] = future.result()
            except Exception as e:
                print(f"[MergeScrape] Error for {mp}: {e}")
                results[mp] = {
                    "products": [],
                    "metrics": {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"},
                    "error": str(e),
                    "keyword": keyword,
                }

    topo = results.get("tokopedia", {"products": [], "metrics": {}})
    tiktok = results.get("tiktok", {"products": [], "metrics": {}})

    # Status per sumber: "ok" bila tanpa error, "error" bila gagal/kosong.
    source_status = {
        mp: ("ok" if not r.get("error") else "error")
        for mp, r in results.items()
    }

    all_products = topo.get("products", []) + tiktok.get("products", [])
    all_reviews = []

    if not all_products:
        return {
            "products": [],
            "metrics": {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"},
            "error": "Tidak ada produk ditemukan dari kedua marketplace",
            "keyword": keyword,
            "source_status": source_status,
        }

    total_sold = sum(p.get("sold_count", 0) or 0 for p in all_products)
    prices = [p.get("price", 0) or 0 for p in all_products if p.get("price", 0) > 0]
    avg_price = sum(prices) // len(prices) if prices else 0

    metrics = {
        "total_products": len(all_products),
        "avg_price": avg_price,
        "market_volume": str(total_sold),
        "top_velocity": topo.get("metrics", {}).get("top_velocity", "+0%"),
        "total_tokopedia": len(topo.get("products", [])),
        "total_tiktok": len(tiktok.get("products", [])),
        "total_shopee": 0,
    }

    errors = []
    if topo.get("error"):
        errors.append(f"Tokopedia: {topo['error']}")
    if tiktok.get("error"):
        errors.append(f"TikTok Shop: {tiktok['error']}")

    print(f"[MergeScrape] OK: {len(all_products)} produk ({metrics['total_tokopedia']} Toko + {metrics['total_tiktok']} TikTok)")

    return {
        "products": all_products,
        "metrics": metrics,
        "reviews": all_reviews,
        "error": "; ".join(errors) if errors else None,
        "keyword": keyword,
        "source_status": source_status,
    }


def _scrape_search_tiktok_safe(keyword: str, limit: int, sort_by: str) -> dict:
    """Wrapper untuk TikTok Shop search dengan error handling."""
    try:
        from scraper.tiktok_scraper import scrape_search_tiktok
        return scrape_search_tiktok(keyword, limit, sort_by)
    except Exception as e:
        print(f"[TikTokSearch] Import/call error: {e}")
        return {
            "products": [],
            "metrics": {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"},
            "error": str(e),
            "keyword": keyword,
        }


def _scrape_search_shopee_safe(keyword: str, limit: int, sort_by: str) -> dict:
    """Wrapper untuk Shopee search dengan error handling."""
    try:
        from scraper.shopee_scraper import scrape_search_shopee
        return scrape_search_shopee(keyword, limit, sort_by)
    except Exception as e:
        print(f"[ShopeeSearch] Import/call error: {e}")
        return {
            "products": [],
            "metrics": {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"},
            "error": str(e),
            "keyword": keyword,
        }


def _scrape_tokopedia(keyword: str, limit: int, sort_by: str) -> dict:
    """
    Scrape Tokopedia via GraphQL NATIVE (0% Apify) - TLS/JA3 fingerprint Chrome
    memakai curl_cffi. HANYA data asli: bila native gagal -> kosong + error jujur
    (TIDAK PERNAH mengembalikan data mock/palsu).
    """
    empty = {"products": [],
             "metrics": {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"}}
    try:
        from scraper.tokopedia_native import search_products as _native_search, is_available
        if not is_available():
            raise RuntimeError("curl_cffi tidak terpasang - jalankan: pip install curl_cffi")
        result = _native_search(keyword, limit, sort_by)
        if result.get("products"):
            print(f"[TokopediaNative] Search OK: {len(result['products'])} produk (0% Apify)")
            return result
        # native jalan tapi 0 produk -> jujur: kosong + error (tanpa data palsu)
        err = result.get("error") or "Tidak ada produk ditemukan"
        print(f"[TokopediaNative] 0 produk: {err}")
        return {**empty, "error": err, "keyword": keyword}
    except Exception as e:
        print(f"[TokopediaNative] Gagal ({e}) -> TANPA data palsu, kembalikan error")
        return {**empty, "error": f"Gagal mengambil data Tokopedia: {e}", "keyword": keyword}


def scrape_product_reviews(product_url: str, limit: int = 10) -> list:
    """
    Review Scraper - ambil ulasan produk (Tokopedia atau Shopee).
    Hard limit: min(limit, 40).
    Tokopedia: native GraphQL (data asli). Shopee: Apify. Gagal -> [] (tanpa mock).
    Return: [{username, rating, comment, created_at}, ...]
    """
    safe_review_limit = min(limit, 40)

    if not product_url:
        return []

    if "shopee" in product_url:
        try:
            from scraper.shopee_scraper import scrape_shopee_reviews
            reviews = scrape_shopee_reviews(product_url, safe_review_limit)
            if reviews:
                return reviews
            print(f"[ReviewScraper] Shopee returned empty (no mock fallback)")
        except Exception as e:
            print(f"[ReviewScraper] Shopee review error: {e}")

        return []

    if "tokopedia.com" not in product_url:
        return []

    # NATIVE (0% Apify): GraphQL productReviewList via curl_cffi
    # HANYA ulasan asli — bila gagal/kosong -> [] (TIDAK PERNAH ulasan palsu).
    try:
        from scraper.tokopedia_native import get_reviews as _native_reviews, is_available
        if not is_available():
            raise RuntimeError("curl_cffi tidak terpasang")
        reviews = _native_reviews(product_url, safe_review_limit)
        print(f"[ReviewScraper] {len(reviews)} ulasan asli (native Tokopedia)")
        return reviews
    except Exception as e:
        print(f"[ReviewScraper] Native error: {e} -> tanpa ulasan palsu (return [])")
        return []


def parse_review_summary(raw_reviews: list) -> dict:
    """
    Proses array ulasan mentah menjadi ringkasan JSON:
    - total_reviews: int
    - average_rating: float
    - rating_breakdown: {1: N, 2: N, 3: N, 4: N, 5: N}
    - top_variants: list[str] - kata kunci yang sering muncul di ulasan
    - recent_snippets: list[str] - 5 cuplikan ulasan singkat
    """
    if not raw_reviews:
        return {
            "total_reviews": 0,
            "average_rating": 0.0,
            "rating_breakdown": {1: 0, 2: 0, 3: 0, 4: 0, 5: 0},
            "top_variants": [],
            "recent_snippets": [],
        }

    total = len(raw_reviews)
    valid_ratings = [r["rating"] for r in raw_reviews if r.get("rating", 0) > 0]
    avg_rating = round(sum(valid_ratings) / len(valid_ratings), 1) if valid_ratings else 0.0

    breakdown = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    for r in raw_reviews:
        rating_val = r.get("rating", 0)
        if 1 <= rating_val <= 5:
            rounded = int(round(rating_val))
            breakdown[rounded] += 1
        elif rating_val > 5:
            breakdown[5] += 1

    all_comments = " ".join([r.get("comment", "") for r in raw_reviews])
    variant_keywords = [
        "warna", "ukuran", "size", "model", "tipe", "jenis",
        "merah", "biru", "hitam", "putih", "hijau", "kuning",
        "besar", "kecil", "sedang", "lebar", " sempit",
        "original", "premium", "murah", "mahal", "worth",
        "bagus", "jelek", "puas", "kecewa", "mantap",
    ]
    found_variants = {}
    all_lower = all_comments.lower()
    for kw in variant_keywords:
        if kw.strip() in all_lower:
            count = all_lower.count(kw.strip())
            if count >= 2:
                found_variants[kw.strip()] = count

    top_variants = sorted(found_variants.keys(), key=lambda x: found_variants[x], reverse=True)[:5]

    recent_snippets = []
    sorted_by_time = sorted(raw_reviews, key=lambda x: x.get("created_at", ""), reverse=True)
    for r in sorted_by_time[:5]:
        comment = r.get("comment", "").strip()
        if comment:
            snippet = comment[:100] + ("..." if len(comment) > 100 else "")
            recent_snippets.append(snippet)

    return {
        "total_reviews": total,
        "average_rating": avg_rating,
        "rating_breakdown": breakdown,
        "top_variants": top_variants,
        "recent_snippets": recent_snippets,
    }


def format_rupiah(price: int) -> str:
    """Format harga ke string Rupiah: Rp 150.000"""
    if price is None or price < 0:
        return "Rp 0"
    return f"Rp {price:,.0f}".replace(",", ".")


def format_relative_time(timestamp) -> str:
    """Ubah timestamp ke format relatif: '10 menit yang lalu'."""
    if not timestamp:
        return "Belum pernah"

    try:
        if isinstance(timestamp, str):
            dt = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        else:
            dt = timestamp
    except (ValueError, TypeError):
        return str(timestamp)

    now = datetime.now(timezone.utc)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)

    diff = now - dt
    seconds = int(diff.total_seconds())

    if seconds < 60:
        return "Baru saja"
    elif seconds < 3600:
        mins = seconds // 60
        return f"{mins} menit yang lalu"
    elif seconds < 86400:
        hours = seconds // 3600
        return f"{hours} jam yang lalu"
    else:
        days = seconds // 86400
        return f"{days} hari yang lalu"


def scrape_products(keyword: str, max_products: int = 10, marketplace: str = "tokopedia") -> dict:
    """Interface utama - scrape search results (backward compat)."""
    return scrape_search(keyword, max_products, marketplace=marketplace)


def _parse_sold(raw: str) -> int:
    """Parse sold count: '1,2rb terjual' -> 1200, '500+ terjual' -> 500. Null-safe."""
    try:
        if not raw:
            return 0
        text = str(raw).lower().replace("terjual", "").replace("+", "").strip()
        if not text or text == "0":
            return 0
        if "rb" in text:
            num = text.replace("rb", "").strip().replace(",", ".")
            try:
                return int(float(num) * 1000)
            except (ValueError, TypeError):
                return 0
        if "jt" in text:
            num = text.replace("jt", "").strip().replace(",", ".")
            try:
                return int(float(num) * 1000000)
            except (ValueError, TypeError):
                return 0
        cleaned = re.sub(r"[^\d]", "", text)
        return int(cleaned) if cleaned else 0
    except Exception:
        return 0

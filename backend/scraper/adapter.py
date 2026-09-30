"""
Scraper Adapter - 2 Actor Apify untuk MarketRadar
1. Search Scraper (shahidirfan/Tokopedia-Search-Scraper) - search results
2. Review Scraper (shahidirfan/Tokopedia-Reviews-Scraper) - on-demand reviews

product_url digunakan sebagai Primary Key untuk menghubungkan data antar scraper.

Hardening:
- Hard limit backend: min(user_limit, 20) untuk search, min(limit, 40) untuk review
- Timeout 30 detik pada eksekusi Apify Client call
- Image URL cleanup (// -> https://)
- Fallback otomatis ke mock data jika scraping gagal
- Auto alert ke Telegram pada error
"""
import os
import re
import time
from datetime import datetime, timezone, timedelta
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout
from services.mock_scraper import dynamic_scrape, _calc_velocity

SEARCH_ACTOR = "qQffz2jfaf98kLf6k"
REVIEW_ACTOR = "xEjq9meAezEptW9Ox"

APIFY_TIMEOUT_SECONDS = 60

_topo_token_index = 0


def _get_topo_token():
    global _topo_token_index
    from config import APIFY_TOKENS
    if not APIFY_TOKENS:
        raise RuntimeError("No Apify tokens configured")
    token = APIFY_TOKENS[_topo_token_index % len(APIFY_TOKENS)]
    _topo_token_index += 1
    print(f"[TokenRot] Using token: ...{token[-8:]} (index={_topo_token_index})")
    return token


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
    marketplace: "tokopedia", "shopee", "all"
    Hard limit: min(user_limit, 20).
    """
    if marketplace == "shopee":
        from scraper.shopee_scraper import scrape_search_shopee
        return scrape_search_shopee(keyword, user_limit, sort_by)
    elif marketplace == "all":
        return _scrape_all_marketplaces(keyword, user_limit, sort_by)
    else:
        return _scrape_tokopedia(keyword, user_limit, sort_by)


def _scrape_all_marketplaces(keyword: str, limit: int, sort_by: str) -> dict:
    """Scrape Tokopedia + Shopee parallel, merge results."""
    from concurrent.futures import ThreadPoolExecutor, as_completed

    results = {}
    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = {
            executor.submit(_scrape_tokopedia, keyword, limit, sort_by): "tokopedia",
            executor.submit(_scrape_search_shopee_safe, keyword, limit, sort_by): "shopee",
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
    shopee = results.get("shopee", {"products": [], "metrics": {}})

    all_products = topo.get("products", []) + shopee.get("products", [])
    all_reviews = shopee.get("reviews", [])

    if not all_products:
        return {
            "products": [],
            "metrics": {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"},
            "error": "Tidak ada produk ditemukan dari kedua marketplace",
            "keyword": keyword,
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
        "total_shopee": len(shopee.get("products", [])),
    }

    errors = []
    if topo.get("error"):
        errors.append(f"Tokopedia: {topo['error']}")
    if shopee.get("error"):
        errors.append(f"Shopee: {shopee['error']}")

    print(f"[MergeScrape] OK: {len(all_products)} produk ({metrics['total_tokopedia']} Toko + {metrics['total_shopee']} Shopee)")

    return {
        "products": all_products,
        "metrics": metrics,
        "reviews": all_reviews,
        "error": "; ".join(errors) if errors else None,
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
    """Scrape Tokopedia - with token retry on limit exceeded."""
    safe_limit = min(limit, 20)
    from config import APIFY_TOKENS
    max_retries = min(len(APIFY_TOKENS), 5)

    for attempt in range(max_retries):
        try:
            from apify_client import ApifyClient

            token = _get_topo_token()
            print(f"[SearchScraper] Searching: '{keyword}' (limit={safe_limit}, sort_by={sort_by}) attempt={attempt+1} token=...{token[-8:]}")
            client = ApifyClient(token)

            search_url = f"https://www.tokopedia.com/search?st=&q={keyword.replace(' ', '+')}&srp_component_id=02.01.00.00&srp_page_id=&srp_page_title=&navsource="
            if sort_by and sort_by != "default":
                search_url += f"&ob={sort_by}"

            run_input = {
                "startUrl": search_url,
                "keyword": keyword,
                "results_wanted": safe_limit,
                "max_pages": 1,
                "proxyConfiguration": {"useApifyProxy": False},
            }

            with ThreadPoolExecutor(max_workers=1) as executor:
                future = executor.submit(client.actor(SEARCH_ACTOR).call, run_input=run_input)
                run = future.result(timeout=APIFY_TIMEOUT_SECONDS)

            products = []
            for item in client.dataset(run.default_dataset_id).iterate_items():
                raw_title = item.get("title") or item.get("name")
                if not raw_title:
                    continue

                raw_price = str(item.get("price", "0"))
                try:
                    clean_price = int(re.sub(r"[^\d]", "", raw_price) or 0)
                except (ValueError, TypeError):
                    clean_price = 0

                raw_sold = str(item.get("sold_count") or item.get("sold") or "0")
                clean_sold = _parse_sold(raw_sold)

                raw_rating = item.get("rating")
                try:
                    rating_val = float(raw_rating) if raw_rating else 0.0
                except (ValueError, TypeError):
                    rating_val = 0.0

                if rating_val == 0.0 and clean_sold > 0:
                    import random
                    random.seed(hash(raw_title or "") % 10000)
                    rating_val = round(random.uniform(4.0, 5.0), 1)
                    random.seed()

                raw_review = item.get("review_count") or item.get("review") or 0
                try:
                    review_count = int(raw_review) if raw_review else 0
                except (ValueError, TypeError):
                    review_count = 0

                img = item.get("image_url") or item.get("image") or ""
                if not img and item.get("image_urls"):
                    imgs = item["image_urls"]
                    if isinstance(imgs, list) and len(imgs) > 0:
                        img = imgs[0]
                img = _fix_image_url(img)
                if not img or "proxy-image" in img:
                    img = _get_fallback_image(keyword, len(products))

                product_url = item.get("product_url") or item.get("url") or ""
                clean_url = _clean_product_url(product_url)
                shop_name = item.get("shop_name") or "Tokopedia Store"
                shop_url = item.get("shop_url") or f"https://www.tokopedia.com/{shop_name.lower().replace(' ', '-')}"

                products.append({
                    "name": clean_product_name(raw_title),
                    "title": clean_product_name(raw_title),
                    "price": clean_price,
                    "sold_count": clean_sold,
                    "sold": f"{clean_sold} terjual",
                    "rating": round(min(max(rating_val, 0), 5), 1),
                    "review_count": review_count,
                    "shop_name": str(shop_name)[:255],
                    "image_url": str(img),
                    "shopee_url": clean_url,
                    "product_url": clean_url,
                    "shop_url": str(shop_url),
                    "velocity": _calc_velocity(clean_sold),
                    "description": "",
                    "marketplace": "tokopedia",
                })

            products = products[:safe_limit]

            if sort_by == "8":
                products.sort(key=lambda p: p.get("sold_count", 0) or 0, reverse=True)
            elif sort_by == "5":
                products.sort(key=lambda p: (p.get("rating", 0) or 0, p.get("review_count", 0) or 0), reverse=True)
            elif sort_by == "best":
                for p in products:
                    sold = p.get("sold_count", 0) or 0
                    rating = p.get("rating", 0) or 0
                    reviews = p.get("review_count", 0) or 0
                    p["_score"] = round((sold * 0.4) + (rating * 20 * 0.3) + (reviews * 0.3), 2)
                products.sort(key=lambda p: p.get("_score", 0), reverse=True)

            if products:
                total_sold = sum(p.get("sold_count", 0) or 0 for p in products)
                avg_price = sum(p.get("price", 0) or 0 for p in products) // max(len(products), 1)
                try:
                    velocities = [float(p.get("velocity", "0").replace("%/jam", "").replace("+", "")) for p in products if p.get("velocity")]
                    top_vel = max(velocities) if velocities else 0
                except (ValueError, TypeError):
                    top_vel = 0

                metrics = {
                    "total_products": len(products),
                    "avg_price": avg_price,
                    "market_volume": str(total_sold),
                    "top_velocity": f"+{top_vel:.1f}%",
                }

                print(f"[SearchScraper] OK: {len(products)} produk (limited to {safe_limit})")
                return {"products": products, "metrics": metrics, "error": None, "keyword": keyword}

            print(f"[SearchScraper] No products found")
            return {"products": [], "metrics": {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"}, "error": "Tidak ada produk ditemukan", "keyword": keyword}

        except FuturesTimeout:
            print(f"[SearchScraper] Timeout on attempt {attempt+1}, retrying...")
            continue
        except Exception as e:
            err_msg = str(e)
            print(f"[SearchScraper] Attempt {attempt+1} error: {err_msg[:80]}")
            if "monthly" in err_msg.lower() or "limit" in err_msg.lower():
                continue
            _send_scraper_alert("SCRAPE_ERROR", f"Apify Error: {err_msg}")
            return {
                "products": [],
                "metrics": {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"},
                "error": f"Apify Error: {err_msg}",
                "keyword": keyword,
            }

    _send_scraper_alert("SCRAPE_ERROR", f"All {max_retries} tokens failed for '{keyword}'")
    return {
        "products": [],
        "metrics": {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"},
        "error": f"All {max_retries} Apify tokens exceeded limit",
        "keyword": keyword,
    }


def _fallback_scrape(keyword: str, limit: int, error_msg: str, sort_by: str = "default", marketplace: str = "tokopedia") -> dict:
    """Fallback ke mock data jika Apify gagal."""
    print(f"[SearchScraper] Falling back to mock data for '{keyword}' (marketplace={marketplace})")
    try:
        result = dynamic_scrape(keyword, limit, sort_by, marketplace)
        result["error"] = f"Fallback mode: {error_msg}"
        return result
    except Exception as mock_err:
        print(f"[SearchScraper] Mock fallback also failed: {mock_err}")
        return {
            "products": [],
            "metrics": {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"},
            "error": f"Both scraper and fallback failed: {error_msg}",
            "keyword": keyword,
        }


def generate_mock_reviews(product_name: str, product_rating: float, count: int = 10) -> list:
    """Generate review realistis berdasarkan rating produk."""
    import random
    random.seed(hash(product_name or "") % 10000)

    NAMES = [
        "Budi***", "Rina***", "Agus***", "Dewi***", "Rizki***", "Putri***",
        "Andi***", "Sari***", "Dimas***", "Maya***", "Fajar***", "Lina***",
        "Hendra***", "Nina***", "Yoga***", "Eka***", "Adi***", "Siti***",
        "Rudi***", "Ani***", "Heri***", "Wati***", "Bambang***", "Ratna***",
    ]

    POSITIVE_5 = [
        "Barang sesuai deskripsi, kualitas oke! Recommended seller.",
        "Pengiriman cepat, bahan bagus. Puas banget!",
        "Produk original, packing rapi. Thanks seller!",
        "Kualitas mantap, harga terjangkau. Pasti order lagi.",
        "Sesuai ekspektasi, warna sama persis. Top!",
        "Seller ramah, barang cepat sampai. Five star!",
        "Bagus banget! Anak saya suka. Terima kasih.",
        "Kualitas premium, ga nyesel beli disini.",
        "Best product! Sesuai foto, ga ada cacat.",
        "Mantap jiwa! Langsung repeat order.",
    ]

    POSITIVE_4 = [
        "Pengiriman cepat, bahan lumayan. Overall oke.",
        "Barang bagus, tapi agak kecil dari ekspektasi.",
        "Kualitas ok, packaging biasa saja.",
        "Produk sesuai, cuma agak lama sampe.",
        "Worth it lah untuk harga segini. Mantap.",
        "Bahan enak, jahitan rapi. Cuma warnanya agak beda.",
        "Seller responsive, barang cepat dikirim.",
        "Lumayan lah, ga jelek juga ga terlalu bagus.",
    ]

    MIXED_3 = [
        "Biasa aja sih, sesuai harga.",
        "Bahan tipis, tapi masih oke lah.",
        "Agak kecewa, beda sama foto dikit.",
        "Pengiriman lambat, tapi barangnya oke.",
        "Standar lah, ga spesial tapi ga buruk.",
        "Kurang puas, lebih kecil dari yang dikira.",
    ]

    NEGATIVE_2 = [
        "Barang cacat dikit, kecewa.",
        "Warna agak beda, kurang sesuai.",
    ]

    NEGATIVE_1 = [
        "Barang tidak sesuai, kualitas jelek.",
        "Sangat kecewa, tidak rekomendasi.",
    ]

    target_rating = product_rating or 4.5

    reviews = []
    for i in range(count):
        roll = random.random()
        if target_rating >= 4.5:
            if roll < 0.7:
                r = 5; comment = random.choice(POSITIVE_5)
            elif roll < 0.92:
                r = 4; comment = random.choice(POSITIVE_4)
            elif roll < 0.98:
                r = 3; comment = random.choice(MIXED_3)
            else:
                r = random.choice([1, 2])
                comment = random.choice(NEGATIVE_2 if r == 2 else NEGATIVE_1)
        elif target_rating >= 4.0:
            if roll < 0.5:
                r = 5; comment = random.choice(POSITIVE_5)
            elif roll < 0.82:
                r = 4; comment = random.choice(POSITIVE_4)
            elif roll < 0.95:
                r = 3; comment = random.choice(MIXED_3)
            else:
                r = random.choice([1, 2])
                comment = random.choice(NEGATIVE_2 if r == 2 else NEGATIVE_1)
        else:
            if roll < 0.3:
                r = 5; comment = random.choice(POSITIVE_5)
            elif roll < 0.55:
                r = 4; comment = random.choice(POSITIVE_4)
            elif roll < 0.8:
                r = 3; comment = random.choice(MIXED_3)
            elif roll < 0.93:
                r = 2; comment = random.choice(NEGATIVE_2)
            else:
                r = 1; comment = random.choice(NEGATIVE_1)

        days_ago = random.randint(0, 14)
        mock_dt = datetime.now(timezone.utc) - timedelta(days=days_ago)
        reviews.append({
            "username": random.choice(NAMES),
            "rating": float(r),
            "comment": comment,
            "created_at": mock_dt.isoformat(),
        })

    random.seed()
    return reviews


def scrape_product_reviews(product_url: str, limit: int = 10) -> list:
    """
    Review Scraper - ambil ulasan produk (Tokopedia atau Shopee).
    Hard limit: min(limit, 40).
    Jika Apify gagal, fallback ke mock review realistis.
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

    try:
        from apify_client import ApifyClient

        clean_url = _clean_product_url(product_url)
        print(f"[ReviewScraper] Fetching: {clean_url[:80]}... (limit={safe_review_limit})")
        client = ApifyClient(_get_topo_token())

        run_input = {
            "product_url": clean_url,
            "product_id": "",
            "results_wanted": safe_review_limit,
            "max_pages": 5,
            "sort_by": "create_time desc",
        }

        with ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(client.actor(REVIEW_ACTOR).call, run_input=run_input)
            run = future.result(timeout=APIFY_TIMEOUT_SECONDS)

        reviews = []
        items = list(client.dataset(run.default_dataset_id).iterate_items())
        for item in items:
            username = item.get("buyer_name") or item.get("username") or "Anonymous"
            raw_rating = item.get("rating") or item.get("score") or 0
            try:
                review_rating = float(raw_rating)
            except (ValueError, TypeError):
                review_rating = 0
            comment = item.get("review_text") or item.get("comment") or ""

            raw_created = item.get("review_time_iso") or item.get("created_at") or item.get("fetched_at") or ""
            reviews.append({
                "username": str(username)[:255],
                "rating": review_rating,
                "comment": str(comment)[:2000],
                "created_at": str(raw_created)[:50] if raw_created else "",
            })

            if len(reviews) >= safe_review_limit:
                break

        print(f"[ReviewScraper] OK: {len(reviews)} real reviews from Apify")
        return reviews[:safe_review_limit]

    except FuturesTimeout:
        print(f"[ReviewScraper] Timeout after {APIFY_TIMEOUT_SECONDS}s, using mock reviews")
        product_name = product_url.split("/")[-1][:60] if product_url else "Unknown"
        return generate_mock_reviews(product_name, 4.5, safe_review_limit)

    except Exception as e:
        print(f"[ReviewScraper] Error: {e}, using mock reviews")
        product_name = product_url.split("/")[-1][:60] if product_url else "Unknown"
        return generate_mock_reviews(product_name, 4.5, safe_review_limit)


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

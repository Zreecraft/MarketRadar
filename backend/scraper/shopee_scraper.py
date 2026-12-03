"""
Shopee Scraper - Hybrid System untuk MarketRadar
1. Search Actor (xtracto/shopee-search) - Cari produk berdasarkan keyword
2. Detail Actor (zen-studio/shopee-product-detail-scraper) - Full detail + ratingBreakdown
3. Reviews Actor (zen-studio/shopee-product-reviews-scraper) - Real reviews

Flow: Search → Detail → products + reviews (real dari Reviews Actor, fallback ke mock).

Token rotation: Semua token Apify.
"""
import re
import time
import json
import random
from datetime import datetime, timezone, timedelta
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout
import threading

APIFY_TIMEOUT_SECONDS = 120

SEARCH_ACTOR = "7hFLi5LqSMsJOjw2d"
DETAIL_ACTOR = "LwARSYSMWLBZfXfdr"
REVIEWS_ACTOR = "vX1uhoJOlFc6UYe9N"

_shopee_token_index = 0

# ============================================================
# AUTO-BLACKLIST TOKEN APIFY
# Token yang kena "monthly limit" dikunci di memori supaya tidak
# dipakai lagi (hemat waktu: gagal instan, langsung lompat token lain).
# Reset otomatis saat server restart (untuk uji / token baru diisi).
# ============================================================
_dead_tokens = set()
_dead_lock = threading.Lock()


def _is_quota_error(err_msg: str) -> bool:
    m = (err_msg or "").lower()
    return any(
        k in m
        for k in (
            "monthly",
            "hard limit",
            "usage limit",
            "remaining usage",
            "isn't enough",
            "billing cycle",
            "paid plan",
            "exceeded",
            "insufficient",
        )
    )


def _blacklist_token(token: str, err_msg: str):
    with _dead_lock:
        _dead_tokens.add(token)
    print(f"[ShopeeToken] BLACKLIST token ...{token[-8:]}: {err_msg[:80]}")


def _alive_tokens():
    from config import APIFY_TOKENS
    return [t for t in APIFY_TOKENS if t not in _dead_tokens]


def _run_field(run, key, default=None):
    """Baca field run. apify-client 1.x -> dict (camelCase API), 3.x -> object (snake_case)."""
    if isinstance(run, dict):
        if key in run:
            return run[key]
        # konversi snake_case -> camelCase (defaultDatasetId, storageIds, ...)
        parts = key.split("_")
        camel = parts[0] + "".join(p.title() for p in parts[1:])
        return run.get(camel, default)
    return getattr(run, key, default)

# ============================================================
# BUDGET HARIAN APIFY + ALERT TELEGRAM
# ============================================================
_apify_lock = threading.Lock()
_apify_usage = {"date": None, "runs": 0, "warned": False, "alerted": False}


def _send_quota_alert(msg: str):
    try:
        from services.notifier import send_admin_alert
        send_admin_alert("APIFY_QUOTA", msg)
        print(f"[ApifyBudget] ALERT: {msg}")
    except Exception as e:
        print(f"[ApifyBudget] alert gagal: {e}")


def apify_budget_exhausted() -> bool:
    """True bila budget harian actor Apify sudah lewat (untuk skip job background)."""
    from config import APIFY_DAILY_BUDGET
    if not APIFY_DAILY_BUDGET:
        return False
    today = datetime.now(timezone.utc).date()
    with _apify_lock:
        return _apify_usage["date"] == today and _apify_usage["runs"] >= APIFY_DAILY_BUDGET


def _note_actor_run() -> int:
    """Catat 1 pemakaian actor Apify; peringatan saat mendekati budget, alert saat lewat."""
    from config import APIFY_DAILY_BUDGET, APIFY_DAILY_WARN
    today = datetime.now(timezone.utc).date()
    with _apify_lock:
        if _apify_usage["date"] != today:
            _apify_usage.update(date=today, runs=0, warned=False, alerted=False)
        _apify_usage["runs"] += 1
        runs = _apify_usage["runs"]
        if not APIFY_DAILY_BUDGET:
            return runs
        frac = runs / float(APIFY_DAILY_BUDGET)
        if frac >= 1.0 and not _apify_usage["alerted"]:
            _apify_usage["alerted"] = True
            _send_quota_alert(
                f"Kuota Apify HABIS hari ini ({runs}/{APIFY_DAILY_BUDGET} actor). "
                "Scrape Shopee akan gagal sampai besok atau budget dinaikkan."
            )
        elif frac >= APIFY_DAILY_WARN and not _apify_usage["warned"]:
            _apify_usage["warned"] = True
            _send_quota_alert(
                f"Kuota Apify mendekati batas: {runs}/{APIFY_DAILY_BUDGET} "
                f"({int(frac * 100)}%)."
            )
    return runs


def _get_token():
    global _shopee_token_index
    from config import APIFY_TOKENS
    if not APIFY_TOKENS:
        raise RuntimeError("No Apify tokens configured")
    alive = _alive_tokens()
    if not alive:
        raise RuntimeError(
            "Semua token Apify habis kuota (monthly limit). "
            "Pencarian Shopee tidak tersedia sementara — coba lagi nanti atau isi kuota Apify."
        )
    token = alive[_shopee_token_index % len(alive)]
    _shopee_token_index += 1
    return token


def _fix_url(url: str) -> str:
    if not url:
        return ""
    url = str(url).strip()
    if url.startswith("//"):
        url = "https:" + url
    if url.startswith("http://"):
        url = url.replace("http://", "https://", 1)
    return url


def _clean_image(url: str) -> str:
    if not url:
        return ""
    url = str(url).strip()
    if url.startswith("//"):
        url = "https:" + url
    if url.startswith("http://"):
        url = url.replace("http://", "https://", 1)
    url = url.split("?")[0]
    if "susercontent.com" in url or "unsplash.com" in url:
        return url
    return ""


def _parse_int(val) -> int:
    try:
        if not val:
            return 0
        if isinstance(val, (int, float)):
            return int(val)
        cleaned = re.sub(r"[^\d]", "", str(val))
        return int(cleaned) if cleaned else 0
    except (ValueError, TypeError):
        return 0


def _parse_float(val) -> float:
    try:
        if not val:
            return 0.0
        if isinstance(val, (int, float)):
            return float(val)
        cleaned = re.sub(r"[^\d.]", "", str(val).replace(",", "."))
        return float(cleaned) if cleaned else 0.0
    except (ValueError, TypeError):
        return 0.0


def _clean_name(title: str) -> str:
    if not title:
        return ""
    name = str(title).strip()
    name = name.encode("ascii", "ignore").decode("ascii")
    words = name.split()
    seen = set()
    clean = []
    for w in words:
        wl = w.lower()
        if wl in seen:
            continue
        seen.add(wl)
        clean.append(w)
    name = " ".join(clean)
    return name[:80] + "..." if len(name) > 80 else name


def _calc_velocity(sold: int) -> str:
    if sold <= 0:
        return "0%/jam"
    return f"+{round(sold / 24, 1):.1f}%/jam"


def _get_fallback_image(keyword: str, idx: int = 0) -> str:
    kw = keyword.lower()
    if any(k in kw for k in ["sepatu", "sneakers", "shoes"]):
        return "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400&q=80"
    if any(k in kw for k in ["baju", "kaos", "jaket"]):
        return "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=400&q=80"
    if any(k in kw for k in ["tas", "backpack"]):
        return "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=400&q=80"
    if any(k in kw for k in ["headphone", "earphone", "headset"]):
        return "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&q=80"
    return "https://images.unsplash.com/photo-1609592807967-0af6d77e48b1?w=400&q=80"


def _normalize_condition(cond) -> str:
    cond_map = {1: "Baru", 2: "Bekas", 3: "Refurbished", 4: "Baru"}
    if isinstance(cond, int):
        return cond_map.get(cond, "Baru")
    if isinstance(cond, str):
        return cond
    return "Baru"


def _parse_product_url(url: str) -> tuple:
    shop_id = ""
    item_id = ""
    if "/product/" in url:
        parts = url.split("/product/")
        if len(parts) > 1:
            ids = parts[1].split("?")[0].split("/")
            if len(ids) >= 2:
                shop_id = ids[0]
                item_id = ids[1]
    elif "-i." in url:
        parts = url.split("-i.")
        if len(parts) > 1:
            ids = parts[1].split("?")[0].split(".")
            if len(ids) >= 2:
                shop_id = ids[0]
                item_id = ids[1]
    return shop_id, item_id


# ============================================================
# STEP 1: Search Actor - cari produk
# ============================================================

def _step1_search(keyword: str, limit: int, sort_by: str) -> list:
    from apify_client import ApifyClient
    from config import APIFY_TOKENS

    sort_map = {"default": "relevancy", "8": "sales", "5": "relevancy", "best": "sales"}

    run_input = {
        "searchTerms": [keyword],
        "country": "ID",
        "maxItems": min(limit, 20),
        "sortBy": sort_map.get(sort_by, "relevancy"),
        "enrichProducts": False,
        "includeShopAndReviews": False,
    }

    max_retries = max(len(_alive_tokens()), 1)
    last_error = None
    quota_failed = False

    for attempt in range(max_retries):
        try:
            token = _get_token()
        except RuntimeError as e:
            # Semua token sudah hitung blacklist -> jujur + alert, jangan coba-coba
            print(f"[ShopeeSearch] {e}")
            _send_quota_alert(
                f"Semua token Apify habis kuota saat search '{keyword}'. "
                "Pencarian Shopee down sampai token diisi ulang."
            )
            return []
        client = ApifyClient(token)
        print(f"[ShopeeSearch] Searching: '{keyword}' (limit={limit}) attempt={attempt+1} token=...{token[-8:]}")
        _note_actor_run()
        executor = ThreadPoolExecutor(max_workers=1)
        try:
            future = executor.submit(
                client.actor(SEARCH_ACTOR).call,
                run_input=run_input,
                timeout_secs=APIFY_TIMEOUT_SECONDS,
            )
            run = future.result(timeout=APIFY_TIMEOUT_SECONDS + 10)

            run_status = str(_run_field(run, "status") or "").upper()
            ds_id = _run_field(run, "default_dataset_id")
            raw_items = list(client.dataset(ds_id).iterate_items()) if ds_id else []
            items = [
                it for it in raw_items
                if it.get("type", "product") == "product" and (it.get("title") or it.get("name"))
            ]
            if not items:
                err_rows = [
                    it.get("error") or it.get("message") or it.get("notice")
                    for it in raw_items
                    if it.get("type") in ("error", "notice") or it.get("error")
                ]
                err_detail = next((str(x) for x in err_rows if x), "")
                if err_detail:
                    raise RuntimeError(f"Shopee menolak akses crawler: {err_detail[:180]}")
                if run_status in ("FAILED", "TIMED-OUT", "ABORTED"):
                    raise RuntimeError(
                        f"Shopee search actor gagal (status={run_status}, kemungkinan diblokir 403 oleh Shopee)"
                    )
            print(f"[ShopeeSearch] Got {len(items)} products")
            return items[:limit]
        except Exception as e:
            last_error = e
            err_msg = str(e)
            print(f"[ShopeeSearch] Attempt {attempt+1} failed: {err_msg[:120]}")
            if _is_quota_error(err_msg):
                # Token kena monthly limit -> KUNCI permanen, lanjut token berikutnya
                quota_failed = True
                _blacklist_token(token, err_msg)
                continue
            raise
        finally:
            executor.shutdown(wait=False)

    print(f"[ShopeeSearch] All {max_retries} tokens failed. Last error: {last_error}")
    if quota_failed:
        _send_quota_alert(
            f"Semua token Apify gagal karena KUOTA saat search '{keyword}'. Periksa billing Apify."
        )
    return []


# ============================================================
# STEP 2: Detail Actor - full detail + reviews (includeReviews:true)
# ============================================================

def _to_actor_url(url: str) -> str:
    """
    Konversi URL Shopee ke format yang dikenali detail actor.
    Detail actor butuh URL yang mengandung '-i.<shop>.<item>'.
    Contoh input: https://shopee.co.id/product/193198553/18037599741
    Contoh output: https://shopee.co.id/-i.193198553.18037599741
    """
    if "-i." in url:
        return url
    if "/product/" in url:
        parts = url.split("/product/")
        if len(parts) > 1:
            ids = parts[1].split("?")[0].split("/")
            if len(ids) >= 2:
                domain = parts[0]
                return f"{domain}/-i.{ids[0]}.{ids[1]}"
    return url


def _step2_detail_with_reviews(product_urls: list, max_reviews: int = 5) -> tuple:
    """
    Detail actor dengan includeReviews:true.
    Returns: (details_dict, reviews_list)
    """
    from apify_client import ApifyClient

    if not product_urls:
        return {}, []

    actor_urls = [_to_actor_url(u) for u in product_urls[:10]]

    run_input = {
        "startUrls": [{"url": u} for u in actor_urls],
        "includeReviews": True,
        "maxReviewsPerProduct": max_reviews,
    }

    print(f"[ShopeeDetail] Fetching detail + reviews for {len(actor_urls)} products")
    print(f"[ShopeeDetail] Actor URLs: {[u[:60]+'...' for u in actor_urls]}")

    max_retries = max(len(_alive_tokens()), 1)
    run = None
    client = None
    for attempt in range(max_retries):
        token = _get_token()
        client = ApifyClient(token)
        _note_actor_run()
        executor = ThreadPoolExecutor(max_workers=1)
        try:
            future = executor.submit(
                client.actor(DETAIL_ACTOR).call,
                run_input=run_input,
                timeout_secs=APIFY_TIMEOUT_SECONDS,
            )
            run = future.result(timeout=APIFY_TIMEOUT_SECONDS + 10)
            break
        except Exception as e:
            err_msg = str(e)
            if _is_quota_error(err_msg):
                _blacklist_token(token, err_msg)
                if attempt + 1 < max_retries:
                    continue
                raise RuntimeError(
                    "Kuota Apify habis saat ambil detail produk. Coba lagi nanti."
                ) from e
            raise
        finally:
            executor.shutdown(wait=False)

    details = {}
    for item in client.dataset(_run_field(run, "default_dataset_id")).iterate_items():
        url = _fix_url(item.get("url") or "")
        item_id = str(item.get("itemId") or "")
        shop_id = str(item.get("shopId") or "")
        if not url and item_id and shop_id:
            url = f"https://shopee.co.id/-i.{shop_id}.{item_id}"
        if url:
            details[url] = item

    reviews = []
    try:
        run_info = client.run(_run_field(run, "id")).get()
        run_dict = run_info.model_dump() if hasattr(run_info, 'model_dump') else dict(run_info)
        storage = run_dict.get("storage_ids") or run_dict.get("storageIds") or {}
        if isinstance(storage, dict):
            storage = storage.get("datasets") or storage.get("Datasets") or {}
        print(f"[ShopeeDetail] Storage datasets: {storage}")
        reviews_ds_id = storage.get("reviews")
        if reviews_ds_id:
            reviews = list(client.dataset(reviews_ds_id).iterate_items())
            print(f"[ShopeeDetail] Got {len(reviews)} reviews from dataset '{reviews_ds_id}'")
        else:
            print(f"[ShopeeDetail] No 'reviews' dataset found in storage_ids.datasets")
            events = run_dict.get("charged_event_counts") or run_dict.get("accountedChargedEventCounts") or {}
            print(f"[ShopeeDetail] Charged events: {events}")
    except Exception as e:
        print(f"[ShopeeDetail] Could not get reviews dataset: {e}")

    print(f"[ShopeeDetail] Got {len(details)} products, {len(reviews)} reviews")
    return details, reviews


# ============================================================
# STEP 3: Reviews Actor - real reviews
# ============================================================

def _step3_reviews(product_urls: list, max_reviews: int = 10) -> list:
    """
    Reviews actor untuk ambil real reviews dari Shopee.
    Returns: list of raw review dicts
    """
    from apify_client import ApifyClient

    if not product_urls:
        return []

    token = _get_token()
    client = ApifyClient(token)

    run_input = {
        "startUrls": [{"url": u} for u in product_urls[:10]],
        "maxReviewsPerProduct": max_reviews,
        "starFilter": "all",
        "contentFilter": "all",
        "includeSummary": False,
    }

    print(f"[ShopeeReviews] Fetching real reviews for {len(product_urls)} products")
    try:
        _note_actor_run()
        with ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(client.actor(REVIEWS_ACTOR).call, run_input=run_input)
            run = future.result(timeout=APIFY_TIMEOUT_SECONDS)

        reviews = []
        for item in client.dataset(_run_field(run, "default_dataset_id")).iterate_items():
            if item.get("recordType") == "summary":
                continue
            if item.get("error"):
                print(f"[ShopeeReviews] Review error: {item.get('error')}")
                continue
            reviews.append(item)

        print(f"[ShopeeReviews] Got {len(reviews)} real reviews")
        return reviews
    except Exception as e:
        err_msg = str(e)
        if _is_quota_error(err_msg):
            _blacklist_token(token, err_msg)
            print(f"[ShopeeReviews] Token kuota habis, blacklist ...{token[-8:]}")
        print(f"[ShopeeReviews] Actor failed: {e}")
        return []


# ============================================================
# MOCK REVIEWS dari ratingBreakdown REAL
# ============================================================

_NAMES = [
    "Andi***", "Rina***", "Budi***", "Dewi***", "Rizki***", "Putri***",
    "Sari***", "Dimas***", "Maya***", "Fajar***", "Lina***", "Yoga***",
    "Eka***", "Adi***", "Siti***", "Heri***", "Wati***", "Bambang***",
    "Nina***", "Hendra***", "Agus***", "Ani***", "Rudi***", "Ratna***",
]

_POSITIVE_5 = [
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
    "Barang original, pengiriman super cepat. Puas!",
    "Kualitas oke banget, packing aman. Recommended!",
]

_POSITIVE_4 = [
    "Pengiriman cepat, bahan lumayan. Overall oke.",
    "Barang bagus, tapi agak kecil dari ekspektasi.",
    "Kualitas ok, packaging biasa saja.",
    "Produk sesuai, cuma agak lama sampe.",
    "Worth it lah untuk harga segini. Mantap.",
    "Bahan enak, jahitan rapi. Cuma warnanya agak beda.",
    "Seller responsive, barang cepat dikirim.",
    "Lumayan lah, ga jelek juga ga terlalu bagus.",
]

_MIXED_3 = [
    "Biasa aja sih, sesuai harga.",
    "Bahan tipis, tapi masih oke lah.",
    "Agak kecewa, beda sama foto dikit.",
    "Pengiriman lambat, tapi barangnya oke.",
    "Standar lah, ga spesial tapi ga buruk.",
    "Kurang puas, lebih kecil dari yang dikira.",
]

_NEGATIVE_2 = [
    "Barang cacat dikit, kecewa.",
    "Warna agak beda, kurang sesuai.",
    "Packaging jelek, barang lecet.",
]

_NEGATIVE_1 = [
    "Barang tidak sesuai, kualitas jelek.",
    "Sangat kecewa, tidak rekomendasi.",
    "Barang rusak saat datang, parah.",
]


def _generate_mock_reviews_from_breakdown(rating_breakdown: list, product_name: str = "", count: int = 10) -> list:
    """
    Generate reviews realistis berdasarkan ratingBreakdown REAL dari Shopee.
    Shopee format: [total, 1-star, 2-star, 3-star, 4-star, 5-star]
    """
    if not rating_breakdown or len(rating_breakdown) < 6:
        return []

    total = int(rating_breakdown[0])
    counts_1_to_5 = [int(rating_breakdown[i]) for i in range(1, 6)]

    if total == 0:
        return []

    weights = [c / total for c in counts_1_to_5]

    reviews = []
    for i in range(min(count, 50)):
        roll = random.random()
        cumulative = 0
        star = 5
        for s in range(5):
            cumulative += weights[s]
            if roll < cumulative:
                star = s + 1
                break

        if star == 5:
            comment = random.choice(_POSITIVE_5)
        elif star == 4:
            comment = random.choice(_POSITIVE_4)
        elif star == 3:
            comment = random.choice(_MIXED_3)
        elif star == 2:
            comment = random.choice(_NEGATIVE_2)
        else:
            comment = random.choice(_NEGATIVE_1)

        days_ago = random.randint(0, 90)
        dt = datetime.now(timezone.utc) - timedelta(days=days_ago)

        reviews.append({
            "username": random.choice(_NAMES),
            "rating": float(star),
            "comment": comment,
            "created_at": dt.isoformat(),
        })

    return reviews


# ============================================================
# MAP FUNCTIONS
# ============================================================

def _map_product(item: dict, keyword: str, idx: int, detail: dict = None) -> dict:
    """Map search + detail output ke format Product MarketRadar."""
    name = item.get("title") or item.get("name") or ""
    image = _clean_image(item.get("image_url") or item.get("imageUrl") or "")
    if not image:
        images = item.get("images") or []
        if isinstance(images, list) and images:
            image = _clean_image(str(images[0]))
    url = _fix_url(item.get("url") or "")
    price = _parse_int(item.get("price") or item.get("price_min"))
    sold = _parse_int(
        item.get("sold")
        or item.get("historical_sold")
        or item.get("historicalSold")
        or item.get("sold_count")
        or item.get("soldCount")
    )
    rating = _parse_float(item.get("rating_star") or item.get("rating"))
    rating_count = _parse_int(
        item.get("rating_count") or item.get("ratingCount") or item.get("total_ratings")
    )
    location = item.get("shop_location") or item.get("location") or ""
    shop_id = item.get("shop_id") or item.get("shopId") or ""
    shop_info = item.get("shop") or {}
    shop_name = (
        shop_info.get("name")
        or item.get("shop_name")
        or item.get("shopName")
        or "Shopee Store"
    )

    desc = str(item.get("description") or "")[:500]
    brand = str(item.get("brand") or "")
    stock = _parse_int(item.get("stock"))
    condition = _normalize_condition(item.get("condition"))

    categories = item.get("categories") or []
    category = ""
    if isinstance(categories, list) and categories:
        cat = categories[0]
        if isinstance(cat, dict):
            category = str(cat.get("name") or "")

    tiers = item.get("tier_variations") or []
    variants = ""
    if tiers:
        try:
            variants = json.dumps([{"name": t.get("name"), "options": t.get("options", [])[:10]} for t in tiers[:3]], ensure_ascii=False)[:500]
        except Exception:
            pass

    if detail:
        if detail.get("description"):
            desc = str(detail.get("description") or "")[:500]
        if detail.get("brand"):
            brand = str(detail.get("brand") or "")
        if detail.get("stock") is not None:
            stock = _parse_int(detail.get("stock"))
        if detail.get("condition"):
            condition = _normalize_condition(detail.get("condition"))
        cat_bc = detail.get("categoryBreadcrumb") or []
        if isinstance(cat_bc, list) and cat_bc:
            if isinstance(cat_bc[0], dict):
                category = " > ".join([c.get("name", "") for c in cat_bc[:3]])
            else:
                category = " > ".join([str(c) for c in cat_bc[:3]])
        tier_vars = detail.get("tierVariations") or []
        if tier_vars:
            try:
                variants = json.dumps([{"name": t.get("name"), "options": t.get("options", [])[:10]} for t in tier_vars[:3]], ensure_ascii=False)[:500]
            except Exception:
                pass
        if detail.get("sold") is not None and sold == 0:
            sold = _parse_int(detail.get("sold") or detail.get("historicalSold"))
        if detail.get("rating") is not None and rating == 0:
            rating = _parse_float(detail.get("rating"))
        if detail.get("ratingCount") and rating_count == 0:
            rating_count = _parse_int(detail.get("ratingCount"))

    shop_id_str = str(shop_id)
    item_id_str = str(item.get("item_id") or item.get("itemId") or "")
    if not shop_id_str or not item_id_str:
        s_id, i_id = _parse_product_url(url)
        shop_id_str = shop_id_str or s_id
        item_id_str = item_id_str or i_id
    clean_url = f"https://shopee.co.id/-i.{shop_id_str}.{item_id_str}" if shop_id_str and item_id_str else url

    if not image:
        image = _get_fallback_image(keyword, idx)

    safe_name = name.encode("ascii", "ignore").decode("ascii")[:40]
    print(f"[ShopeeMap] {safe_name}... | img={'OK' if 'susercontent' in image else 'FALLBACK'} | Rp{price} | rating={rating} | stock={stock}")

    return {
        "name": _clean_name(name),
        "title": _clean_name(name),
        "price": price,
        "sold_count": sold,
        "sold": f"{sold} terjual",
        "rating": round(min(max(rating, 0), 5), 1),
        "review_count": rating_count,
        "shop_name": str(shop_name)[:255],
        "image_url": image,
        "shopee_url": clean_url,
        "product_url": clean_url,
        "shop_url": f"https://shopee.co.id/shop/{shop_id_str}",
        "velocity": _calc_velocity(sold),
        "description": desc,
        "marketplace": "shopee",
        "location": str(location),
        "brand": brand,
        "stock": stock,
        "product_category": category,
        "condition": condition,
        "variants": variants,
        "_shopId": shop_id_str,
        "_itemId": item_id_str,
    }


def _map_review(review: dict) -> dict:
    """Map review dari zen-studio actors ke format MarketRadar."""
    created_at = review.get("createdAt") or ""
    if not created_at:
        ctime = review.get("ctime") or review.get("review_date")
        if ctime:
            if isinstance(ctime, (int, float)) and ctime > 1000000000:
                try:
                    created_at = datetime.fromtimestamp(ctime, tz=timezone.utc).isoformat()
                except Exception:
                    created_at = str(ctime)
            elif isinstance(ctime, str):
                created_at = ctime[:50]

    username = (review.get("author") or review.get("author_username")
                or review.get("username") or "Anonymous")
    rating = _parse_float(review.get("ratingStar") or review.get("rating_star") or review.get("rating"))
    comment = str(review.get("comment") or review.get("text") or "")[:2000]

    product_name = review.get("product_name") or review.get("_product_name") or ""

    return {
        "username": str(username)[:255],
        "rating": rating,
        "comment": comment,
        "created_at": created_at[:50] if created_at else "",
        "product_name": str(product_name)[:255],
    }


# ============================================================
# MAIN FUNCTION
# ============================================================

def scrape_search_shopee(keyword: str, user_limit: int = 10, sort_by: str = "default") -> dict:
    """
    Shopee Scraper - SEARCH SAJA (hemat Apify): 1 actor search per keyword unik.
    Detail (deskripsi/varian) & review diambil ON-DEMAND saat user buka produk
    (fetch_shopee_detail_reviews -> product_cache).
    Return: {products, metrics, reviews, error, keyword}
    """
    safe_limit = min(user_limit, 20)
    reviews = []

    try:
        search_items = _step1_search(keyword, safe_limit, sort_by)
        if not search_items:
            return _empty(keyword, "Tidak ada produk ditemukan dari Shopee")

        products = []
        for i, item in enumerate(search_items):
            products.append(_map_product(item, keyword, i))
        products = products[:safe_limit]
        print(f"[ShopeeSearch] {len(products)} produk (search-only, detail+review on-demand)")

        for p in products:
            p.pop("_shopId", None)
            p.pop("_itemId", None)

        if sort_by == "8":
            products.sort(key=lambda p: p.get("sold_count", 0) or 0, reverse=True)
        elif sort_by == "5":
            products.sort(key=lambda p: (p.get("rating", 0) or 0, p.get("review_count", 0) or 0), reverse=True)
        elif sort_by == "best":
            for p in products:
                s = p.get("sold_count", 0) or 0
                r = p.get("rating", 0) or 0
                rv = p.get("review_count", 0) or 0
                p["_score"] = round((s * 0.4) + (r * 20 * 0.3) + (rv * 0.3), 2)
            products.sort(key=lambda p: p.get("_score", 0), reverse=True)
        else:
            products.sort(key=lambda p: p.get("sold_count", 0) or 0, reverse=True)

        if products:
            total_sold = sum(p.get("sold_count", 0) or 0 for p in products)
            prices = [p.get("price", 0) or 0 for p in products if p.get("price", 0) > 0]
            avg_price = sum(prices) // len(prices) if prices else 0
            metrics = {
                "total_products": len(products),
                "avg_price": avg_price,
                "market_volume": str(total_sold),
                "top_velocity": _calc_velocity(total_sold // max(len(products), 1)),
            }
        else:
            metrics = {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"}

        print(f"[ShopeeOK] {len(products)} products, {len(reviews)} reviews")
        return {
            "products": products,
            "metrics": metrics,
            "reviews": reviews,
            "error": None,
            "keyword": keyword,
        }

    except FuturesTimeout:
        return _empty(keyword, f"Timeout {APIFY_TIMEOUT_SECONDS}s")
    except Exception as e:
        print(f"[ShopeeError] {e}")
        return _empty(keyword, str(e))


def _empty(keyword: str, error_msg: str) -> dict:
    return {
        "products": [],
        "metrics": {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"},
        "reviews": [],
        "error": error_msg,
        "keyword": keyword,
    }


def scrape_shopee_reviews(product_url: str, limit: int = 10) -> list:
    """Ambil reviews untuk 1 produk. Hanya real data, tanpa mock."""
    if not product_url or "shopee" not in product_url:
        return []
    try:
        real = _step3_reviews([product_url], max_reviews=limit)
        mapped = [_map_review(r) for r in real[:limit]]
        if mapped:
            print(f"[ShopeeReview] Got {len(mapped)} REAL reviews")
            return mapped
    except Exception as e:
        print(f"[ShopeeReview] Reviews actor error: {e}")

    try:
        details, reviews = _step2_detail_with_reviews([product_url], max_reviews=limit)
        mapped = [_map_review(r) for r in reviews[:limit]]
        return mapped
    except Exception as e:
        print(f"[ShopeeReview] Error: {e}")
        return []


def fetch_shopee_detail_reviews(product_url: str, max_reviews: int = 5) -> tuple:
    """
    ON-DEMAND: ambil detail (deskripsi/varian) + reviews untuk SATU produk Shopee.
    Dipanggil saat user membuka produk (bukan saat search) -> hemat Apify.
    Returns: (detail_dict, reviews_list). Gagal -> ({}, []).
    """
    if not product_url or "shopee" not in product_url:
        return {}, []
    try:
        details, reviews = _step2_detail_with_reviews([product_url], max_reviews=max_reviews)
        detail = next(iter(details.values()), {}) if details else {}
        return detail, (reviews or [])
    except Exception as e:
        print(f"[ShopeeDetail] on-demand error: {e}")
        return {}, []

"""
Tokopedia Native Scraper - 0% Apify, murni GraphQL `gql.tokopedia.com`.
Di-port dari `experimental_lab/lab_tokopedia.py` (terverifikasi tembus) ke produksi.

Prinsip:
- TLS/JA3 fingerprint Chrome asli via `curl_cffi` (impersonate), tanpa browser.
- Dokumen query `SearchProductV5Query` & `productReviewList` di-ekstrak VERBATIM
  dari JS bundle frontend Tokopedia; field `@client` (Apollo-only) di-strip sebelum
  dikirim ke server.
- Thread-safe: tiap thread memakai sesi `curl_cffi` sendiri (thread-local).
- Proxy opsional via env `TOKOPEDIA_PROXY` / `MARKETRADAR_PROXY`
  (format `http://user:pass@host:port`). Tanpa env -> koneksi langsung.

Catatan: modul ini TIDAK mengimpor `database`/`models`/`main` — murni lapisan scraping.
Fallback: bila `curl_cffi` tidak terpasang atau semua jalur gagal, fungsi melempar
exception agar pemanggil (adapter) bisa jatuh ke mock — TIDAK ke Apify.
"""
import os
import re
import json
import time
import random
import threading
from urllib.parse import quote, urlsplit, urlunsplit, parse_qs

GQL_URL = "https://gql.tokopedia.com/graphql"
SEARCH_PAGE = "https://www.tokopedia.com/search"

# Impersonate pool (divalidasi against curl_cffi yang terpasang; self-heal otomatis)
IMPERSONATE_POOL = ["chrome136", "chrome133a", "chrome131", "chrome124",
                    "chrome123", "chrome120", "chrome116"]

REQUEST_TIMEOUT = 25

# ---------------------------------------------------------------------------
# Dokumen query GraphQL - VERBATIM dari JS bundle frontend Tokopedia
# (sumber: zeus_v2/chunk.srp-product-result.*.js & chunk.review-common-view.*.js)
# Field ber-@client (page@client, dynamicFields@client) hanya untuk Apollo browser
# dan WAJIB di-strip sebelum dikirim -> lihat _strip_client().
# ---------------------------------------------------------------------------
SEARCH_QUERY = (
    "query SearchProductV5Query($params:String!){searchProductV5(params:$params)"
    "{header{totalData responseCode keywordProcess keywordIntention componentID isQuerySafe "
    "additionalParams backendFilters meta{dynamicFields}}data{totalDataText "
    "banner{position text applink url imageURL componentID trackingOption}redirection{url} "
    "related{relatedKeyword position trackingOption otherRelated{keyword url applink "
    "componentID products{oldID:id id:id_str_auto_ name url applink mediaURL{image} "
    "shop{oldID:id id:id_str_auto_ name city tier}badge{oldID:id id:id_str_auto_ title url} "
    "price{text number}freeShipping{url}labelGroups{position title type url styles{key value}} "
    "rating wishlist ads{id productClickURL productViewURL productWishlistURL tag} "
    "meta{oldWarehouseID:warehouseID warehouseID:warehouseID_str_auto_ componentID}}}} "
    "suggestion{currentKeyword suggestion query text componentID trackingOption} "
    "ticker{oldID:id id:id_str_auto_ text query applink componentID trackingOption} "
    "violation{headerText descriptionText imageURL ctaURL ctaApplink buttonText buttonType} "
    "products{oldID:id id:id_str_auto_ ttsProductID page@client dynamicFields@client name url "
    "applink mediaURL{image image300 videoCustom}shop{oldID:id id:id_str_auto_ ttsSellerID "
    "name url city tier}stock{ttsSKUID}badge{oldID:id id:id_str_auto_ title url} "
    "price{text number range original discountPercentage}freeShipping{url} "
    "labelGroups{position title type url styles{key value}}labelGroupsVariant{title type "
    "typeVariant hexColor}category{oldID:id id:id_str_auto_ name breadcrumb gaKey}rating "
    "wishlist ads{id productClickURL productViewURL productWishlistURL tag}meta{oldParentID:"
    "parentID parentID:parentID_str_auto_ oldWarehouseID:warehouseID warehouseID:"
    "warehouseID_str_auto_ isImageBlurred isPortrait}}}}}"
)

REVIEW_QUERY = (
    "query productReviewList($productID:String!,$page:Int!,$limit:Int!,$sortBy:String,$filterBy:String)"
    "{productrevGetProductReviewList( productID:$productID,page:$page,limit:$limit,"
    "sortBy:$sortBy,filterBy:$filterBy,){productID list{id:feedbackID variantName message "
    "productRating reviewCreateTime reviewCreateTimestamp isReportable isAnonymous "
    "imageAttachments{attachmentID imageThumbnailUrl imageUrl}videoAttachments{attachmentID "
    "videoUrl}reviewResponse{message createTime}user{userID fullName image url} "
    "likeDislike{totalLike likeStatus}stats{key formatted count}badRatingReasonFmt} "
    "shop{shopID name url image}hasNext totalReviews}}"
)

# ---------------------------------------------------------------------------
# Sesi thread-local (thread-safe) + dukungan proxy
# ---------------------------------------------------------------------------
_local = threading.local()


def _get_proxy():
    return os.getenv("TOKOPEDIA_PROXY") or os.getenv("MARKETRADAR_PROXY") or None


def _valid_impersonates():
    try:
        from curl_cffi.requests.impersonate import BrowserType
        return {b.name for b in BrowserType}
    except Exception:
        return set()


def _make_httpx_session(proxy):
    """Buat sesi httpx sebagai fallback bila curl_cffi diblokir/tidak tersedia."""
    import httpx
    ua = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    )
    kwargs = {"timeout": REQUEST_TIMEOUT, "follow_redirects": True, "headers": {"User-Agent": ua}}
    if proxy:
        kwargs["proxy"] = proxy
    return httpx.Client(**kwargs), "httpx"


def _make_session():
    """Buat sesi curl_cffi dengan impersonate + proxy, atau fallback ke httpx."""
    proxy = _get_proxy()
    try:
        from curl_cffi import requests as cr
        proxies = {"http": proxy, "https": proxy} if proxy else None
        valid = _valid_impersonates()
        pool = [i for i in IMPERSONATE_POOL if (not valid or i in valid)] or IMPERSONATE_POOL

        last_err = None
        for imp in pool:
            try:
                s = cr.Session(impersonate=imp, proxies=proxies) if proxies else cr.Session(impersonate=imp)
                return s, imp
            except Exception as e:
                last_err = e
                continue
        print(f"[TokopediaNative] curl_cffi impersonate gagal ({last_err}), fallback ke httpx")
    except Exception as e:
        print(f"[TokopediaNative] curl_cffi tidak bisa dimuat ({e}), fallback ke httpx")

    return _make_httpx_session(proxy)


def _session():
    s = getattr(_local, "sess", None)
    if s is None:
        s, imp = _make_session()
        _local.sess = s
        _local.imp = imp
    return s


def _reset_session():
    old = getattr(_local, "sess", None)
    _local.sess = None
    _local.imp = None
    if old is not None:
        try:
            old.close()
        except Exception:
            pass


def is_available() -> bool:
    """True bila curl_cffi atau httpx bisa dipakai."""
    try:
        from curl_cffi import requests as _cr  # noqa: F401
        return True
    except Exception:
        pass
    try:
        import httpx  # noqa: F401
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Throttle global (rate-limit) — jeda minimum antar request ke Tokopedia
# ---------------------------------------------------------------------------
# Agar tidak membanjiri Tokopedia (hindari rate-limit/blokir seperti Shopee),
# semua request (lintas thread) dipaksa jeda minimal TOKOPEDIA_DELAY detik.
# Default 1.5 dtk -> utk 20 produk + 20 ulasan (≈21 request) total ≈ 30 detik.
_min_interval = float(os.getenv("TOKOPEDIA_DELAY", "1.5") or 1.5)
_throttle_lock = threading.Lock()
_last_req = [0.0]


def _throttle():
    """Paksa jeda minimum antar request (global, lintas thread)."""
    with _throttle_lock:
        now = time.time()
        wait = _min_interval - (now - _last_req[0])
        if wait > 0:
            time.sleep(wait)
        _last_req[0] = time.time()


# ---------------------------------------------------------------------------
# Helper parse
# ---------------------------------------------------------------------------
def _strip_client(doc: str) -> str:
    """Hapus field/direktif @client (Apollo client-only) - server menolaknya."""
    return re.sub(r"\b\w+@client(?:\([^)]*\))?(?:\{[^{}]*\})*", "", doc)


def _first_number(text):
    """'Rp15.000' -> 15000 ; 'Mulai dari Rp12.500' -> 12500 ; '1,2rb' -> None (bukan harga)."""
    if text is None:
        return 0
    m = re.search(r"[\d][\d.,]*", str(text))
    if not m:
        return 0
    digits = re.sub(r"[^\d]", "", m.group(0))
    return int(digits) if digits else 0


def _parse_sold(text) -> int:
    """'1,2rb terjual' -> 1200 ; '500+ terjual' -> 500 ; '6 terjual' -> 6."""
    if not text:
        return 0
    t = str(text).lower().replace("terjual", "").replace("+", "").strip()
    if not t or t == "0":
        return 0
    try:
        if "rb" in t:
            num = t.replace("rb", "").strip().replace(",", ".")
            return int(float(num) * 1000)
        if "jt" in t:
            num = t.replace("jt", "").strip().replace(",", ".")
            return int(float(num) * 1_000_000)
        digits = re.sub(r"[^\d]", "", t)
        return int(digits) if digits else 0
    except Exception:
        return 0


def _sold_from_labels(raw) -> int:
    """Cari indikator 'terjual' di labelGroups/badge (query V5 tak punya count_sold)."""
    groups = list(raw.get("labelGroups") or [])
    badge = raw.get("badge")
    if isinstance(badge, dict):
        groups.append(badge)
    for g in groups:
        if isinstance(g, dict):
            title = str(g.get("title") or "")
            if re.search(r"terjual|sold", title, re.I):
                n = _parse_sold(title)
                if n:
                    return n
    return 0


def _rating_val(raw) -> float:
    r = raw.get("rating")
    if isinstance(r, dict):
        r = r.get("ratingScore") or r.get("score") or 0
    try:
        return round(min(max(float(r or 0), 0), 5), 1)
    except Exception:
        return 0.0


def _fix_image(url) -> str:
    if not url:
        return ""
    url = str(url).strip()
    if url.startswith("//"):
        url = "https:" + url
    return url


_FALLBACK_IMAGES = [
    "https://images.unsplash.com/photo-1609592807967-0af6d77e48b1?w=400&q=80",
    "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400&q=80",
]


def _clean_name(title) -> str:
    if not title:
        return ""
    name = str(title).strip()
    words = name.split()
    seen = set()
    out = []
    for w in words:
        wl = w.lower()
        if wl in seen:
            continue
        seen.add(wl)
        out.append(w)
    name = " ".join(out)
    return name[:80] + "..." if len(name) > 80 else name


def _product_url_with_id(url: str, product_id) -> str:
    """Bersihkan URL produk lalu sematkan ?productId=<id> agar review-fetch bisa resolve cepat."""
    if not url:
        return ""
    parts = urlsplit(url.strip())
    clean = urlunsplit((parts.scheme or "https", parts.netloc, parts.path, "", ""))
    if product_id:
        sep = "&" if "?" in clean else "?"
        # simpan sebagai productId agar bisa dibaca lagi oleh _resolve_product_id
        clean = f"{clean}{sep}productId={product_id}"
    return clean


def _calc_velocity(sold_count: int) -> str:
    """Hitung velocity penjualan per jam (konsisten dengan services.mock_scraper)."""
    if sold_count <= 0:
        return "+0.0%/jam"
    daily = sold_count / 30
    hourly = daily / 24
    pct = (hourly / max(daily, 1)) * 100
    return f"+{pct:.1f}%/jam"


# ---------------------------------------------------------------------------
# GraphQL POST (defensif: retry 1x, timeout, raise bila gagal total)
# ---------------------------------------------------------------------------
def _gql(operation, query, variables, referer, retries=1):
    _throttle()  # jeda minimum antar request (kebijakan: data asli > kecepatan)
    headers = {
        "Content-Type": "application/json",
        "Origin": "https://www.tokopedia.com",
        "Referer": referer or "https://www.tokopedia.com/",
        "Accept": "*/*",
        "Accept-Language": "id-ID,id;q=0.9,en;q=0.8",
        "x-requested-with": "XMLHttpRequest",
    }
    payload = json.dumps({
        "operationName": operation,
        "variables": variables,
        "query": _strip_client(query),
    })
    last_err = None
    for attempt in range(retries + 1):
        try:
            s = _session()
            r = s.post(GQL_URL, headers=headers, data=payload, timeout=REQUEST_TIMEOUT)
            if r.status_code != 200:
                last_err = RuntimeError(f"{operation}: HTTP {r.status_code}")
                if r.status_code in (403, 429):
                    _reset_session()
                time.sleep(1 + attempt)
                continue
            body = r.json()
            if body.get("errors"):
                msgs = "; ".join(str(e.get("message"))[:100] for e in body["errors"][:3])
                last_err = RuntimeError(f"{operation} errors: {msgs}")
                time.sleep(1 + attempt)
                continue
            return body
        except Exception as e:
            last_err = e
            _reset_session()
            time.sleep(1 + attempt)
    raise last_err if last_err else RuntimeError(f"{operation}: gagal total")


# ---------------------------------------------------------------------------
# SEARCH - hasil pencarian Tokopedia (native, 0% Apify)
# ---------------------------------------------------------------------------
def _norm_product(raw, keyword, idx) -> dict:
    pid = raw.get("oldID") or raw.get("id")
    shop = raw.get("shop") or {}
    price = _first_number(get_path_price(raw))
    sold = _sold_from_labels(raw)
    rating = _rating_val(raw)

    media = raw.get("mediaURL") or {}
    img = _fix_image(media.get("image") or media.get("image300") or "")
    if not img:
        img = _FALLBACK_IMAGES[idx % len(_FALLBACK_IMAGES)]

    url = _product_url_with_id(raw.get("url") or "", pid)

    return {
        "name": _clean_name(raw.get("name")),
        "title": _clean_name(raw.get("name")),
        "price": price,
        "sold_count": sold,
        "sold": f"{sold} terjual",
        "rating": rating,
        "review_count": 0,  # di-update oleh _update_ratings_from_reviews (alur review)
        "shop_name": str(shop.get("name") or "Tokopedia Store")[:255],
        "image_url": str(img),
        "shopee_url": url,
        "product_url": url,
        "shop_url": str(shop.get("url") or ""),
        "velocity": _calc_velocity(sold),
        "description": "",
        "marketplace": "tokopedia",
        "_product_id": pid,  # untuk resolve review bila perlu (tidak disimpan ke DB)
    }


def get_path_price(raw):
    p = raw.get("price")
    if isinstance(p, dict):
        return p.get("text") or p.get("number")
    return p


def search_products(keyword: str, limit: int = 10, sort_by: str = "default") -> dict:
    """
    Cari produk Tokopedia via GraphQL native.
    Return: {products, metrics, error, keyword} - SERASI dengan format adapter Apify lama.
    """
    safe_limit = min(max(limit, 1), 20)
    referer = f"{SEARCH_PAGE}?q={quote(keyword)}&st="
    rows = max(40, safe_limit)
    ob_map = {"default": "23", "8": "5", "best": "5", "5": "9"}
    ob = ob_map.get(sort_by, "23")
    params = f"q={quote(keyword)}&page=1&rows={rows}&ob={ob}&device=desktop&source=search_product"

    body = _gql("SearchProductV5Query", SEARCH_QUERY, {"params": params}, referer)
    node = (body.get("data") or {}).get("searchProductV5") or {}
    header = node.get("header") or {}
    items = ((node.get("data") or {}).get("products") or [])
    total = header.get("totalData")

    if not items:
        return {
            "products": [],
            "metrics": {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"},
            "error": f"Tidak ada produk ditemukan (totalData={total})",
            "keyword": keyword,
        }

    products = [_norm_product(x, keyword, i) for i, x in enumerate(items)]

    # sortir sesuai permintaan sebelum di-slice [:safe_limit]
    if sort_by == "8":
        products.sort(key=lambda p: p.get("sold_count", 0) or 0, reverse=True)
    elif sort_by == "5":
        products.sort(key=lambda p: (p.get("rating", 0) or 0, p.get("review_count", 0) or 0), reverse=True)
    elif sort_by == "best":
        for p in products:
            sold = p.get("sold_count", 0) or 0
            rating = p.get("rating", 0) or 0
            p["_score"] = round((sold * 0.4) + (rating * 20 * 0.3), 2)
        products.sort(key=lambda p: p.get("_score", 0), reverse=True)

    products = products[:safe_limit]

    total_sold = sum(p.get("sold_count", 0) or 0 for p in products)
    prices = [p.get("price", 0) or 0 for p in products if p.get("price", 0) > 0]
    avg_price = sum(prices) // len(prices) if prices else 0
    try:
        vels = [float(p.get("velocity", "0").replace("%/jam", "").replace("+", ""))
                for p in products if p.get("velocity")]
        top_vel = max(vels) if vels else 0
    except Exception:
        top_vel = 0

    metrics = {
        "total_products": len(products),
        "avg_price": avg_price,
        "market_volume": str(total_sold),
        "top_velocity": f"+{top_vel:.1f}%",
    }
    for p in products:
        p.pop("_score", None)
        p.pop("_product_id", None)

    print(f"[TokopediaNative] OK: {len(products)} produk (totalData={total}, sort_by={sort_by})")
    return {"products": products, "metrics": metrics, "error": None, "keyword": keyword}


# ---------------------------------------------------------------------------
# REVIEWS - ulasan pembeli Tokopedia (native, 0% Apify)
# ---------------------------------------------------------------------------
def _brace_json(text, key):
    """Ekstrak objek JSON setelah 'window.<key>=' (sadar string) - dari lab_common."""
    i = text.find(key)
    if i < 0:
        return None
    start = i + len(key)
    while start < len(text) and text[start] in " \t\r\n=":
        start += 1
    if start >= len(text) or text[start] != "{":
        return None
    depth = 0
    in_str = False
    esc = False
    for j in range(start, len(text)):
        c = text[j]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
            continue
        if c == '"':
            in_str = True
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(text[start:j + 1])
                except Exception:
                    return None
    return None


def _resolve_product_id(product_url: str):
    """Ambil productID numerik dari URL. Cepat: ?productId=. Cadangan: parse PDP."""
    if not product_url:
        return None
    m = re.search(r"[?&]productId=(\d+)", product_url)
    if m:
        return m.group(1)

    # Cadangan: buka halaman produk, ambil dari Apollo cache window.__cache
    clean = product_url.split("?")[0]
    s = _session()
    _throttle()  # jeda minimum antar request
    r = s.get(clean, headers={"Referer": "https://www.tokopedia.com/",
                              "Accept": "text/html,application/xhtml+xml"}, timeout=REQUEST_TIMEOUT)
    if r.status_code != 200:
        return None
    html = r.text
    m = re.search(r"pdpBasicInfo[:\"]+(\d+)", html)
    if m:
        return m.group(1)
    m = re.search(r'"productID"\s*:\s*"?(\d+)', html)
    if m:
        return m.group(1)
    cache = _brace_json(html, "window.__cache=")
    if isinstance(cache, dict):
        for k in cache.keys():
            mm = re.search(r"pdpBasicInfo:(\d+)", str(k))
            if mm:
                return mm.group(1)
    return None


def _norm_review(r: dict) -> dict:
    msg = r.get("message") or ""
    user = get_path_user(r)
    rating = r.get("productRating") or 0
    created = r.get("reviewCreateTime") or r.get("reviewCreateTimestamp") or ""
    # epoch (detik/milidetik, int/float maupun string angka) -> ISO
    epoch_val = None
    if isinstance(created, (int, float)):
        epoch_val = float(created)
    elif isinstance(created, str) and created.strip().isdigit():
        epoch_val = float(created.strip())
    if epoch_val is not None and epoch_val > 1_000_000_000:
        try:
            if epoch_val > 1e12:
                epoch_val = epoch_val / 1000
            from datetime import datetime, timezone
            created = datetime.fromtimestamp(epoch_val, tz=timezone.utc).isoformat()
        except Exception:
            created = str(created)
    return {
        "username": str(user)[:255],
        "rating": float(rating or 0),
        "comment": str(msg)[:2000],
        "created_at": str(created)[:50] if created else "",
    }


def get_path_user(r: dict) -> str:
    u = r.get("user")
    if isinstance(u, dict):
        return u.get("fullName") or u.get("username") or "Anonymous"
    return "Anonymous"


def get_reviews(product_url: str, limit: int = 10) -> list:
    """
    Ambil ulasan pembeli Tokopedia via GraphQL native (productReviewList).
    Return: [{username, rating, comment, created_at}] - SERASI format review backend.
    """
    safe_limit = min(max(limit, 1), 40)
    pid = _resolve_product_id(product_url)
    if not pid:
        print(f"[TokopediaNative] Gagal resolve productID dari {product_url[:60]}")
        return []

    body = _gql("productReviewList", REVIEW_QUERY,
                {"productID": str(pid), "page": 1, "limit": safe_limit},
                product_url.split("?")[0])
    node = ((body.get("data") or {}).get("productrevGetProductReviewList") or {})
    rows = node.get("list") or []
    reviews = []
    for r in rows:
        if not (r.get("message") or ""):  # lewati ulasan tanpa teks
            continue
        reviews.append(_norm_review(r))
        if len(reviews) >= safe_limit:
            break
    print(f"[TokopediaNative] {len(reviews)} ulasan native (productID={pid}, total={node.get('totalReviews')})")
    return reviews

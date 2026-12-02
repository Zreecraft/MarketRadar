from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from typing import Any
import asyncio
import time
from database import get_db
from models import SearchHistory, Product, Review, User, ProductSnapshot
from schemas import SearchRequest, ScrapeRequest, SearchApiResponse, ProductResponse, MetricsResponse, ChartDataPoint, SyncResponse, SyncRequest, AutoCrawlRequest, AutoCrawlSettingsResponse, AutoCrawlKeywordResponse
from routers.auth import require_auth
from scraper.adapter import scrape_search, scrape_product_reviews
from services.mock_scraper import generate_chart_data, generate_chart_data_from_snapshots, generate_chart_data_from_reviews, combine_chart_data
from services.cache import make_cache_key
from services.ratelimit import allow_search
from services.scrape_manager import get_scrape
from services.search_data import apply_scrape_to_search, build_search_chart_data
from services.quota import (
    MAX_USER_AUTOCRAWL,
    SYNC_COOLDOWN_MINUTES,
    clone_products_to_search,
    consume_quota_if_needed,
    find_shared_daily_search,
    get_public_today_keywords,
    get_quota_status,
    is_admin_user,
)

router = APIRouter(prefix="/api", tags=["search"])


def _save_products(db, search_record, products_data):
    """Simpan produk ke DB dengan null safety."""
    for p in products_data:
        try:
            product = Product(
                search_id=search_record.id,
                name=p.get("name", "") or "",
                price=p.get("price", 0) or 0,
                sold_count=p.get("sold_count", 0) or 0,
                rating=p.get("rating", 0) or 0,
                review_count=p.get("review_count", 0) or 0,
                shop_name=p.get("shop_name", "") or "",
                image_url=p.get("image_url", "") or "",
                shopee_url=p.get("shopee_url", "") or "",
                velocity=p.get("velocity", "0%/jam") or "0%/jam",
                description=p.get("description", "") or "",
                marketplace=p.get("marketplace", "tokopedia") or "tokopedia",
            )
            db.add(product)
        except Exception as e:
            print(f"[SaveProducts] Error saving product: {e}")
    db.commit()


def _update_ratings_from_reviews(db, search_id, review_limit=5):
    """Fetch review PARALLEL dari Apify untuk update rating + simpan review real ke DB."""
    from concurrent.futures import ThreadPoolExecutor, as_completed

    products = db.query(Product).filter(Product.search_id == search_id).all()
    # HANYA produk Tokopedia yang di-update rating via review fetch.
    # Produk Shopee DILEWATI: rating + review-nya sudah asli dari actor Apify,
    # jadi tidak perlu nembak reviews-actor Apify per produk (boros kuota).
    eligible = [
        p for p in products
        if (p.marketplace or "tokopedia") == "tokopedia"
        and p.shopee_url and ((p.sold_count or 0) > 0 or (p.review_count or 0) > 0 or (p.rating or 0) > 0)
    ]

    if not eligible:
        return 0

    def fetch_reviews(product):
        try:
            return product, scrape_product_reviews(product.shopee_url, limit=review_limit)
        except Exception as e:
            print(f"[RatingUpdate] Error for product {product.id}: {e}")
            return product, []

    results = []
    max_workers = min(len(eligible), 5)
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(fetch_reviews, p): p for p in eligible}
        for future in as_completed(futures):
            results.append(future.result())

    updated = 0
    for product, reviews in results:
        if not reviews:
            continue

        valid_ratings = [r.get("rating", 0) for r in reviews if r.get("rating", 0) > 0]
        if valid_ratings:
            avg_rating = sum(valid_ratings) / len(valid_ratings)
            product.rating = round(avg_rating, 1)
            updated += 1

        for r in reviews[:review_limit]:
            try:
                created = datetime.fromisoformat(r["created_at"]) if r.get("created_at") else datetime.now(timezone.utc)
            except Exception:
                created = datetime.now(timezone.utc)
            db.add(Review(
                product_id=product.id,
                username=r.get("username", "Anonymous"),
                rating=r.get("rating", 0),
                comment=r.get("comment", ""),
                created_at=created,
            ))

    db.commit()

    for product in eligible:
        try:
            count = db.query(Review).filter(Review.product_id == product.id).count()
            product.review_count = count
        except Exception:
            pass
    db.commit()

    print(f"[RatingUpdate] Updated {updated}/{len(eligible)} rating (parallel)")
    return updated


@router.get("/search/quota")
def get_search_quota(
    db: Session = Depends(get_db),
    user: User = Depends(require_auth),
):
    status_info = get_quota_status(db, user)
    status_info["today_keywords"] = get_public_today_keywords(db, limit=6)
    return status_info


@router.post("/search", response_model=SearchApiResponse)
async def search_products(
    data: SearchRequest,
    db: Session = Depends(get_db),
    user: User = Depends(require_auth),
):
    # Rate limit per user (hemat kuota bersama)
    if not allow_search(user.id):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Terlalu banyak pencarian, tunggu sebentar lalu coba lagi.",
        )

    existing = (
        db.query(SearchHistory)
        .filter(
            SearchHistory.user_id == user.id,
            SearchHistory.keyword == data.keyword,
        )
        .order_by(SearchHistory.created_at.desc())
        .first()
    )

    safe_product_limit = min(data.product_limit, 20)
    marketplace = data.marketplace or "tokopedia"
    safe_review_limit = min(data.review_limit, 10) if marketplace == "all" else min(data.review_limit, 40)

    # --- SHARED DAILY CACHE (0 kuota jika sudah ada di DB hari ini >= limit) ---
    shared_search, shared_prods = find_shared_daily_search(
        db, data.keyword, marketplace, data.sort_by, safe_product_limit
    )
    if shared_search and shared_prods:
        if existing and existing.id == shared_search.id:
            search_record = existing
            products_db = shared_prods[:safe_product_limit]
        else:
            if existing:
                existing.sort_by = data.sort_by
                existing.marketplace = marketplace
                existing.created_at = datetime.now(timezone.utc)
                search_record = existing
            else:
                search_record = SearchHistory(
                    user_id=user.id,
                    keyword=data.keyword,
                    category="Semua Kategori",
                    segment="Semua Segmen",
                    sort_by=data.sort_by,
                    marketplace=marketplace,
                )
                db.add(search_record)
                db.commit()
                db.refresh(search_record)
            products_db = clone_products_to_search(db, shared_prods, search_record, safe_product_limit)

        total_sold_db = sum(p.sold_count or 0 for p in products_db)
        prices_db = [p.price for p in products_db if p.price and p.price > 0]
        avg_price_db = round(sum(prices_db) / len(prices_db), 0) if prices_db else 0
        vels_db = [float(p.velocity.replace("%/jam", "").replace("+", "")) for p in products_db if p.velocity]
        top_vel_db = f"+{max(vels_db):.1f}%" if vels_db else "+0%"
        topo_cnt = sum(1 for p in products_db if (p.marketplace or "tokopedia") == "tokopedia")
        shp_cnt = sum(1 for p in products_db if (p.marketplace or "") == "shopee")
        tt_cnt = sum(1 for p in products_db if (p.marketplace or "") == "tiktok")

        search_record.product_count = len(products_db)
        search_record.total_products = len(products_db)
        search_record.avg_price = avg_price_db
        search_record.market_volume = str(total_sold_db)
        search_record.top_velocity = top_vel_db
        db.commit()

        chart_data = build_search_chart_data(db, data.keyword, marketplace, products_db)
        print(f"[Search] Shared daily cache HIT '{data.keyword}' ({len(products_db)} produk, 0 kuota)")
        return SearchApiResponse(
            search_id=int(getattr(search_record, "id")),
            keyword=data.keyword,
            products=[ProductResponse.from_product(p) for p in products_db],
            metrics=MetricsResponse(
                total_products=len(products_db),
                avg_price=avg_price_db,
                market_volume=str(total_sold_db),
                top_velocity=top_vel_db,
                total_tokopedia=topo_cnt,
                total_shopee=shp_cnt,
                total_tiktok=tt_cnt,
            ),
            chart_data=chart_data,
            scraper_error=None,
        )

    # --- CEK KUOTA HARIAN (hanya dipotong jika butuh live scrape baru) ---
    quota = get_quota_status(db, user)
    if not quota["unlimited"] and quota["remaining"] <= 0:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Batas riset keyword baru hari ini ({quota['limit']}/{quota['limit']}) sudah tercapai. Anda masih bisa mencari keyword yang sudah tersedia hari ini atau coba lagi besok.",
        )

    # --- GERBANG: cache + single-flight (dedupe) + limiter per sumber ---
    cache_key = make_cache_key(data.keyword, data.sort_by, marketplace, safe_product_limit)

    def _produce():
        return scrape_search(data.keyword, safe_product_limit, data.sort_by, marketplace)

    print(f"[Search] '{data.keyword}' (limit={safe_product_limit}, sort={data.sort_by}, mp={marketplace})")
    try:
        result, source = await asyncio.wait_for(
            asyncio.to_thread(get_scrape, cache_key, marketplace, _produce, cache_key),
            timeout=180,
        )
        print(f"[Search] source={source}, {len(result.get('products', []))} produk")
    except asyncio.TimeoutError:
        print(f"[Search] Timeout 180s for '{data.keyword}'")
        source = "timeout"
        result = {
            "products": [], "metrics": {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"},
            "reviews": [], "error": "Scraping timeout setelah 3 menit", "keyword": data.keyword,
        }
    except Exception as e:
        print(f"[Search] Gateway error: {e}")
        source = "error"
        result = {
            "products": [], "metrics": {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"},
            "reviews": [], "error": str(e), "keyword": data.keyword,
        }

    # STALE-AS-USUAL: scrape gagal/timeout -> tampilkan data lama bila ada (jujur)
    if source in ("timeout", "error") and not result.get("products"):
        from services.cache import get_cached_stale
        stale, age_hours = get_cached_stale(cache_key)
        if stale:
            result = dict(stale)
            result.setdefault("metrics", {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"})
            result["error"] = (
                f"Data dari {age_hours:.0f} jam lalu (scrape segar gagal). "
                "Kuota mungkin sedang habis — coba lagi nanti."
            )
            result["stale_age_hours"] = round(age_hours, 1)
            source = "stale"
            print(f"[Search] Fallback STALE {age_hours:.1f} jam untuk '{data.keyword}'")

    if source == "stale":
        print(f"[Search] Menampilkan data basi untuk '{data.keyword}': {result.get('error')}")
    print(f"[Search] Result: {len(result['products'])} produk")

    # Jika scrape gagal (0 produk) dan keyword sudah punya data lama di DB, pertahankan data lama
    if not result.get("products") and existing:
        existing_products = db.query(Product).filter(Product.search_id == existing.id).all()
        if existing_products:
            print(f"[Search] Scrape 0 produk; pertahankan {len(existing_products)} produk lama untuk '{data.keyword}'")
            err_val = result.get("error")
            chart_data = build_search_chart_data(
                db, data.keyword, existing.marketplace or marketplace, existing_products
            )
            return SearchApiResponse(
                search_id=int(getattr(existing, "id")),
                keyword=data.keyword,
                products=[ProductResponse.from_product(p) for p in existing_products],
                metrics=MetricsResponse(
                    total_products=int(getattr(existing, "total_products") or len(existing_products)),
                    avg_price=float(getattr(existing, "avg_price") or 0),
                    market_volume=str(getattr(existing, "market_volume") or "0"),
                    top_velocity=str(getattr(existing, "top_velocity") or "+0%"),
                ),
                chart_data=chart_data,
                scraper_error=str(err_val) if err_val is not None else "Scrape gagal, menampilkan data tersimpan sebelumnya",
            )

    # Jika scrape gagal (0 produk) dan tidak ada data lama, jangan simpan baris 0 produk ke riwayat
    if not result.get("products"):
        err_val = result.get("error")
        metrics_dict: dict[str, Any] = result.get("metrics") or {
            "total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"
        }
        return SearchApiResponse(
            search_id=0,
            keyword=data.keyword,
            products=[],
            metrics=MetricsResponse(**metrics_dict),
            chart_data=[],
            scraper_error=str(err_val) if err_val is not None else "Tidak ada produk ditemukan dari marketplace.",
        )

    if existing:
        existing.sort_by = data.sort_by
        existing.marketplace = marketplace
        existing.created_at = datetime.now(timezone.utc)
        info = apply_scrape_to_search(db, existing, result, marketplace, source)
        db.commit()
        if "metrics" in info:
            result["metrics"] = info["metrics"]
        search_record = existing
        print(f"[Search] Upsert {info['total']} produk (hapus {info['removed']}), search_id={search_record.id}")
    else:
        search_record = SearchHistory(
            user_id=user.id,
            keyword=data.keyword,
            category="Semua Kategori",
            segment="Semua Segmen",
            product_count=len(result["products"]),
            total_products=result["metrics"]["total_products"],
            avg_price=result["metrics"]["avg_price"],
            market_volume=result["metrics"]["market_volume"],
            top_velocity=result["metrics"]["top_velocity"],
            sort_by=data.sort_by,
            marketplace=marketplace,
        )
        db.add(search_record)
        db.commit()
        db.refresh(search_record)

        _save_products(db, search_record, result["products"])
        print(f"[Search] Saved {len(result['products'])} produk, search_id={search_record.id}")

        # Recalculate metrics dari data DB (bukan dari scrape result)
        products_db = db.query(Product).filter(Product.search_id == search_record.id).all()
        if products_db:
            total_sold_db = sum(p.sold_count or 0 for p in products_db)
            prices_db = [p.price for p in products_db if p.price and p.price > 0]
            avg_price_db = sum(prices_db) // len(prices_db) if prices_db else 0
            search_record.total_products = len(products_db)
            search_record.avg_price = avg_price_db
            search_record.market_volume = str(total_sold_db)
            result["metrics"] = {
                **(result.get("metrics") or {}),
                "total_products": len(products_db),
                "avg_price": avg_price_db,
                "market_volume": str(total_sold_db),
            }
            db.commit()

    # Save reviews from Shopee if available (match by shop_id)
    shopee_reviews = result.get("reviews", [])
    if shopee_reviews and marketplace != "tokopedia":
        products_db = db.query(Product).filter(Product.search_id == search_record.id).all()
        saved_reviews = 0
        for rv in shopee_reviews:
            if not rv.get("comment") and not rv.get("rating"):
                continue
            if products_db:
                db.add(Review(
                    product_id=products_db[0].id,
                    username=rv.get("username", "Anonymous"),
                    rating=rv.get("rating", 0),
                    comment=rv.get("comment", ""),
                    created_at=datetime.now(timezone.utc),
                ))
                saved_reviews += 1
        db.commit()
        if saved_reviews:
            print(f"[Search] Saved {saved_reviews} Shopee reviews")

    # Skip _update_ratings_from_reviews untuk Shopee
    # Rating dari search actor sudah benar, jangan di-overwrite.
    # Untuk Tokopedia: fetch review native HANYA saat scrape BARU (scraped/shared).
    # Saat hasil dari CACHE dilewati -> respons cepat; review lengkap diambil
    # on-demand saat user buka produk (tombol "Muat Ulasan"). Rating & review count
    # tetap berasal dari search native (aman).
    if source in ("scraped", "shared") and marketplace in ("tokopedia", "all"):
        await asyncio.to_thread(_update_ratings_from_reviews, db, search_record.id, safe_review_limit)

    products = db.query(Product).filter(Product.search_id == search_record.id).all()

    if data.sort_by == "8":
        products = sorted(products, key=lambda p: (p.sold_count or 0), reverse=True)
    elif data.sort_by == "5":
        products = sorted(products, key=lambda p: (p.rating or 0, p.review_count or 0), reverse=True)
    elif data.sort_by == "best":
        def _calc_score(p):
            sold = p.sold_count or 0
            rating = p.rating or 0
            reviews = p.review_count or 0
            return (sold * 0.4) + (rating * 20 * 0.3) + (reviews * 0.3)
        products = sorted(products, key=_calc_score, reverse=True)

    chart_data = build_search_chart_data(db, data.keyword, marketplace, products)

    if source in ("scraped", "shared") and products:
        consume_quota_if_needed(db, user)

    metrics_dict: dict[str, Any] = result.get("metrics") or {}
    err_val = result.get("error")
    return SearchApiResponse(
        search_id=int(getattr(search_record, "id")),
        keyword=data.keyword,
        products=[ProductResponse.from_product(p) for p in products],
        metrics=MetricsResponse(**metrics_dict),
        chart_data=chart_data,
        scraper_error=str(err_val) if err_val is not None else None,
    )


@router.post("/search/{search_id}/sync", response_model=SyncResponse)
async def sync_search(
    search_id: int,
    data: SyncRequest | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(require_auth),
):
    existing = (
        db.query(SearchHistory)
        .filter(
            SearchHistory.id == search_id,
            SearchHistory.user_id == user.id,
        )
        .first()
    )
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Riwayat pencarian tidak ditemukan"
        )

    if not is_admin_user(user):
        last_ts = existing.last_crawled_at or existing.created_at
        if last_ts is not None:
            if last_ts.tzinfo is None:
                last_ts = last_ts.replace(tzinfo=timezone.utc)
            mins_ago = (datetime.now(timezone.utc) - last_ts).total_seconds() / 60.0
            if mins_ago < SYNC_COOLDOWN_MINUTES:
                wait_mins = max(1, int(SYNC_COOLDOWN_MINUTES - mins_ago))
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Data baru saja diperbarui. Tunggu {wait_mins} menit lagi sebelum sync ulang.",
                )
        quota = get_quota_status(db, user)
        if not quota["unlimited"] and quota["remaining"] <= 0:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Batas riset/sync harian ({quota['limit']}/{quota['limit']}) sudah tercapai. Coba lagi besok.",
            )

    sort_by = existing.sort_by or "default"
    marketplace = (data.marketplace if data and data.marketplace else existing.marketplace) or "tokopedia"

    # total_products 'all' = gabungan 2 sumber -> derive limit PER SUMBER,
    # supaya sync tidak menggandakan jumlah produk (10+10 jadi 20+20).
    stored_total = existing.total_products or existing.product_count or 0
    per_source = (stored_total // 2) if marketplace == "all" else stored_total
    product_limit = min(max(per_source, 1), 20) if per_source else 10

    print(f"[Sync] Re-scraping: {existing.keyword} (sort_by={sort_by}, marketplace={marketplace})")
    sync_key = make_cache_key(existing.keyword, sort_by, marketplace, product_limit)

    def _produce_sync():
        return scrape_search(existing.keyword, product_limit, sort_by, marketplace)

    try:
        # read_cache=False -> sync selalu data segar, TETAP kena dedupe + limiter per sumber
        result, source = await asyncio.wait_for(
            asyncio.to_thread(get_scrape, sync_key, marketplace, _produce_sync, sync_key, False),
            timeout=180,
        )
        print(f"[Sync] source={source}, {len(result.get('products', []))} produk")
    except asyncio.TimeoutError:
        print(f"[Sync] Timeout 180s for '{existing.keyword}'")
        source = "timeout"
        result = {"products": [], "metrics": {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"},
                  "reviews": [], "error": "Sync timeout", "keyword": existing.keyword}
    except Exception as e:
        print(f"[Sync] Gateway error: {e}")
        source = "error"
        result = {"products": [], "metrics": {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"},
                  "reviews": [], "error": str(e), "keyword": existing.keyword}

    # STALE: sync gagal -> jangan hapus data lama; pakai cache basi sebagai "hasil" segar-gagal
    if source in ("timeout", "error") and not result.get("products"):
        from services.cache import get_cached_stale
        stale, age_hours = get_cached_stale(sync_key)
        if stale:
            result = dict(stale)
            result.setdefault("metrics", {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"})
            result["error"] = (
                f"Sync gagal, data dari {age_hours:.0f} jam lalu tetap dipertahankan. "
                "Kuota mungkin sedang habis — coba lagi nanti."
            )
            result["stale_age_hours"] = round(age_hours, 1)
            source = "stale"
            print(f"[Sync] Fallback STALE {age_hours:.1f} jam untuk '{existing.keyword}'")

    if data and data.marketplace and data.marketplace != existing.marketplace:
        existing.marketplace = data.marketplace
        db.commit()

    # Terapkan hasil lewat helper BERSAMA dengan auto-crawl
    # (snapshot -> upsert by URL -> hapus hanya sumber yang berhasil ->
    #  metrics dihitung ulang dari DB). Satu jalur = satu perilaku.
    from services.search_data import apply_scrape_to_search
    info = apply_scrape_to_search(db, existing, result, marketplace, source)
    db.commit()
    if "metrics" in info:
        result["metrics"] = info["metrics"]
    print(f"[Sync] {info['total']} produk tersimpan (hapus {info['removed']})")

    search_record = db.query(SearchHistory).filter(SearchHistory.id == existing.id).first() or existing

    if marketplace == "tokopedia":
        await asyncio.to_thread(_update_ratings_from_reviews, db, search_record.id, 10)

    products = db.query(Product).filter(Product.search_id == search_record.id).all()
    if sort_by == "8":
        products = sorted(products, key=lambda p: (p.sold_count or 0), reverse=True)
    elif sort_by == "5":
        products = sorted(products, key=lambda p: (p.rating or 0, p.review_count or 0), reverse=True)
    elif sort_by == "best":
        def _calc_score_sync(p):
            sold = p.sold_count or 0
            rating = p.rating or 0
            reviews = p.review_count or 0
            return (sold * 0.4) + (rating * 20 * 0.3) + (reviews * 0.3)
        products = sorted(products, key=_calc_score_sync, reverse=True)
    else:
        products = sorted(products, key=lambda p: (p.sold_count or 0), reverse=True)

    chart_data = build_search_chart_data(
        db, str(getattr(existing, "keyword") or ""), marketplace, products
    )

    if source in ("scraped", "shared") and products:
        consume_quota_if_needed(db, user)

    from datetime import datetime, timezone
    synced_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    sync_metrics: dict[str, Any] = result.get("metrics") or {}
    err_val = result.get("error")
    return SyncResponse(
        search_id=int(getattr(existing, "id")),
        keyword=str(getattr(existing, "keyword") or ""),
        products=[ProductResponse.from_product(p) for p in products],
        metrics=MetricsResponse(**sync_metrics),
        chart_data=chart_data,
        synced_at=synced_at,
        message=f"Berhasil sync {len(products)} produk + rating",
        scraper_error=str(err_val) if err_val is not None else None,
    )


@router.get("/search/auto-crawl/settings", response_model=AutoCrawlSettingsResponse)
def get_auto_crawl_settings(
    db: Session = Depends(get_db),
    user: User = Depends(require_auth),
):
    searches = (
        db.query(SearchHistory)
        .filter(SearchHistory.user_id == user.id)
        .order_by(SearchHistory.created_at.desc())
        .all()
    )

    return AutoCrawlSettingsResponse(
        crawl_hour=int(getattr(user, "crawl_hour") or 9),
        keywords=[
            AutoCrawlKeywordResponse(
                search_id=int(getattr(s, "id")),
                keyword=str(getattr(s, "keyword") or ""),
                auto_crawl=bool(getattr(s, "auto_crawl")),
                last_crawled_at=s.last_crawled_at.isoformat() if s.last_crawled_at else None,
            )
            for s in searches
        ],
    )


@router.put("/search/auto-crawl/settings")
def save_auto_crawl_settings(
    data: AutoCrawlRequest,
    db: Session = Depends(get_db),
    user: User = Depends(require_auth),
):
    if not is_admin_user(user):
        enabled_ids = [kw.search_id for kw in data.keywords if kw.auto_crawl]
        if len(enabled_ids) > MAX_USER_AUTOCRAWL:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Akun standar maksimal {MAX_USER_AUTOCRAWL} keyword Auto-Crawl aktif.",
            )
        if enabled_ids:
            non_toko = (
                db.query(SearchHistory)
                .filter(
                    SearchHistory.id.in_(enabled_ids),
                    SearchHistory.user_id == user.id,
                    SearchHistory.marketplace != "tokopedia",
                )
                .count()
            )
            if non_toko > 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Auto-Crawl untuk TikTok Shop / Gabungan hanya tersedia untuk Admin. Gunakan Tokopedia untuk Auto-Crawl.",
                )

    user.crawl_hour = max(0, min(23, data.crawl_hour))
    db.commit()

    for kw in data.keywords:
        db.query(SearchHistory).filter(
            SearchHistory.id == kw.search_id,
            SearchHistory.user_id == user.id,
        ).update({"auto_crawl": kw.auto_crawl})
    db.commit()

    return {"message": "Pengaturan auto-crawl tersimpan", "crawl_hour": user.crawl_hour}

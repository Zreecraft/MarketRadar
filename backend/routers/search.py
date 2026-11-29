from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timezone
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
        and p.shopee_url and ((p.sold_count or 0) > 0 or (p.review_count or 0) > 0)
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
    if existing:
        existing_products = db.query(Product).filter(Product.search_id == existing.id).all()
        for p in existing_products:
            db.add(ProductSnapshot(
                product_id=p.id,
                product_name=p.name,
                review_count=p.review_count or 0,
                sold_count=p.sold_count or 0,
                price=p.price or 0,
                rating=p.rating or 0,
            ))
        db.flush()

        db.query(Review).filter(
            Review.product_id.in_(
                db.query(Product.id).filter(Product.search_id == existing.id)
            )
        ).delete(synchronize_session=False)
        db.query(Product).filter(Product.search_id == existing.id).delete()
        db.delete(existing)
        db.commit()

    safe_product_limit = min(data.product_limit, 20)
    marketplace = data.marketplace or "tokopedia"
    safe_review_limit = min(data.review_limit, 10) if marketplace == "all" else min(data.review_limit, 40)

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

    snapshots = db.query(ProductSnapshot).filter(
        ProductSnapshot.product_id.in_([p.id for p in products])
    ).order_by(ProductSnapshot.scraped_at.asc()).all()
    snapshot_data = [
        {
            "product_id": s.product_id,
            "review_count": s.review_count or 0,
            "sold_count": s.sold_count or 0,
            "scraped_at": s.scraped_at.isoformat() if s.scraped_at else "",
        }
        for s in snapshots
    ]
    snapshot_chart = generate_chart_data_from_snapshots(snapshot_data)

    all_reviews = []
    for p in products:
        try:
            reviews = db.query(Review).filter(Review.product_id == p.id).all()
            for r in reviews:
                all_reviews.append({"created_at": r.created_at.isoformat() if r.created_at else ""})
        except Exception:
            pass
    review_chart = generate_chart_data_from_reviews(all_reviews, data.keyword)

    if snapshot_chart or review_chart:
        combined = combine_chart_data(snapshot_chart, review_chart)
        chart_data = [ChartDataPoint(**d) for d in combined]
    else:
        if marketplace == "all":
            topo_products = [p for p in result["products"] if (p.get("marketplace") or "tokopedia") == "tokopedia"]
            shopee_products = [p for p in result["products"] if p.get("marketplace") == "shopee"]
            chart_data_raw = []
            if topo_products:
                chart_data_raw += generate_chart_data(data.keyword, topo_products, marketplace="tokopedia")
            if shopee_products:
                chart_data_raw += generate_chart_data(data.keyword, shopee_products, marketplace="shopee")
        else:
            chart_data_raw = generate_chart_data(data.keyword, result["products"], marketplace=marketplace)
        chart_data = [ChartDataPoint(**d) for d in chart_data_raw]

    return SearchApiResponse(
        search_id=search_record.id,
        keyword=data.keyword,
        products=[ProductResponse.from_product(p) for p in products],
        metrics=MetricsResponse(**result["metrics"]),
        chart_data=chart_data,
        scraper_error=result.get("error"),
    )


@router.post("/search/{search_id}/sync", response_model=SyncResponse)
async def sync_search(
    search_id: int,
    data: SyncRequest = None,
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

    existing_products = db.query(Product).filter(Product.search_id == existing.id).all()

    for p in existing_products:
        db.add(ProductSnapshot(
            product_id=p.id,
            product_name=p.name,
            review_count=p.review_count or 0,
            sold_count=p.sold_count or 0,
            price=p.price or 0,
            rating=p.rating or 0,
        ))
    db.flush()

    existing_map = {p.shopee_url: p for p in existing_products}
    scraped_urls = set()

    for p_data in result["products"]:
        url = p_data.get("shopee_url", "")
        scraped_urls.add(url)
        # Label dari sumber data aslinya; fallback tebak dari URL supaya tidak
        # pernah salah label (dulu fallback-nya 'all' -> produk Tokopedia bisa
        # ber-label 'all' dan hilang dari filter "Tokopedia").
        product_marketplace = p_data.get("marketplace") or (
            "shopee" if "shopee" in (url or "") else "tokopedia"
        )

        if url in existing_map:
            product = existing_map[url]
            product.sold_count = p_data.get("sold_count", product.sold_count) or product.sold_count
            product.rating = p_data.get("rating", product.rating) or product.rating
            product.price = p_data.get("price", product.price) or product.price
            product.review_count = p_data.get("review_count", product.review_count) or product.review_count
            product.velocity = p_data.get("velocity", product.velocity) or product.velocity
            product.image_url = p_data.get("image_url", product.image_url) or product.image_url
            product.marketplace = product_marketplace
        else:
            db.add(Product(
                search_id=existing.id,
                name=p_data.get("name", ""),
                price=p_data.get("price", 0) or 0,
                sold_count=p_data.get("sold_count", 0) or 0,
                rating=p_data.get("rating", 0) or 0,
                review_count=p_data.get("review_count", 0) or 0,
                shop_name=p_data.get("shop_name", ""),
                image_url=p_data.get("image_url", ""),
                shopee_url=url,
                velocity=p_data.get("velocity", "0%/jam"),
                description=p_data.get("description", ""),
                marketplace=product_marketplace,
            ))

    if result["products"]:
        # HAPUS hanya produk milik sumber yang BERHASIL di-scrape sync ini.
        # - sync stale (scrape gagal)     -> tidak ada yang dihapus sama sekali
        # - 'all' + satu sumber error     -> produk sumber gagal dipertahankan
        # - sync sumber tunggal           -> hanya baris sumber itu yang di-mirror
        # Dulu semua produk yang tidak ada di hasil ikut terhapus -> data
        # marketplace tiba-tiba lenyap/timbul sepihak ("nggak balance").
        if source == "stale":
            covered = set()
        elif marketplace == "all":
            status_map = result.get("source_status") or {}
            if status_map:
                covered = {mp for mp, st in status_map.items() if st == "ok"}
            else:
                # fallback untuk cache lama tanpa status: sumber yang terwakili
                covered = {(p.get("marketplace") or "tokopedia") for p in result["products"]}
            covered &= {"tokopedia", "shopee"}
        else:
            covered = {marketplace}

        removed = 0
        for p in existing_products:
            if (p.marketplace or "tokopedia") not in covered:
                continue  # sumber tidak ikut di-scrape / gagal -> data dipertahankan
            if p.shopee_url and p.shopee_url not in scraped_urls:
                db.query(Review).filter(Review.product_id == p.id).delete()
                db.delete(p)
                removed += 1
        print(f"[Sync] Hapus {removed} produk lama (covered={sorted(covered) or 'tidak ada'}), "
              f"pertahankan {len(existing_products) - removed}")
    else:
        print(f"[Sync] Scrape returned 0 products, keeping {len(existing_products)} existing products")

    db.commit()

    search_record = db.query(SearchHistory).filter(SearchHistory.id == existing.id).first()
    products_after = db.query(Product).filter(Product.search_id == existing.id).all()
    search_record.product_count = len(products_after)
    if products_after:
        # Hitung ulang dari DB: baris tersimpan kini bisa LEBIH BANYAK dari
        # hasil scrape (produk sumber yang gagal ikut dipertahankan), jadi angka
        # harus mencerminkan data yang benar-benar tampil — bukan scrape mentah.
        total_sold = sum(p.sold_count or 0 for p in products_after)
        prices = [p.price for p in products_after if p.price and p.price > 0]
        avg_price = sum(prices) // len(prices) if prices else 0
        n_topo = sum(1 for p in products_after if (p.marketplace or "tokopedia") == "tokopedia")
        n_shopee = sum(1 for p in products_after if (p.marketplace or "") == "shopee")
        search_record.total_products = len(products_after)
        search_record.avg_price = avg_price
        search_record.market_volume = str(total_sold)
        search_record.top_velocity = result["metrics"].get("top_velocity", search_record.top_velocity)
        result["metrics"] = {
            **result["metrics"],
            "total_products": len(products_after),
            "avg_price": avg_price,
            "market_volume": str(total_sold),
            "total_tokopedia": n_topo,
            "total_shopee": n_shopee,
        }
    db.commit()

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

    snapshots = db.query(ProductSnapshot).filter(
        ProductSnapshot.product_id.in_([p.id for p in products])
    ).order_by(ProductSnapshot.scraped_at.asc()).all()
    snapshot_data = [
        {
            "product_id": s.product_id,
            "review_count": s.review_count or 0,
            "sold_count": s.sold_count or 0,
            "scraped_at": s.scraped_at.isoformat() if s.scraped_at else "",
        }
        for s in snapshots
    ]
    snapshot_chart = generate_chart_data_from_snapshots(snapshot_data)

    all_reviews = []
    for p in products:
        try:
            reviews = db.query(Review).filter(Review.product_id == p.id).all()
            for r in reviews:
                all_reviews.append({"created_at": r.created_at.isoformat() if r.created_at else ""})
        except Exception:
            pass
    review_chart = generate_chart_data_from_reviews(all_reviews, existing.keyword)

    if snapshot_chart or review_chart:
        combined = combine_chart_data(snapshot_chart, review_chart)
        chart_data = [ChartDataPoint(**d) for d in combined]
    else:
        if marketplace == "all":
            topo_products = [p for p in result["products"] if (p.get("marketplace") or "tokopedia") == "tokopedia"]
            shopee_products = [p for p in result["products"] if p.get("marketplace") == "shopee"]
            chart_data_raw = []
            if topo_products:
                chart_data_raw += generate_chart_data(existing.keyword, topo_products, marketplace="tokopedia")
            if shopee_products:
                chart_data_raw += generate_chart_data(existing.keyword, shopee_products, marketplace="shopee")
        else:
            chart_data_raw = generate_chart_data(existing.keyword, result["products"], marketplace=marketplace)
        chart_data = [ChartDataPoint(**d) for d in chart_data_raw]

    from datetime import datetime, timezone
    synced_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    return SyncResponse(
        search_id=existing.id,
        keyword=existing.keyword,
        products=[ProductResponse.from_product(p) for p in products],
        metrics=MetricsResponse(**result["metrics"]),
        chart_data=chart_data,
        synced_at=synced_at,
        message=f"Berhasil sync {len(products)} produk + rating",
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
        crawl_hour=user.crawl_hour or 9,
        keywords=[
            AutoCrawlKeywordResponse(
                search_id=s.id,
                keyword=s.keyword,
                auto_crawl=s.auto_crawl or False,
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
    user.crawl_hour = max(0, min(23, data.crawl_hour))
    db.commit()

    for kw in data.keywords:
        db.query(SearchHistory).filter(
            SearchHistory.id == kw.search_id,
            SearchHistory.user_id == user.id,
        ).update({"auto_crawl": kw.auto_crawl})
    db.commit()

    return {"message": "Pengaturan auto-crawl tersimpan", "crawl_hour": user.crawl_hour}

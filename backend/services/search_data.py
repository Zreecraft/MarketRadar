"""
apply_scrape_to_search() - SATU jalur penerapan hasil scrape ke riwayat pencarian.

Dipakai oleh:
  - routers/search.py  (sync manual)
  - services/scheduler.py (auto-crawl)

Supaya KEDUANYA berperilaku identik dan aman:
  1. Snapshot dulu (riwayat chart sebelum data berubah)
  2. Upsert produk by URL - label marketplace dari sumber aslinya
  3. HAPUS hanya baris milik sumber yang BERHASIL di-scrape (covered):
       - source 'stale'        -> nihil penghapusan (scrape gagal)
       - 'all' + sumber error  -> baris sumber gagal dipertahankan
       - sumber tunggal        -> hanya baris sumber itu yang di-mirror
     (dulu auto-crawl menghapus SEMUA produk tanpa syarat -> data bisa
      lenyap permanen tiap malam bila scrape gagal separuh)
  4. Metrics dihitung ULANG dari DB (bukan scrape mentah) supaya angka
     mencerminkan data yang benar-benar tersimpan

Helper TIDAK commit - caller yang commit (atau rollback bila gagal).
"""
from models import Product, ProductSnapshot, Review


def _covered_sources(result: dict, marketplace: str, source: str) -> set:
    """Sumber yang barisnya BOLEH dihapus/di-mirror pada sync ini."""
    if source == "stale":
        return set()  # scrape gagal, pakai cache basi -> jangan hapus apa pun
    if marketplace == "all":
        status_map = result.get("source_status") or {}
        if status_map:
            covered = {mp for mp, st in status_map.items() if st == "ok"}
        else:
            # fallback untuk cache lama tanpa status: sumber yang terwakili
            covered = {(p.get("marketplace") or "tokopedia") for p in result.get("products", [])}
        return covered & {"tokopedia", "shopee", "tiktok"}
    return {marketplace}


def apply_scrape_to_search(db, search, result: dict, marketplace: str, source: str) -> dict:
    """
    Terapkan hasil scrape ke `search` dengan aman. Return info:
    {"removed", "kept", "total", "metrics"?} - TIDAK commit.
    """
    products_data = result.get("products") or []
    existing_products = db.query(Product).filter(Product.search_id == search.id).all()

    # 1) Snapshot dulu - riwayat chart sebelum data berubah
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

    # 2) Upsert by URL; label marketplace dari sumber asli (fallback tebak URL)
    existing_map = {p.shopee_url: p for p in existing_products}
    scraped_urls = set()

    for p_data in products_data:
        url = p_data.get("shopee_url", "")
        scraped_urls.add(url)
        product_marketplace = p_data.get("marketplace") or (
            "shopee" if "shopee" in (url or "") else ("tiktok" if "tiktok.com" in (url or "") else "tokopedia")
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
                search_id=search.id,
                name=p_data.get("name", "") or "",
                price=p_data.get("price", 0) or 0,
                sold_count=p_data.get("sold_count", 0) or 0,
                rating=p_data.get("rating", 0) or 0,
                review_count=p_data.get("review_count", 0) or 0,
                shop_name=p_data.get("shop_name", "") or "",
                image_url=p_data.get("image_url", "") or "",
                shopee_url=url,
                velocity=p_data.get("velocity", "0%/jam") or "0%/jam",
                description=p_data.get("description", "") or "",
                marketplace=product_marketplace,
            ))

    # 3) Hapus hanya baris milik sumber yang berhasil di-scrape
    removed = 0
    if products_data:
        covered = _covered_sources(result, marketplace, source)
        for p in existing_products:
            if (p.marketplace or "tokopedia") not in covered:
                continue  # sumber tidak ikut di-scrape / gagal -> data dipertahankan
            if p.shopee_url and p.shopee_url not in scraped_urls:
                db.query(Review).filter(Review.product_id == p.id).delete()
                db.delete(p)
                removed += 1
        print(f"[SearchData] '{search.keyword}': hapus {removed} produk lama "
              f"(covered={sorted(covered) or 'tidak ada'}), "
              f"pertahankan {len(existing_products) - removed}")
    else:
        print(f"[SearchData] '{search.keyword}': scrape 0 produk -> "
              f"pertahankan {len(existing_products)} produk lama")

    # 4) Metrics dihitung ulang dari DB (bukan scrape mentah)
    db.flush()
    products_after = db.query(Product).filter(Product.search_id == search.id).all()
    search.product_count = len(products_after)

    info = {
        "removed": removed,
        "kept": len(products_after),
        "total": len(products_after),
    }

    if products_after:
        total_sold = sum(p.sold_count or 0 for p in products_after)
        prices = [p.price for p in products_after if p.price and p.price > 0]
        avg_price = sum(prices) // len(prices) if prices else 0
        n_topo = sum(1 for p in products_after if (p.marketplace or "tokopedia") == "tokopedia")
        n_shopee = sum(1 for p in products_after if (p.marketplace or "") == "shopee")
        n_tiktok = sum(1 for p in products_after if (p.marketplace or "") == "tiktok")

        search.total_products = len(products_after)
        search.avg_price = avg_price
        search.market_volume = str(total_sold)
        search.top_velocity = (result.get("metrics") or {}).get("top_velocity", search.top_velocity)

        info["metrics"] = {
            **(result.get("metrics") or {}),
            "total_products": len(products_after),
            "avg_price": avg_price,
            "market_volume": str(total_sold),
            "total_tokopedia": n_topo,
            "total_shopee": n_shopee,
            "total_tiktok": n_tiktok,
        }

    return info


def build_search_chart_data(db, keyword: str, marketplace: str, products: list) -> list:
    """
    Satu helper terpadu untuk membangun chart_data di search, sync, dan history
    agar grafik selalu sinkron lintas halaman.
    """
    from schemas import ChartDataPoint
    from services.mock_scraper import (
        generate_chart_data,
        generate_chart_data_from_snapshots,
        generate_chart_data_from_reviews,
        combine_chart_data,
    )

    if not products:
        return []

    mp = marketplace or "tokopedia"
    product_dicts = [
        {
            "name": p.name,
            "price": p.price,
            "sold_count": p.sold_count,
            "rating": p.rating,
            "review_count": p.review_count,
            "shop_name": p.shop_name,
            "image_url": p.image_url,
            "shopee_url": p.shopee_url,
            "velocity": p.velocity,
            "marketplace": p.marketplace or "tokopedia",
        }
        for p in products
    ]

    if mp == "all":
        topo_dicts = [p for p in product_dicts if p["marketplace"] == "tokopedia"]
        tiktok_dicts = [p for p in product_dicts if p["marketplace"] == "tiktok"]
        shopee_dicts = [p for p in product_dicts if p["marketplace"] == "shopee"]
        chart_data_raw = []
        if topo_dicts:
            chart_data_raw += generate_chart_data(keyword, topo_dicts, marketplace="tokopedia")
        if tiktok_dicts:
            chart_data_raw += generate_chart_data(keyword, tiktok_dicts, marketplace="tiktok")
        if shopee_dicts:
            chart_data_raw += generate_chart_data(keyword, shopee_dicts, marketplace="shopee")
        return [ChartDataPoint(**d) for d in chart_data_raw]

    product_ids = [p.id for p in products]
    snapshots = (
        db.query(ProductSnapshot)
        .filter(ProductSnapshot.product_id.in_(product_ids))
        .order_by(ProductSnapshot.scraped_at.asc())
        .all()
    )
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
    reviews_rows = db.query(Review).filter(Review.product_id.in_(product_ids)).all()
    for r in reviews_rows:
        all_reviews.append({"created_at": r.created_at.isoformat() if r.created_at else ""})
    review_chart = generate_chart_data_from_reviews(all_reviews, keyword)

    # Pakai data snapshot asli hanya jika sudah terkumpul >= 5 hari snapshot;
    # jika belum (keyword baru / review tersebar lintas tahun), tampilkan kurva 30 hari.
    if len(snapshot_chart) >= 5:
        combined = combine_chart_data(snapshot_chart, review_chart)
        return [ChartDataPoint(**d) for d in combined]

    try:
        chart_data_raw = generate_chart_data(keyword, product_dicts, marketplace=mp)
    except Exception:
        chart_data_raw = []
    return [ChartDataPoint(**d) for d in chart_data_raw]

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import asyncio
from database import get_db
from models import SearchHistory, Product, Review, User, ProductSnapshot
from schemas import SearchHistoryResponse, SearchDetailResponse, ProductResponse, ChartDataPoint
from routers.auth import require_auth
from services.mock_scraper import generate_chart_data, generate_chart_data_from_snapshots, generate_chart_data_from_reviews, combine_chart_data

router = APIRouter(prefix="/api/history", tags=["history"])


@router.get("", response_model=list[SearchHistoryResponse])
def get_history(
    db: Session = Depends(get_db),
    user: User = Depends(require_auth),
):
    searches = (
        db.query(SearchHistory)
        .filter(SearchHistory.user_id == user.id)
        .order_by(SearchHistory.created_at.desc())
        .all()
    )
    result = []
    for s in searches:
        products = db.query(Product).filter(Product.search_id == s.id).all()
        avg_rating = 0.0
        if products:
            valid = [p.rating for p in products if p.rating > 0]
            avg_rating = round(sum(valid) / len(valid), 1) if valid else 0.0
        data = SearchHistoryResponse.model_validate(s)
        data.avg_rating = avg_rating
        result.append(data)
    return result


@router.get("/{search_id}", response_model=SearchDetailResponse)
async def get_search_detail(
    search_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_auth),
):
    search = (
        db.query(SearchHistory)
        .filter(
            SearchHistory.id == search_id,
            SearchHistory.user_id == user.id,
        )
        .first()
    )
    if not search:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Riwayat pencarian tidak ditemukan"
        )

    products = (
        db.query(Product)
        .filter(Product.search_id == search_id)
        .all()
    )

    # Auto re-scrape jika products kosong — PAKAI marketplace & limit tersimpan
    # (dulu hardcoded 'tokopedia'/20 -> riwayat shopee/all bisa berubah jadi
    # tokopedia semua). Juga lewat gerbang get_scrape (cache + dedupe + limiter).
    if len(products) == 0:
        print(f"[History] Products kosong untuk '{search.keyword}', re-scraping...")
        from scraper.adapter import scrape_products
        from services.cache import make_cache_key
        from services.scrape_manager import get_scrape

        mp = search.marketplace or "tokopedia"
        stored_total = search.total_products or search.product_count or 0
        per_source = (stored_total // 2) if mp == "all" else stored_total
        limit = min(max(per_source, 1), 20) if per_source else 20
        cache_key = make_cache_key(search.keyword, search.sort_by or "default", mp, limit)

        def _produce():
            return scrape_products(search.keyword, limit, marketplace=mp)

        try:
            result, _source = await asyncio.wait_for(
                asyncio.to_thread(get_scrape, cache_key, mp, _produce, cache_key),
                timeout=180,
            )
        except Exception as e:
            print(f"[History] Re-scrape gagal: {e}")
            result = {
                "products": [],
                "metrics": {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"},
                "error": str(e),
                "keyword": search.keyword,
            }

        if result.get("products"):
            search.product_count = len(result["products"])
            search.total_products = result["metrics"]["total_products"]
            search.avg_price = result["metrics"]["avg_price"]
            search.market_volume = result["metrics"]["market_volume"]
            search.top_velocity = result["metrics"]["top_velocity"]

            for p in result["products"]:
                p_url = p.get("shopee_url") or ""
                product = Product(
                    search_id=search.id,
                    name=p["name"],
                    price=p["price"],
                    sold_count=p["sold_count"],
                    rating=p["rating"],
                    review_count=p["review_count"],
                    shop_name=p["shop_name"],
                    image_url=p["image_url"],
                    shopee_url=p["shopee_url"],
                    velocity=p["velocity"],
                    # label dari sumber asli (fallback tebak dari URL) — jangan
                    # pernah pakai default 'tokopedia' buta untuk riwayat shopee/all
                    marketplace=p.get("marketplace")
                    or ("shopee" if "shopee" in p_url else "tokopedia"),
                )
                db.add(product)
            db.commit()

            products = (
                db.query(Product)
                .filter(Product.search_id == search_id)
                .all()
            )

    product_dicts = [
        {
            "name": p.name, "price": p.price, "sold_count": p.sold_count,
            "rating": p.rating, "review_count": p.review_count,
            "shop_name": p.shop_name, "image_url": p.image_url,
            "shopee_url": p.shopee_url, "velocity": p.velocity,
            "marketplace": p.marketplace or "tokopedia",
        }
        for p in products
    ]

    # Untuk marketplace="all", selalu generate chart data per marketplace
    if search.marketplace == "all":
        topo_dicts = [p for p in product_dicts if p["marketplace"] == "tokopedia"]
        shopee_dicts = [p for p in product_dicts if p["marketplace"] == "shopee"]
        chart_data_raw = []
        if topo_dicts:
            chart_data_raw += generate_chart_data(search.keyword, topo_dicts, marketplace="tokopedia")
        if shopee_dicts:
            chart_data_raw += generate_chart_data(search.keyword, shopee_dicts, marketplace="shopee")
        chart_points = [ChartDataPoint(**d) for d in chart_data_raw]
    else:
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
                    all_reviews.append({
                        "created_at": r.created_at.isoformat() if r.created_at else "",
                    })
            except Exception:
                pass
        review_chart = generate_chart_data_from_reviews(all_reviews, search.keyword)

        if snapshot_chart or review_chart:
            combined = combine_chart_data(snapshot_chart, review_chart)
            chart_points = [ChartDataPoint(**d) for d in combined]
        else:
            try:
                chart_data_raw = generate_chart_data(search.keyword, product_dicts, marketplace=search.marketplace or "tokopedia")
            except Exception:
                chart_data_raw = []
            chart_points = [ChartDataPoint(**d) for d in chart_data_raw]

    return SearchDetailResponse(
        search=SearchHistoryResponse.model_validate(search),
        products=[ProductResponse.from_product(p) for p in products],
        chart_data=chart_points,
    )


@router.delete("/{search_id}")
def delete_search(
    search_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_auth),
):
    search = (
        db.query(SearchHistory)
        .filter(
            SearchHistory.id == search_id,
            SearchHistory.user_id == user.id,
        )
        .first()
    )
    if not search:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Riwayat pencarian tidak ditemukan"
        )

    db.query(Product).filter(Product.search_id == search_id).delete()
    db.delete(search)
    db.commit()

    return {"message": "Riwayat berhasil dihapus"}


@router.delete("")
def clear_history(
    db: Session = Depends(get_db),
    user: User = Depends(require_auth),
):
    searches = (
        db.query(SearchHistory)
        .filter(SearchHistory.user_id == user.id)
        .all()
    )
    for s in searches:
        db.query(Product).filter(Product.search_id == s.id).delete()
        db.delete(s)
    db.commit()

    return {"message": "Semua riwayat berhasil dihapus"}

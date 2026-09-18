from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import asyncio
import time
from database import get_db
from models import SearchHistory, Product, Review, User
from schemas import SearchRequest, ScrapeRequest, SearchApiResponse, ProductResponse, MetricsResponse, ChartDataPoint, SyncResponse, AutoCrawlRequest, AutoCrawlSettingsResponse, AutoCrawlKeywordResponse
from routers.auth import require_auth
from scraper.adapter import scrape_search, scrape_product_reviews, generate_mock_reviews
from services.mock_scraper import generate_chart_data

router = APIRouter(prefix="/api", tags=["search"])


def _save_products(db, search_record, products_data):
    """Simpan produk ke DB."""
    for p in products_data:
        product = Product(
            search_id=search_record.id,
            name=p["name"],
            price=p["price"],
            sold_count=p["sold_count"],
            rating=p["rating"],
            review_count=p["review_count"],
            shop_name=p["shop_name"],
            image_url=p["image_url"],
            shopee_url=p["shopee_url"],
            velocity=p["velocity"],
            description=p.get("description", ""),
        )
        db.add(product)
    db.commit()


def _update_ratings_from_reviews(db, search_id):
    """Fetch review per produk untuk update rating real dari Tokopedia. Fallback ke mock jika gagal."""
    products = db.query(Product).filter(Product.search_id == search_id).all()
    updated = 0
    for product in products:
        if not product.shopee_url:
            continue
        try:
            reviews = scrape_product_reviews(product.shopee_url, limit=10)

            if not reviews:
                print(f"[RatingUpdate] Product {product.id}: no reviews from Apify, generating mock reviews")
                reviews = generate_mock_reviews(product.name, product.rating or 4.5, 10)

            if reviews:
                valid_ratings = [r["rating"] for r in reviews if r["rating"] > 0]
                if valid_ratings:
                    avg_rating = sum(valid_ratings) / len(valid_ratings)
                    product.rating = round(avg_rating, 1)
                    product.review_count = len(reviews)
                    updated += 1
                    print(f"[RatingUpdate] Product {product.id}: rating={product.rating}, reviews={len(reviews)}")

                    for r in reviews[:5]:
                        db.add(Review(
                            product_id=product.id,
                            username=r["username"],
                            rating=r["rating"],
                            comment=r["comment"],
                        ))
                else:
                    print(f"[RatingUpdate] Product {product.id}: reviews found but no valid ratings")
            time.sleep(1)
        except Exception as e:
            print(f"[RatingUpdate] Error for product {product.id}: {e}")

    db.commit()
    print(f"[RatingUpdate] Updated {updated}/{len(products)} rating")
    return updated


@router.post("/search", response_model=SearchApiResponse)
async def search_products(
    data: SearchRequest,
    db: Session = Depends(get_db),
    user: User = Depends(require_auth),
):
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
        db.query(Review).filter(
            Review.product_id.in_(
                db.query(Product.id).filter(Product.search_id == existing.id)
            )
        ).delete(synchronize_session=False)
        db.query(Product).filter(Product.search_id == existing.id).delete()
        db.delete(existing)
        db.commit()

    search_limit = getattr(data, "limit", 10) or 10
    print(f"[Search] Scraping: {data.keyword} (limit={search_limit})")
    result = await asyncio.to_thread(scrape_search, data.keyword, search_limit)
    print(f"[Search] Result: {len(result['products'])} produk")

    search_record = SearchHistory(
        user_id=user.id,
        keyword=data.keyword,
        category=data.category or "Semua Kategori",
        segment=data.segment or "Semua Segmen",
        product_count=len(result["products"]),
        total_products=result["metrics"]["total_products"],
        avg_price=result["metrics"]["avg_price"],
        market_volume=result["metrics"]["market_volume"],
        top_velocity=result["metrics"]["top_velocity"],
    )
    db.add(search_record)
    db.commit()
    db.refresh(search_record)

    _save_products(db, search_record, result["products"])
    print(f"[Search] Saved {len(result['products'])} produk, search_id={search_record.id}")

    await asyncio.to_thread(_update_ratings_from_reviews, db, search_record.id)

    products = db.query(Product).filter(Product.search_id == search_record.id).all()
    chart_data_raw = generate_chart_data(data.keyword, result["products"])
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

    print(f"[Sync] Re-scraping: {existing.keyword}")
    result = await asyncio.to_thread(scrape_search, existing.keyword, 10)

    db.query(Review).filter(
        Review.product_id.in_(
            db.query(Product.id).filter(Product.search_id == existing.id)
        )
    ).delete(synchronize_session=False)
    db.query(Product).filter(Product.search_id == existing.id).delete()

    search_record = db.query(SearchHistory).filter(SearchHistory.id == existing.id).first()
    search_record.product_count = len(result["products"])
    search_record.total_products = result["metrics"]["total_products"]
    search_record.avg_price = result["metrics"]["avg_price"]
    search_record.market_volume = result["metrics"]["market_volume"]
    search_record.top_velocity = result["metrics"]["top_velocity"]
    db.commit()

    _save_products(db, search_record, result["products"])

    await asyncio.to_thread(_update_ratings_from_reviews, db, search_record.id)

    products = db.query(Product).filter(Product.search_id == search_record.id).all()
    chart_data_raw = generate_chart_data(existing.keyword, result["products"])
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

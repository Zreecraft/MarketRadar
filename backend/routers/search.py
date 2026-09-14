from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import asyncio
from database import get_db
from models import SearchHistory, Product, User
from schemas import SearchRequest, SearchApiResponse, ProductResponse, MetricsResponse, ChartDataPoint
from routers.auth import require_auth
from scraper.adapter import scrape_products as scrape_shopee

router = APIRouter(prefix="/api", tags=["search"])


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

    # Jika ada cache kurang dari 24 jam DAN ada products, pakai cache
    if existing:
        from datetime import datetime, timezone, timedelta
        age = datetime.now(timezone.utc) - existing.created_at.replace(tzinfo=timezone.utc)
        if age < timedelta(hours=24) and existing.product_count > 0:
            products = (
                db.query(Product)
                .filter(Product.search_id == existing.id)
                .all()
            )
            return SearchApiResponse(
                search_id=existing.id,
                keyword=existing.keyword,
                products=[ProductResponse.model_validate(p) for p in products],
                metrics=MetricsResponse(
                    total_products=existing.total_products,
                    avg_price=existing.avg_price,
                    market_volume=existing.market_volume,
                    top_velocity=existing.top_velocity,
                ),
                chart_data=[],
            )
        else:
            # Hapus cache lama jika products kosong atau sudah expired
            db.query(Product).filter(Product.search_id == existing.id).delete()
            db.delete(existing)
            db.commit()

    print(f"[Search] Scraping Shopee untuk: {data.keyword}")
    result = await asyncio.to_thread(scrape_shopee, data.keyword, 20)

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

    for p in result["products"]:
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
        )
        db.add(product)
    db.commit()

    products = (
        db.query(Product)
        .filter(Product.search_id == search_record.id)
        .all()
    )

    chart_data = []
    if len(products) > 0:
        chart_data = generate_chart_from_products(products)

    return SearchApiResponse(
        search_id=search_record.id,
        keyword=data.keyword,
        products=[ProductResponse.model_validate(p) for p in products],
        metrics=MetricsResponse(**result["metrics"]),
        chart_data=chart_data,
        scraper_error=result.get("error"),
    )


def generate_chart_from_products(products: list) -> list[ChartDataPoint]:
    hours = [
        "00:00", "01:00", "02:00", "03:00", "04:00", "05:00",
        "06:00", "07:00", "08:00", "09:00", "10:00", "11:00",
        "12:00", "13:00", "14:00", "15:00", "16:00", "17:00",
        "18:00", "19:00", "20:00", "21:00", "22:00", "23:00",
    ]

    total_sold = sum(p.sold_count for p in products)
    avg_hourly = total_sold / 30 / 24

    pattern = [
        0.1, 0.05, 0.03, 0.02, 0.04, 0.08,
        0.15, 0.3, 0.5, 0.7, 0.85, 0.95,
        1.0, 0.8, 0.65, 0.55, 0.7, 0.9,
        1.2, 1.0, 0.75, 0.5, 0.3, 0.15,
    ]

    return [
        ChartDataPoint(
            hour=h,
            transactions=max(0, int(avg_hourly * p * 30))
        )
        for h, p in zip(hours, pattern)
    ]

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import asyncio
from database import get_db
from models import SearchHistory, Product, User
from schemas import SearchHistoryResponse, SearchDetailResponse, ProductResponse, ChartDataPoint
from routers.auth import require_auth
from services.mock_scraper import generate_chart_data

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

    # Auto re-scrape jika products kosong
    if len(products) == 0:
        print(f"[History] Products kosong untuk '{search.keyword}', re-scraping...")
        from scraper.adapter import scrape_products
        result = await asyncio.to_thread(scrape_products, search.keyword, 20)

        if result.get("products"):
            search.product_count = len(result["products"])
            search.total_products = result["metrics"]["total_products"]
            search.avg_price = result["metrics"]["avg_price"]
            search.market_volume = result["metrics"]["market_volume"]
            search.top_velocity = result["metrics"]["top_velocity"]

            for p in result["products"]:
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
        }
        for p in products
    ]
    chart_data_raw = generate_chart_data(search.keyword, product_dicts)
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

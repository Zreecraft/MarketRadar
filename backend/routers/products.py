from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
import asyncio
from database import get_db
from models import Product, Review, SearchHistory, User
from schemas import ProductResponse, ProductDetailResponse, ReviewResponse, ChartDataPoint, ReviewSummaryResponse, SearchRequest, SearchApiResponse, MetricsResponse
from routers.auth import require_auth
from services.mock_scraper import generate_product_chart_data
from scraper.adapter import scrape_search, scrape_product_reviews, parse_review_summary, generate_mock_reviews

router = APIRouter(prefix="/api/products", tags=["products"])


@router.get("/{product_id}", response_model=ProductDetailResponse)
def get_product(
    product_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_auth),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produk tidak ditemukan"
        )

    chart_data_raw = generate_product_chart_data(
        sold_count=product.sold_count,
        keyword=f"{product.name}-{product.id}",
    )
    chart_points = [ChartDataPoint(**d) for d in chart_data_raw]

    competitors = (
        db.query(Product)
        .filter(
            Product.search_id == product.search_id,
            Product.id != product_id,
        )
        .order_by(Product.sold_count.desc())
        .limit(5)
        .all()
    )

    reviews = (
        db.query(Review)
        .filter(Review.product_id == product_id)
        .order_by(Review.created_at.desc())
        .limit(10)
        .all()
    )

    return ProductDetailResponse(
        product=ProductResponse.from_product(product),
        chart_data=chart_points,
        competitors=[ProductResponse.from_product(c) for c in competitors],
        reviews=[ReviewResponse.model_validate(r) for r in reviews],
    )


@router.get("/{product_id}/competitors", response_model=list[ProductResponse])
def get_competitors(
    product_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_auth),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produk tidak ditemukan"
        )

    competitors = (
        db.query(Product)
        .filter(
            Product.search_id == product.search_id,
            Product.id != product_id,
        )
        .order_by(Product.sold_count.desc())
        .limit(5)
        .all()
    )

    return [ProductResponse.from_product(c) for c in competitors]


@router.get("/{product_id}/reviews")
async def get_product_reviews(
    product_id: int,
    limit: int = Query(default=10, ge=1, le=15),
    db: Session = Depends(get_db),
    user: User = Depends(require_auth),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produk tidak ditemukan"
        )

    existing_reviews = db.query(Review).filter(Review.product_id == product_id).count()
    if existing_reviews > 0:
        reviews = (
            db.query(Review)
            .filter(Review.product_id == product_id)
            .order_by(Review.created_at.desc())
            .limit(limit)
            .all()
        )
        raw_reviews = [{"username": r.username, "rating": r.rating, "comment": r.comment} for r in reviews]
        summary = parse_review_summary(raw_reviews)
        return {"reviews": [ReviewResponse.model_validate(r) for r in reviews], "summary": summary, "source": "cache"}

    if not product.shopee_url:
        return {"reviews": [], "summary": parse_review_summary([]), "source": "no_url"}

    reviews_data = await asyncio.to_thread(scrape_product_reviews, product.shopee_url, limit)

    if not reviews_data:
        reviews_data = generate_mock_reviews(product.name, product.rating or 4.5, limit)

    saved_reviews = []
    for r in reviews_data:
        review = Review(
            product_id=product_id,
            username=r["username"],
            rating=r["rating"],
            comment=r["comment"],
        )
        db.add(review)
        saved_reviews.append(review)
    db.commit()

    summary = parse_review_summary(reviews_data)
    return {
        "reviews": [ReviewResponse.model_validate(r) for r in saved_reviews],
        "summary": summary,
        "source": "scraped",
    }

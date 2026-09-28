from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from datetime import datetime, timezone
import asyncio
from database import get_db
from models import Product, Review, SearchHistory, User, ProductSnapshot
from schemas import ProductResponse, ProductDetailResponse, ReviewResponse, ChartDataPoint, ReviewSummaryResponse, SearchRequest, SearchApiResponse, MetricsResponse
from routers.auth import require_auth
from services.mock_scraper import generate_product_chart_data, generate_chart_data_from_snapshots, generate_chart_data_from_reviews, combine_chart_data
from scraper.adapter import scrape_search, scrape_product_reviews, parse_review_summary

router = APIRouter(prefix="/api/products", tags=["products"])


@router.get("/{product_id}", response_model=ProductDetailResponse)
def get_product(
    product_id: int,
    review_limit: int = Query(default=30, ge=1, le=40),
    db: Session = Depends(get_db),
    user: User = Depends(require_auth),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produk tidak ditemukan"
        )

    snapshots = db.query(ProductSnapshot).filter(
        ProductSnapshot.product_id == product_id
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

    reviews = db.query(Review).filter(Review.product_id == product_id).all()
    review_data = [
        {"created_at": r.created_at.isoformat() if r.created_at else ""}
        for r in reviews
    ]
    review_chart = generate_chart_data_from_reviews(review_data, f"{product.name}-{product.id}")

    if snapshot_chart and len(snapshot_chart) >= 5:
        combined = combine_chart_data(snapshot_chart, review_chart)
        chart_points = [ChartDataPoint(**d) for d in combined]
    else:
        try:
            chart_data_raw = generate_product_chart_data(
                sold_count=product.sold_count or 0,
                keyword=f"{product.name}-{product.id}",
            )
        except Exception:
            chart_data_raw = []

        if not chart_data_raw and (product.sold_count or 0) > 0:
            chart_data_raw = generate_product_chart_data(
                sold_count=product.sold_count,
                keyword=f"{product.name}-{product.id}",
            )

        if not chart_data_raw and (product.review_count or 0) > 0:
            chart_data_raw = generate_product_chart_data(
                sold_count=max(product.review_count, 24),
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
        .all()
    )

    reviews = (
        db.query(Review)
        .filter(Review.product_id == product_id)
        .order_by(Review.created_at.desc())
        .limit(review_limit)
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
    limit: int = Query(default=10, ge=1, le=40),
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

    if (product.sold_count or 0) == 0 and (product.review_count or 0) == 0:
        return {"reviews": [], "summary": parse_review_summary([]), "source": "no_sales"}

    reviews_data = await asyncio.to_thread(scrape_product_reviews, product.shopee_url, limit)

    if not reviews_data:
        return {"reviews": [], "summary": parse_review_summary([]), "source": "none"}

    saved_reviews = []
    for r in reviews_data:
        try:
            created = datetime.fromisoformat(r["created_at"]) if r.get("created_at") else datetime.now(timezone.utc)
        except Exception:
            created = datetime.now(timezone.utc)
        review = Review(
            product_id=product_id,
            username=r["username"],
            rating=r["rating"],
            comment=r["comment"],
            created_at=created,
        )
        db.add(review)
        saved_reviews.append(review)

    db.commit()

    total_reviews = db.query(Review).filter(Review.product_id == product_id).count()
    product.review_count = total_reviews
    db.commit()

    summary = parse_review_summary(reviews_data)
    return {
        "reviews": [ReviewResponse.model_validate(r) for r in saved_reviews],
        "summary": summary,
        "source": "scraped",
    }

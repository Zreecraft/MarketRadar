from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models import Product, SearchHistory, User
from schemas import ProductResponse, ProductDetailResponse, ChartDataPoint
from routers.auth import require_auth
from services.mock_scraper import generate_product_chart_data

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

    return ProductDetailResponse(
        product=ProductResponse.from_product(product),
        chart_data=chart_points,
        competitors=[ProductResponse.from_product(c) for c in competitors],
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

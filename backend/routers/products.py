from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models import Product, SearchHistory, User
from schemas import ProductResponse
from routers.auth import require_auth

router = APIRouter(prefix="/api/products", tags=["products"])


@router.get("/{product_id}", response_model=ProductResponse)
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
    return ProductResponse.model_validate(product)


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

    return [ProductResponse.model_validate(c) for c in competitors]

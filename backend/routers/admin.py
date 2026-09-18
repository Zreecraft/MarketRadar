from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
import os
from database import get_db
from models import User, SearchHistory, Product, Review
from schemas import AdminStatsResponse, AdminUserResponse
from routers.auth import require_auth

router = APIRouter(prefix="/api/admin", tags=["admin"])


def require_admin(user: User = Depends(require_auth)) -> User:
    if user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akses ditolak. Hanya admin yang diizinkan.",
        )
    return user


@router.get("/stats", response_model=AdminStatsResponse)
def get_admin_stats(
    db: Session = Depends(get_db),
    user: User = Depends(require_admin),
):
    total_users = db.query(func.count(User.id)).scalar() or 0
    total_keywords = db.query(func.count(SearchHistory.id)).scalar() or 0
    total_products = db.query(func.count(Product.id)).scalar() or 0
    total_reviews = db.query(func.count(Review.id)).scalar() or 0

    db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "marketradar.db")
    db_size_mb = 0.0
    if os.path.exists(db_path):
        db_size_mb = round(os.path.getsize(db_path) / (1024 * 1024), 2)

    api_status = "operational"
    try:
        from scraper.adapter import APIFY_TOKEN
        if not APIFY_TOKEN:
            api_status = "no_token"
    except Exception:
        api_status = "error"

    return AdminStatsResponse(
        total_users=total_users,
        total_keywords=total_keywords,
        total_products=total_products,
        total_reviews=total_reviews,
        db_size_mb=db_size_mb,
        api_status=api_status,
    )


@router.get("/users", response_model=list[AdminUserResponse])
def get_admin_users(
    db: Session = Depends(get_db),
    user: User = Depends(require_admin),
):
    users = db.query(User).order_by(User.created_at.desc()).all()
    result = []
    for u in users:
        search_count = db.query(func.count(SearchHistory.id)).filter(SearchHistory.user_id == u.id).scalar() or 0
        result.append(AdminUserResponse(
            id=u.id,
            email=u.email,
            name=u.name,
            role=u.role or "user",
            last_active_at=u.last_active_at,
            search_count=search_count,
            created_at=u.created_at,
        ))
    return result

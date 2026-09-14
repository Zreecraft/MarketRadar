from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models import SearchHistory, Product, User
from schemas import SearchHistoryResponse, SearchDetailResponse, ProductResponse
from routers.auth import require_auth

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
    return [SearchHistoryResponse.model_validate(s) for s in searches]


@router.get("/{search_id}", response_model=SearchDetailResponse)
def get_search_detail(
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

    return SearchDetailResponse(
        search=SearchHistoryResponse.model_validate(search),
        products=[ProductResponse.model_validate(p) for p in products],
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

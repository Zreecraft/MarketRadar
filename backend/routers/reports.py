from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import User
from routers.auth import require_auth

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("")
def get_reports(
    db: Session = Depends(get_db),
    user: User = Depends(require_auth),
):
    return {
        "reports": [],
        "total": 0,
        "storage": "0 MB",
    }

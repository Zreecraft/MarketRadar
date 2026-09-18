from fastapi import APIRouter, BackgroundTasks, Depends, Request
from sqlalchemy.orm import Session
from slowapi import Limiter
from slowapi.util import get_remote_address
from database import get_db
from models import User
from routers.auth import require_auth
from schemas import ReportRequest
from services.notifier import send_admin_alert

router = APIRouter(prefix="/api/reports", tags=["reports"])

limiter = Limiter(key_func=get_remote_address)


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


@router.post("")
@limiter.limit("3/5minutes")
def submit_report(
    request: Request,
    data: ReportRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    user: User = Depends(require_auth),
):
    print(f"[Reports] Report received: type={data.error_type} from user={user.id}")

    background_tasks.add_task(
        send_admin_alert,
        error_type=data.error_type,
        details=f"User: {user.email}\n\n{data.details}",
    )

    return {
        "success": True,
        "message": f"Laporan '{data.error_type}' berhasil dikirim ke admin. Terima kasih!",
    }

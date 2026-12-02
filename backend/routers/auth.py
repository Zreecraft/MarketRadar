import hashlib
import secrets
import smtplib
from email.message import EmailMessage
from datetime import datetime, timedelta, timezone
import httpx
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from config import GOOGLE_CLIENT_ID, SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS, SMTP_FROM
from database import get_db
from models import User, PasswordResetToken
from schemas import (
    UserRegister,
    UserLogin,
    UserResponse,
    TokenResponse,
    GoogleAuthRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
)
from auth import hash_password, verify_password, create_access_token, decode_access_token
from services.ratelimit import limiter

router = APIRouter(prefix="/api/auth", tags=["auth"])
security = HTTPBearer(auto_error=False)


def get_token(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> str:
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token tidak ditemukan. Silakan login terlebih dahulu.",
        )
    return credentials.credentials


def require_auth(
    token: str = Depends(get_token),
    db: Session = Depends(get_db),
) -> User:
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token tidak valid atau sudah kadaluarsa.",
        )
    user_id = payload.get("sub")
    try:
        uid = int(user_id)
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token tidak valid.",
        )
    user = db.query(User).filter(User.id == uid).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User tidak ditemukan.",
        )
    user.last_active_at = datetime.now(timezone.utc)
    db.commit()
    return user


@router.post("/register", response_model=TokenResponse)
@limiter.limit("5/10minutes")
def register(request: Request, data: UserRegister, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email sudah terdaftar",
        )

    user = User(
        email=data.email,
        name=data.name,
        hashed_password=hash_password(data.password),
        role="user",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": str(user.id), "role": user.role})
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserResponse.model_validate(user),
    )


@router.post("/login", response_model=TokenResponse)
@limiter.limit("10/minute")
def login(request: Request, data: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email atau kata sandi salah",
        )

    token = create_access_token({"sub": str(user.id), "role": user.role})
    user.last_active_at = datetime.now(timezone.utc)
    db.commit()
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserResponse.model_validate(user),
    )


@router.get("/config")
def auth_config():
    """Konfigurasi auth publik untuk frontend (apakah Google Login & Reset Email aktif)."""
    return {
        "google_enabled": bool(GOOGLE_CLIENT_ID),
        "google_client_id": GOOGLE_CLIENT_ID if GOOGLE_CLIENT_ID else "",
        "password_reset_enabled": bool(SMTP_HOST and SMTP_USER and SMTP_PASS),
    }


@router.post("/google", response_model=TokenResponse)
@limiter.limit("10/minute")
def google_login(request: Request, data: GoogleAuthRequest, db: Session = Depends(get_db)):
    """Verifikasi Google ID Token lalu login atau daftarkan akun secara otomatis."""
    if not GOOGLE_CLIENT_ID:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Login Google belum dikonfigurasi oleh admin (GOOGLE_CLIENT_ID kosong).",
        )

    try:
        resp = httpx.get(
            "https://oauth2.googleapis.com/tokeninfo",
            params={"id_token": data.credential},
            timeout=10.0,
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gagal menghubungi server Google untuk verifikasi akun.",
        )

    if resp.status_code != 200:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token Google tidak valid atau sudah kadaluarsa.",
        )

    info = resp.json()
    if info.get("aud") != GOOGLE_CLIENT_ID:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token Google tidak sesuai dengan aplikasi ini.",
        )
    if str(info.get("email_verified", "")).lower() != "true":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email Google Anda belum terverifikasi.",
        )

    email = (info.get("email") or "").strip().lower()
    name = (info.get("name") or email.split("@")[0] or "Pengguna Google").strip()[:100]
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email tidak ditemukan pada akun Google.",
        )

    user = db.query(User).filter(User.email == email).first()
    if not user:
        user = User(
            email=email,
            name=name,
            hashed_password=hash_password(secrets.token_urlsafe(32)),
            role="user",
            last_active_at=datetime.now(timezone.utc),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    else:
        user.last_active_at = datetime.now(timezone.utc)
        db.commit()

    token = create_access_token({"sub": str(user.id), "role": user.role})
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserResponse.model_validate(user),
    )


def _send_reset_email(to_email: str, code: str) -> None:
    msg = EmailMessage()
    msg["Subject"] = "Kode Reset Kata Sandi - MarketRadar"
    msg["From"] = SMTP_FROM or SMTP_USER
    msg["To"] = to_email
    msg.set_content(
        f"Halo,\n\n"
        f"Anda meminta reset kata sandi untuk akun MarketRadar Anda.\n"
        f"Kode verifikasi Anda adalah: {code}\n\n"
        f"Kode ini berlaku selama 15 menit dan hanya dapat digunakan satu kali.\n"
        f"Jika Anda tidak merasa meminta reset kata sandi, abaikan email ini.\n"
    )

    if SMTP_PORT == 465:
        with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=15) as server:
            server.login(SMTP_USER, SMTP_PASS)
            server.send_message(msg)
    else:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.send_message(msg)


@router.post("/forgot-password")
@limiter.limit("5/15minutes")
def forgot_password(request: Request, data: ForgotPasswordRequest, db: Session = Depends(get_db)):
    """Kirim kode OTP 6 digit ke email untuk reset kata sandi."""
    if not (SMTP_HOST and SMTP_USER and SMTP_PASS):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Layanan email reset kata sandi belum dikonfigurasi. Hubungi admin untuk reset manual.",
        )

    user = db.query(User).filter(User.email == data.email).first()
    if user:
        db.query(PasswordResetToken).filter(
            PasswordResetToken.user_id == user.id,
            PasswordResetToken.used == False,
        ).update({"used": True})

        code = f"{secrets.randbelow(900000) + 100000}"
        token_hash = hashlib.sha256(code.encode("utf-8")).hexdigest()
        reset_row = PasswordResetToken(
            user_id=user.id,
            token_hash=token_hash,
            used=False,
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=15),
        )
        db.add(reset_row)
        db.commit()

        try:
            _send_reset_email(user.email, code)
        except Exception as e:
            print(f"[Auth] Gagal kirim email reset ke {user.email}: {e}")
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Gagal mengirim email verifikasi. Periksa konfigurasi SMTP atau coba lagi nanti.",
            )

    return {
        "message": "Jika email terdaftar, kode verifikasi 6 digit telah dikirim ke email Anda (berlaku 15 menit)."
    }


_otp_failures: dict[int, int] = {}
MAX_OTP_ATTEMPTS = 5


@router.post("/reset-password")
@limiter.limit("10/15minutes")
def reset_password(request: Request, data: ResetPasswordRequest, db: Session = Depends(get_db)):
    """Verifikasi kode OTP dan perbarui kata sandi pengguna."""
    user = db.query(User).filter(User.email == data.email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Kode verifikasi tidak valid atau sudah kadaluarsa.",
        )

    token_hash = hashlib.sha256(data.code.encode("utf-8")).hexdigest()
    reset_row = (
        db.query(PasswordResetToken)
        .filter(
            PasswordResetToken.user_id == user.id,
            PasswordResetToken.token_hash == token_hash,
            PasswordResetToken.used == False,
        )
        .order_by(PasswordResetToken.created_at.desc())
        .first()
    )

    if not reset_row:
        fails = _otp_failures.get(user.id, 0) + 1
        _otp_failures[user.id] = fails
        if fails >= MAX_OTP_ATTEMPTS:
            db.query(PasswordResetToken).filter(
                PasswordResetToken.user_id == user.id,
                PasswordResetToken.used == False,
            ).update({"used": True})
            db.commit()
            _otp_failures.pop(user.id, None)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Terlalu banyak percobaan salah. Silakan minta kode verifikasi baru.",
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Kode verifikasi tidak valid atau sudah kadaluarsa.",
        )

    exp = reset_row.expires_at
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if datetime.now(timezone.utc) > exp:
        reset_row.used = True
        db.commit()
        _otp_failures.pop(user.id, None)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Kode verifikasi sudah kadaluarsa. Silakan minta kode baru.",
        )

    user.hashed_password = hash_password(data.new_password)
    reset_row.used = True
    _otp_failures.pop(user.id, None)
    db.commit()

    return {"message": "Kata sandi berhasil diperbarui. Silakan masuk dengan kata sandi baru Anda."}

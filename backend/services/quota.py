"""
Kuota harian riset keyword baru + Shared Daily Cache lintas user.
- Jika keyword + marketplace sudah ada di DB hari ini (>= 00:00 WIB) dengan jumlah produk memadai,
  hasil langsung disalin ke riwayat user TANPA scrape ulang dan TANPA memotong kuota 3x/hari.
- Jika belum ada (butuh live scrape baru), user biasa dibatasi DAILY_SEARCH_LIMIT (3x/hari).
- Dihitung di tabel DailyQuotaUsage sehingga menghapus riwayat tidak mereset kuota.
- Admin (role == "admin") bebas batas (unlimited).
"""
import os
from datetime import datetime, timedelta, timezone
from sqlalchemy import func
from sqlalchemy.orm import Session
from models import DailyQuotaUsage, Product, SearchHistory, User

WIB = timezone(timedelta(hours=7))
DAILY_SEARCH_LIMIT = int(os.getenv("DAILY_SEARCH_LIMIT", "3"))
SYNC_COOLDOWN_MINUTES = int(os.getenv("SYNC_COOLDOWN_MINUTES", "30"))
MAX_USER_AUTOCRAWL = int(os.getenv("MAX_USER_AUTOCRAWL", "2"))


def today_wib_str() -> str:
    return datetime.now(WIB).strftime("%Y-%m-%d")


def today_wib_start_utc() -> datetime:
    now_wib = datetime.now(WIB)
    start_wib = now_wib.replace(hour=0, minute=0, second=0, microsecond=0)
    return start_wib.astimezone(timezone.utc).replace(tzinfo=None)


def is_admin_user(user: User) -> bool:
    return (user.role or "user") == "admin"


def get_quota_status(db: Session, user: User) -> dict:
    if is_admin_user(user):
        return {
            "limit": DAILY_SEARCH_LIMIT,
            "used": 0,
            "remaining": 999999,
            "unlimited": True,
            "date_wib": today_wib_str(),
        }

    today = today_wib_str()
    row = (
        db.query(DailyQuotaUsage)
        .filter(DailyQuotaUsage.user_id == user.id, DailyQuotaUsage.date_wib == today)
        .first()
    )
    used = int(row.used_count or 0) if row else 0
    remaining = max(0, DAILY_SEARCH_LIMIT - used)
    return {
        "limit": DAILY_SEARCH_LIMIT,
        "used": used,
        "remaining": remaining,
        "unlimited": False,
        "date_wib": today,
    }


def consume_quota_if_needed(db: Session, user: User) -> None:
    if is_admin_user(user):
        return
    today = today_wib_str()
    row = (
        db.query(DailyQuotaUsage)
        .filter(DailyQuotaUsage.user_id == user.id, DailyQuotaUsage.date_wib == today)
        .first()
    )
    if not row:
        row = DailyQuotaUsage(
            user_id=user.id,
            date_wib=today,
            used_count=1,
            updated_at=datetime.now(timezone.utc),
        )
        db.add(row)
    else:
        row.used_count = int(row.used_count or 0) + 1
        row.updated_at = datetime.now(timezone.utc)
    db.commit()


def _normalize_dt(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    if dt.tzinfo is not None:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


def find_shared_daily_search(
    db: Session,
    keyword: str,
    marketplace: str,
    sort_by: str,
    min_products: int,
) -> tuple[SearchHistory, list[Product]] | tuple[None, list]:
    """
    Cari hasil pencarian hari ini di DB (lintas user) yang cocok dengan keyword & marketplace,
    memiliki produk > 0, dan jumlah produk >= min_products.
    """
    if marketplace == "shopee":
        return None, []

    kw_lower = (keyword or "").strip().lower()
    if not kw_lower:
        return None, []

    start_utc = today_wib_start_utc()
    candidates = (
        db.query(SearchHistory)
        .filter(
            func.lower(SearchHistory.keyword) == kw_lower,
            SearchHistory.marketplace == marketplace,
            SearchHistory.created_at >= start_utc,
            SearchHistory.product_count >= min_products,
        )
        .order_by(SearchHistory.created_at.desc())
        .limit(5)
        .all()
    )

    for cand in candidates:
        # Jika user meminta 'best'/'8' (terlaris), jangan pakai cache 'default' yg belum disortir terlaris
        if sort_by in ("8", "best") and (cand.sort_by or "default") not in ("8", "best"):
            continue
        prods = db.query(Product).filter(Product.search_id == cand.id).all()
        if len(prods) >= min_products and len(prods) > 0:
            return cand, prods

    return None, []


def clone_products_to_search(
    db: Session,
    source_products: list[Product],
    target_search: SearchHistory,
    limit: int,
) -> list[Product]:
    """Salin produk dari shared daily search ke riwayat user tujuan (hapus produk lama target jika ada)."""
    old_prods = db.query(Product).filter(Product.search_id == target_search.id).all()
    if old_prods:
        old_ids = [p.id for p in old_prods]
        db.query(Product).filter(Product.id.in_(old_ids)).delete(synchronize_session=False)

    new_rows = []
    for src in source_products[:limit]:
        p = Product(
            search_id=target_search.id,
            name=src.name,
            price=src.price,
            sold_count=src.sold_count,
            rating=src.rating,
            review_count=src.review_count,
            shop_name=src.shop_name,
            image_url=src.image_url,
            shopee_url=src.shopee_url,
            velocity=src.velocity,
            description=src.description,
            marketplace=src.marketplace,
        )
        db.add(p)
        new_rows.append(p)

    db.commit()
    for p in new_rows:
        db.refresh(p)
    return new_rows


def get_public_today_keywords(db: Session, limit: int = 6) -> list[dict]:
    """
    Ambil daftar keyword yang sudah dicari hari ini oleh >= 2 user berbeda (menjaga privasi riset 1 user).
    """
    start_utc = today_wib_start_utc()
    rows = (
        db.query(
            func.min(SearchHistory.keyword).label("keyword"),
            SearchHistory.marketplace.label("marketplace"),
            func.count(func.distinct(SearchHistory.user_id)).label("user_cnt"),
            func.max(SearchHistory.created_at).label("latest_at"),
        )
        .filter(
            SearchHistory.created_at >= start_utc,
            SearchHistory.product_count > 0,
            SearchHistory.marketplace != "shopee",
        )
        .group_by(func.lower(SearchHistory.keyword), SearchHistory.marketplace)
        .having(func.count(func.distinct(SearchHistory.user_id)) >= 2)
        .order_by(func.max(SearchHistory.created_at).desc())
        .limit(limit)
        .all()
    )

    return [
        {"keyword": r.keyword, "marketplace": r.marketplace or "tokopedia"}
        for r in rows
        if r.keyword
    ]

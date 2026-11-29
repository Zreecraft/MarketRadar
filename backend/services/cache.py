"""
Scrape Cache - hemat kuota Apify dengan menyimpan hasil scrape sementara.

Cara pakai:
    from services.cache import make_cache_key, get_cached, set_cached

    key = make_cache_key(keyword, sort_by, marketplace, limit)
    cached = get_cached(key)     # dict hasil, atau None bila miss/kedaluwarsa
    ...
    set_cached(key, result, marketplace)

Cache disimpan di tabel scrape_cache (auto dibuat via Base.metadata.create_all).
"""
import hashlib
import json
import os
from datetime import datetime, timezone, timedelta
from typing import Optional

# TTL default 6 jam. Bisa diubah via env SCRAPE_CACHE_TTL_HOURS.
CACHE_TTL_HOURS = float(os.getenv("SCRAPE_CACHE_TTL_HOURS", "6"))


def make_cache_key(keyword: str, sort_by: str = "default",
                   marketplace: str = "tokopedia", limit: int = 10) -> str:
    """Bangun key stabil dari parameter search (di-hash sha256)."""
    raw = (
        f"{(keyword or '').strip().lower()}"
        f"|{(sort_by or 'default').strip()}"
        f"|{(marketplace or 'tokopedia').strip()}"
        f"|{int(limit or 10)}"
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _get_session():
    from database import SessionLocal
    return SessionLocal()


def get_cached(cache_key: str, ttl_hours: Optional[float] = None) -> Optional[dict]:
    """Ambil hasil scrape dari cache bila masih valid (belum lewat TTL)."""
    if not cache_key:
        return None
    ttl = CACHE_TTL_HOURS if ttl_hours is None else ttl_hours
    db = _get_session()
    try:
        from models import ScrapeCache
        row = db.query(ScrapeCache).filter(ScrapeCache.cache_key == cache_key).first()
        if not row or not row.result_json:
            return None
        created = row.created_at
        if created is None:
            return None
        if created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)
        if datetime.now(timezone.utc) - created > timedelta(hours=ttl):
            return None
        return json.loads(row.result_json)
    except Exception as e:
        print(f"[Cache] get error: {e}")
        return None
    finally:
        db.close()


def get_cached_stale(cache_key: str) -> tuple:
    """
    Ambil cache TANPA cek TTL (fallback saat scrape gagal/kuota habis).
    Return: (result_dict, age_hours) atau (None, None).
    Sengaja tidak memperpanjang usia cache — hanya membaca.
    """
    if not cache_key:
        return None, None
    db = _get_session()
    try:
        from models import ScrapeCache
        row = db.query(ScrapeCache).filter(ScrapeCache.cache_key == cache_key).first()
        if not row or not row.result_json:
            return None, None
        created = row.created_at
        if created is None:
            return None, None
        if created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)
        age = datetime.now(timezone.utc) - created
        result = json.loads(row.result_json)
        if not isinstance(result, dict) or not result.get("products"):
            return None, None
        return result, age.total_seconds() / 3600.0
    except Exception as e:
        print(f"[Cache] get_stale error: {e}")
        return None, None
    finally:
        db.close()


def set_cached(cache_key: str, result: dict, marketplace: str = "") -> None:
    """Simpan hasil scrape ke cache (upsert by key)."""
    if not cache_key or result is None:
        return
    db = _get_session()
    try:
        from models import ScrapeCache
        payload = json.dumps(result, ensure_ascii=False, default=str)
        row = db.query(ScrapeCache).filter(ScrapeCache.cache_key == cache_key).first()
        if row:
            row.result_json = payload
            row.marketplace = marketplace
            row.created_at = datetime.now(timezone.utc)
        else:
            db.add(ScrapeCache(
                cache_key=cache_key,
                marketplace=marketplace,
                result_json=payload,
            ))
        db.commit()
    except Exception as e:
        print(f"[Cache] set error: {e}")
        try:
            db.rollback()
        except Exception:
            pass
    finally:
        db.close()


def clear_cache() -> int:
    """Bersihkan SELURUH cache scrape. Return jumlah baris terhapus."""
    db = _get_session()
    try:
        from models import ScrapeCache
        deleted = db.query(ScrapeCache).delete(synchronize_session=False)
        db.commit()
        return deleted
    except Exception as e:
        print(f"[Cache] clear error: {e}")
        try:
            db.rollback()
        except Exception:
            pass
        return 0
    finally:
        db.close()

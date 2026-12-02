"""
Scrape Manager - SATU gerbang untuk semua scrape
(search, sync, auto-crawl, detail on-demand).

Urutan di get_scrape():
  1. (opsional) cek cache keyword   -> HIT? balik tanpa scrape
  2. single-flight (dedupe)          -> key sama sedang dikerjakan? tunggu hasilnya
  3. limiter per sumber              -> Tokopedia & Shopee punya kuota sendiri
  4. jalankan scrape asli
  5. simpan cache + bersihkan registry

Karena SEMUA jalur lewat gerbang ini, limit & dedupe berlaku GLOBAL lintas user:
- 10 user keyword sama  -> 1 scrape, sisanya menumpang hasil.
- 10 user keyword beda   -> dibatasi max (Toko=2 / Shopee=3) yang berjalan serentak.
"""
import threading
from concurrent.futures import Future
from contextlib import contextmanager

from config import (
    MAX_TOKO_CONCURRENCY,
    MAX_SHOPEE_CONCURRENCY,
    SCRAPE_QUEUE_TIMEOUT,
)

_tokopedia_sem = threading.BoundedSemaphore(MAX_TOKO_CONCURRENCY)
_shopee_sem = threading.BoundedSemaphore(MAX_SHOPEE_CONCURRENCY)
_tiktok_sem = threading.BoundedSemaphore(MAX_SHOPEE_CONCURRENCY)

_lock = threading.Lock()
_inflight = {}  # dedupe_key -> Future


@contextmanager
def marketplace_limiter(marketplace):
    """
    Batasi concurrent scrape per sumber.
    Urutan akuisisi SELALU tokopedia -> tiktok -> shopee untuk menghindari deadlock.
    """
    order = []
    if marketplace in ("tokopedia", "all"):
        order.append(_tokopedia_sem)
    if marketplace in ("tiktok", "all"):
        order.append(_tiktok_sem)
    if marketplace == "shopee":
        order.append(_shopee_sem)

    acquired = []
    try:
        for sem in order:
            if not sem.acquire(timeout=SCRAPE_QUEUE_TIMEOUT):
                raise RuntimeError(
                    "Server sedang ramai, tunggu sebentar lalu coba lagi"
                )
            acquired.append(sem)
        yield
    finally:
        for sem in reversed(acquired):
            sem.release()


def get_scrape(dedupe_key, marketplace, produce_fn, cache_key=None, read_cache=True):
    """
    Jalankan scrape lewat gerbang terpadu.

    dedupe_key  : kunci single-flight (keyword search/sync, atau URL produk)
    marketplace : 'tokopedia' | 'shopee' | 'all' -> menentukan limiter
    produce_fn  : callable() yang benar-benar men-scrape
    cache_key   : kunci cache keyword (None = tanpa cache keyword)
    read_cache  : False untuk jalur refresh (sync/auto-crawl) yang ingin data segar
                  (tetap MENULIS cache bila hasilnya valid)

    Return: (result, source) dengan source di 'cache' | 'shared' | 'scraped' | 'stale'
    'stale' = hasil cache kedaluwarsa dipakai karena scrape gagal (kuota/error) —
              data tetap tampil, tapi wajib diberi label jujur di frontend.
    """
    # 1) CACHE keyword
    if cache_key and read_cache:
        from services.cache import get_cached
        hit = get_cached(cache_key)
        if hit is not None:
            return hit, "cache"

    # 2) SINGLE-FLIGHT (dedupe)
    leader = False
    with _lock:
        fut = _inflight.get(dedupe_key)
        if fut is None:
            fut = Future()
            _inflight[dedupe_key] = fut
            leader = True

    if not leader:
        # Tunggu hasil dari yang sedang mengerjakan (tanpa menambah scrape)
        return fut.result(timeout=SCRAPE_QUEUE_TIMEOUT + 180), "shared"

    def _stale_fallback(err_msg: str):
        """Scrape gagal -> pakai cache basi bila ada. Return (result, 'stale') atau None."""
        if not cache_key:
            return None
        from services.cache import get_cached_stale
        stale, age_hours = get_cached_stale(cache_key)
        if stale is None:
            return None
        stale = dict(stale)
        stale.setdefault("metrics", {"total_products": 0, "avg_price": 0, "market_volume": "0", "top_velocity": "+0%"})
        stale["error"] = (
            f"Data dari {age_hours:.0f} jam lalu (scrape segar gagal: {err_msg}). "
            "Kuota mungkin sedang habis — coba lagi nanti."
        )
        stale["stale_age_hours"] = round(age_hours, 1)
        return stale, "stale"

    try:
        # 3) LIMITER per sumber + 4) SCRAPE
        with marketplace_limiter(marketplace):
            result = produce_fn()

        # 4b) Hasil TAPI error (mis. semua token kuota habis -> 0 produk)
        if (
            isinstance(result, dict)
            and not result.get("products")
            and result.get("error")
        ):
            stale_res = _stale_fallback(str(result["error"]))
            if stale_res:
                fut.set_result(stale_res[0])
                return stale_res

        # 5) SIMPAN cache (hanya hasil valid yang memuat produk)
        if cache_key and isinstance(result, dict) and result.get("products"):
            from services.cache import set_cached
            set_cached(cache_key, result, marketplace)
        fut.set_result(result)
        return result, "scraped"
    except Exception as e:
        # Scrape meledak (kuota/timeout/dst) -> coba cache basi dulu sebelum menyerah
        stale_res = _stale_fallback(str(e))
        if stale_res:
            fut.set_result(stale_res[0])
            return stale_res
        fut.set_exception(e)
        raise
    finally:
        with _lock:
            _inflight.pop(dedupe_key, None)


def inflight_count() -> int:
    """Jumlah scrape yang sedang berjalan (untuk observability/testing)."""
    with _lock:
        return len(_inflight)

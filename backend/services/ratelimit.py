"""
Rate limit per user (in-memory sliding window).
Cukup untuk 1 proses (skala puluhan-ratusan user) tanpa Redis.
"""
import time
import threading
from collections import defaultdict, deque
from slowapi import Limiter
from slowapi.util import get_remote_address

from config import USER_RATE_LIMIT_PER_MIN


def _client_ip(request) -> str:
    """Ambil IP klien (mendukung X-Forwarded-For di belakang Nginx)."""
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return get_remote_address(request)


limiter = Limiter(key_func=_client_ip)

_windows = defaultdict(deque)
_lock = threading.Lock()


def allow_search(user_id, limit=None, window_seconds=60) -> bool:
    """
    True bila user masih boleh melakukan pencarian.
    Satu permintaan dicatat hanya bila diizinkan (sliding window per detik monotonic).
    """
    limit = USER_RATE_LIMIT_PER_MIN if limit is None else limit
    now = time.monotonic()
    with _lock:
        dq = _windows[int(user_id)]
        while dq and now - dq[0] > window_seconds:
            dq.popleft()
        if len(dq) >= limit:
            return False
        dq.append(now)
        return True


def remaining(user_id, limit=None, window_seconds=60) -> int:
    """Sisa kuota pencarian user pada window berjalan (untuk pesan error)."""
    limit = USER_RATE_LIMIT_PER_MIN if limit is None else limit
    now = time.monotonic()
    with _lock:
        dq = _windows[int(user_id)]
        while dq and now - dq[0] > window_seconds:
            dq.popleft()
        return max(0, limit - len(dq))


def reset() -> None:
    """Bersihkan semua window (untuk testing)."""
    with _lock:
        _windows.clear()

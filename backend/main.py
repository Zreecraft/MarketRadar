from contextlib import asynccontextmanager
from collections import OrderedDict
import hashlib
import ipaddress
import os
import socket
from urllib.parse import urlsplit
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
import httpx
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from database import engine, Base
from models import User, SearchHistory, Product, Review, ProductSnapshot, PasswordResetToken
from routers import auth, search, history, products, reports, export, admin, merge
from services.ratelimit import limiter
from services.scheduler import init_scheduler, shutdown_scheduler
from services.telegram_bot import start_telegram_bot, stop_telegram_bot

_image_cache: OrderedDict[str, dict] = OrderedDict()
MAX_IMAGE_CACHE = 200
MAX_IMAGE_BYTES = 5 * 1024 * 1024
ALLOWED_IMAGE_HOSTS = (
    "tokopedia.net",
    "tokopedia-static.net",
    "tokopedia.com",
    "susercontent.com",
    "shopee.co.id",
    "images.unsplash.com",
    "hdnet.workers.dev",
    "ibyteimg.com",
    "tiktokcdn.com",
)

Base.metadata.create_all(bind=engine)


@asynccontextmanager
async def lifespan(app):
    init_scheduler()
    start_telegram_bot()
    yield
    await stop_telegram_bot()
    shutdown_scheduler()


_enable_docs = os.getenv("ENABLE_DOCS", "true").lower() == "true"

app = FastAPI(
    title="MarketRadar API",
    description="Backend API untuk MarketRadar - Platform Intelijen Pasar",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs" if _enable_docs else None,
    redoc_url="/redoc" if _enable_docs else None,
    openapi_url="/openapi.json" if _enable_docs else None,
)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

_default_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
_env_origins = os.getenv("CORS_ORIGINS", "").strip()
_allow_origins = (
    [o.strip() for o in _env_origins.split(",") if o.strip()]
    if _env_origins
    else _default_origins
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allow_origins,
    allow_credentials="*" not in _allow_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return response

app.include_router(auth.router)
app.include_router(search.router)
app.include_router(history.router)
app.include_router(products.router)
app.include_router(reports.router)
app.include_router(export.router)
app.include_router(admin.router)
app.include_router(merge.router)

static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")

_dist_dir = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dist"))
_dist_assets = os.path.join(_dist_dir, "assets")
if os.path.isdir(_dist_assets):
    app.mount("/assets", StaticFiles(directory=_dist_assets), name="assets")


@app.get("/")
def root():
    index_html = os.path.join(_dist_dir, "index.html")
    if os.path.isfile(index_html):
        return FileResponse(index_html)
    info = {
        "name": "MarketRadar API",
        "version": "1.0.0",
        "status": "running",
    }
    if _enable_docs:
        info["docs"] = "/docs"
    return info


@app.get("/health")
@app.get("/api/health")
def health():
    return {"status": "ok"}


def _is_safe_image_url(raw_url: str) -> bool:
    """Validasi URL gambar terhadap allowlist host marketplace + cegah SSRF ke IP privat."""
    try:
        parsed = urlsplit(raw_url.strip())
    except Exception:
        return False
    if parsed.scheme not in ("http", "https"):
        return False
    if parsed.port not in (None, 80, 443):
        return False
    host = (parsed.hostname or "").lower().rstrip(".")
    if not host:
        return False
    if not any(host == d or host.endswith("." + d) for d in ALLOWED_IMAGE_HOSTS):
        return False
    try:
        infos = socket.getaddrinfo(host, parsed.port or (443 if parsed.scheme == "https" else 80))
        for info in infos:
            ip = ipaddress.ip_address(info[4][0])
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved or ip.is_unspecified:
                return False
    except Exception:
        return False
    return True


def _cache_image(url: str, data: bytes, content_type: str):
    _image_cache[url] = {"data": data, "type": content_type}
    _image_cache.move_to_end(url)
    while len(_image_cache) > MAX_IMAGE_CACHE:
        _image_cache.popitem(last=False)


_FALLBACK_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="150" height="150" viewBox="0 0 150 150">'
    '<rect fill="#f1f5f9" width="150" height="150" rx="8"/>'
    '<text x="75" y="80" font-family="sans-serif" font-size="14" fill="#94a3b8" text-anchor="middle">No Image</text></svg>'
)


def _detect_image_mime(data: bytes) -> str | None:
    """Deteksi tipe MIME gambar asli dari magic bytes (berguna untuk CDN yang kirim octet-stream)."""
    if len(data) < 12:
        return None
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith((b"GIF87a", b"GIF89a")):
        return "image/gif"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


_EXT_BY_MIME = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}
_MIME_BY_EXT = {v: k for k, v in _EXT_BY_MIME.items()}
_DISK_CACHE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "image_cache")


def _disk_cache_key(url: str) -> str:
    return hashlib.sha256(url.encode("utf-8")).hexdigest()


def _load_disk_image(url: str) -> tuple[bytes, str] | None:
    if not os.path.isdir(_DISK_CACHE_DIR):
        return None
    key = _disk_cache_key(url)
    for ext, mime in _MIME_BY_EXT.items():
        path = os.path.join(_DISK_CACHE_DIR, f"{key}{ext}")
        if os.path.isfile(path):
            try:
                with open(path, "rb") as f:
                    return f.read(), mime
            except Exception:
                return None
    return None


def _save_disk_image(url: str, data: bytes, mime: str) -> None:
    ext = _EXT_BY_MIME.get(mime)
    if not ext:
        return
    try:
        os.makedirs(_DISK_CACHE_DIR, exist_ok=True)
        path = os.path.join(_DISK_CACHE_DIR, f"{_disk_cache_key(url)}{ext}")
        with open(path, "wb") as f:
            f.write(data)
    except Exception:
        pass


@app.get("/api/proxy-image")
async def proxy_image(url: str = Query(..., max_length=1500)):
    if not _is_safe_image_url(url):
        return Response(content=_FALLBACK_SVG.encode(), media_type="image/svg+xml", status_code=400)

    if url in _image_cache:
        _image_cache.move_to_end(url)
        cached = _image_cache[url]
        return Response(content=cached["data"], media_type=cached["type"], headers={"Cache-Control": "public, max-age=604800"})

    disk_hit = _load_disk_image(url)
    if disk_hit:
        data_bytes, mime = disk_hit
        _cache_image(url, data_bytes, mime)
        return Response(content=data_bytes, media_type=mime, headers={"Cache-Control": "public, max-age=604800"})

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept": "image/webp,image/apng,image/*,*/*;q=0.8",
    }
    if "susercontent.com" in url:
        headers["Referer"] = "https://shopee.co.id/"

    try:
        current_url = url
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=False) as client:
            for _ in range(3):
                resp = await client.get(current_url, headers=headers)
                if resp.status_code in (301, 302, 303, 307, 308):
                    loc = resp.headers.get("location", "")
                    if not loc or not _is_safe_image_url(loc):
                        break
                    current_url = loc
                    continue
                if resp.status_code == 200 and len(resp.content) <= MAX_IMAGE_BYTES:
                    content_type = resp.headers.get("content-type", "").split(";")[0].strip().lower()
                    mime = None
                    if content_type.startswith("image/") and "svg" not in content_type:
                        mime = content_type
                    elif content_type in ("", "binary/octet-stream", "application/octet-stream"):
                        mime = _detect_image_mime(resp.content)
                    if mime:
                        _cache_image(url, resp.content, mime)
                        _save_disk_image(url, resp.content, mime)
                        return Response(content=resp.content, media_type=mime, headers={"Cache-Control": "public, max-age=604800"})
                break
    except Exception:
        pass

    return Response(content=_FALLBACK_SVG.encode(), media_type="image/svg+xml")


@app.get("/favicon.svg", include_in_schema=False)
def favicon():
    fav = os.path.join(_dist_dir, "favicon.svg")
    if os.path.isfile(fav):
        return FileResponse(fav, media_type="image/svg+xml")
    raise HTTPException(status_code=404, detail="Not found")


@app.get("/{full_path:path}", include_in_schema=False)
def serve_spa(full_path: str):
    if full_path.startswith(("api/", "static/", "assets/")):
        raise HTTPException(status_code=404, detail="Not found")
    index_html = os.path.join(_dist_dir, "index.html")
    if os.path.isfile(index_html):
        return FileResponse(index_html)
    raise HTTPException(status_code=404, detail="Not found")

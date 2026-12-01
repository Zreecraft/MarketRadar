from contextlib import asynccontextmanager
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
import os
import httpx
from database import engine, Base
from models import User, SearchHistory, Product, Review, ProductSnapshot
from routers import auth, search, history, products, reports, export, admin, merge
from services.scheduler import init_scheduler, shutdown_scheduler

_image_cache = {}

Base.metadata.create_all(bind=engine)


@asynccontextmanager
async def lifespan(app):
    init_scheduler()
    yield
    shutdown_scheduler()


app = FastAPI(
    title="MarketRadar API",
    description="Backend API untuk MarketRadar - Platform Intelijen Pasar",
    version="1.0.0",
    lifespan=lifespan,
)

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


@app.get("/")
def root():
    return {
        "name": "MarketRadar API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health")
@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/proxy-image")
async def proxy_image(url: str = Query(...)):
    if url in _image_cache:
        cached = _image_cache[url]
        return Response(content=cached["data"], media_type=cached["type"], headers={"Cache-Control": "public, max-age=86400"})

    if "susercontent.com" in url:
        referer = "https://shopee.co.id/"
    elif "tokopedia" in url:
        referer = ""
    else:
        referer = ""

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept": "image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
    }
    if referer:
        headers["Referer"] = referer

    try:
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
            resp = await client.get(url, headers=headers)
            if resp.status_code == 200:
                content_type = resp.headers.get("content-type", "image/jpeg")
                if "svg" not in content_type:
                    _image_cache[url] = {"data": resp.content, "type": content_type}
                    return Response(content=resp.content, media_type=content_type, headers={"Cache-Control": "public, max-age=86400"})
    except Exception:
        pass

    fallback_svg = '<svg xmlns="http://www.w3.org/2000/svg" width="150" height="150" viewBox="0 0 150 150"><rect fill="#f1f5f9" width="150" height="150" rx="8"/><text x="75" y="80" font-family="sans-serif" font-size="14" fill="#94a3b8" text-anchor="middle">No Image</text></svg>'
    return Response(content=fallback_svg.encode(), media_type="image/svg+xml")

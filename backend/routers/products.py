from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from datetime import datetime, timezone, timedelta
import asyncio
import json
from database import get_db
from models import Product, Review, SearchHistory, User, ProductSnapshot, ProductCache
from schemas import ProductResponse, ProductDetailResponse, ReviewResponse, ChartDataPoint, ReviewSummaryResponse, SearchRequest, SearchApiResponse, MetricsResponse
from routers.auth import require_auth
from services.mock_scraper import generate_product_chart_data, generate_chart_data_from_snapshots, generate_chart_data_from_reviews, combine_chart_data
from scraper.adapter import scrape_search, scrape_product_reviews, parse_review_summary
from scraper.shopee_scraper import fetch_shopee_detail_reviews
from services.scrape_manager import get_scrape
from config import SHOPEE_DETAIL_TTL_HOURS

router = APIRouter(prefix="/api/products", tags=["products"])


# ============================================================
# ON-DEMAND DETAIL (Shopee) - diambil saat user BUKA produk,
# BUKAN saat search. Dedupe via product_cache -> hemat Apify.
# ============================================================
def _extract_item_id(url: str) -> str:
    """Ambil kunci stabil produk Shopee dari URL ('shopid_itemid')."""
    if not url:
        return ""
    u = str(url).split("?")[0]
    if "-i." in u:
        tail = u.split("-i.")[1]
        parts = [p for p in tail.split(".") if p]
        if len(parts) >= 2:
            return f"{parts[0]}_{parts[1]}"
    if "/product/" in u:
        tail = u.split("/product/")[1]
        parts = [p for p in tail.split("/") if p]
        if len(parts) >= 2:
            return f"{parts[0]}_{parts[1]}"
    return u


def _pc_load(db, item_id: str):
    """Ambil detail+review dari product_cache bila belum basi. Return (detail, reviews)."""
    row = db.query(ProductCache).filter(
        ProductCache.marketplace == "shopee",
        ProductCache.item_id == item_id,
    ).first()
    if not row:
        return None, []
    lf = row.last_fetch
    if lf:
        if lf.tzinfo is None:
            lf = lf.replace(tzinfo=timezone.utc)
        if datetime.now(timezone.utc) - lf > timedelta(hours=SHOPEE_DETAIL_TTL_HOURS):
            return None, []  # basi
    try:
        detail = json.loads(row.detail_json) if row.detail_json else {}
    except Exception:
        detail = {}
    try:
        reviews = json.loads(row.reviews_json) if row.reviews_json else []
    except Exception:
        reviews = []
    return detail or {}, reviews


def _pc_save(db, item_id: str, detail: dict, reviews: list):
    try:
        row = db.query(ProductCache).filter(
            ProductCache.marketplace == "shopee",
            ProductCache.item_id == item_id,
        ).first()
        payload_d = json.dumps(detail or {}, ensure_ascii=False, default=str)
        payload_r = json.dumps(reviews or [], ensure_ascii=False, default=str)
        now = datetime.now(timezone.utc)
        if row:
            row.detail_json = payload_d
            row.reviews_json = payload_r
            row.last_fetch = now
        else:
            db.add(ProductCache(
                marketplace="shopee", item_id=item_id,
                detail_json=payload_d, reviews_json=payload_r, last_fetch=now,
            ))
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"[ProductCache] save gagal: {e}")


def _enrich_shopee_detail(db, product):
    """
    Isi deskripsi + review produk Shopee saat user membuka halaman detail.
    Lewat gerbang (single-flight + limiter) + product_cache (dedupe lintas user/keyword).
    Gagal -> diam (halaman tetap tampil tanpa deskripsi), TIDAK pernah data palsu.
    """
    if (product.marketplace or "") != "shopee":
        return
    url = product.shopee_url or ""
    if "shopee" not in url:
        return
    item_id = _extract_item_id(url)
    if not item_id:
        return

    has_desc = bool(product.description)
    has_reviews = db.query(Review).filter(Review.product_id == product.id).count() > 0
    if has_desc and has_reviews:
        return  # sudah lengkap

    # 1) cek product_cache dulu (0 Apify bila masih segar)
    detail, reviews = _pc_load(db, item_id)

    # 2) cache miss -> lewat gerbang (dedupe URL + limiter Shopee)
    if not detail and not reviews:
        try:
            result, _src = get_scrape(
                dedupe_key=url,
                marketplace="shopee",
                produce_fn=lambda: fetch_shopee_detail_reviews(url, max_reviews=10),
            )
            detail, reviews = result if isinstance(result, tuple) else ({}, [])
            print(f"[ProductDetail] on-demand '{item_id}' source={_src}")
        except Exception as e:
            print(f"[ProductDetail] on-demand gagal: {e}")
            detail, reviews = {}, []
        if detail or reviews:
            _pc_save(db, item_id, detail, reviews)

    # 3) merge ke produk ini + simpan review (murah, tanpa Apify)
    try:
        if detail and not product.description:
            desc = str(detail.get("description") or "").strip()
            if desc:
                product.description = desc[:4000]
        if detail.get("brand") and not product.product_category:
            pass  # brand tidak punya kolom sendiri; dibiarkan
        if reviews and not has_reviews:
            for r in reviews[:10]:
                ctime = r.get("ctime") or r.get("createdAt")
                created = datetime.now(timezone.utc)
                if isinstance(ctime, (int, float)) and ctime > 1000000000:
                    created = datetime.fromtimestamp(ctime, tz=timezone.utc)
                db.add(Review(
                    product_id=product.id,
                    username=str(r.get("author") or r.get("username") or "Anonymous")[:255],
                    rating=float(r.get("ratingStar") or r.get("rating") or 0),
                    comment=str(r.get("comment") or r.get("text") or "")[:2000],
                    created_at=created,
                ))
            db.flush()
            product.review_count = db.query(Review).filter(Review.product_id == product.id).count()
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"[ProductDetail] merge gagal: {e}")


def _get_owned_product(db: Session, product_id: int, user: User) -> Product:
    """Pastikan produk ada dan berasal dari riwayat pencarian milik user ini."""
    product = (
        db.query(Product)
        .join(SearchHistory, Product.search_id == SearchHistory.id)
        .filter(Product.id == product_id, SearchHistory.user_id == user.id)
        .first()
    )
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produk tidak ditemukan",
        )
    return product


@router.get("/{product_id}", response_model=ProductDetailResponse)
def get_product(
    product_id: int,
    review_limit: int = Query(default=30, ge=1, le=40),
    db: Session = Depends(get_db),
    user: User = Depends(require_auth),
):
    product = _get_owned_product(db, product_id, user)

    # ON-DEMAND: isi deskripsi + review Shopee saat user buka produk (bukan saat search)
    _enrich_shopee_detail(db, product)

    snapshots = db.query(ProductSnapshot).filter(
        ProductSnapshot.product_id == product_id
    ).order_by(ProductSnapshot.scraped_at.asc()).all()

    snapshot_data = [
        {
            "product_id": s.product_id,
            "review_count": s.review_count or 0,
            "sold_count": s.sold_count or 0,
            "scraped_at": s.scraped_at.isoformat() if s.scraped_at else "",
        }
        for s in snapshots
    ]
    snapshot_chart = generate_chart_data_from_snapshots(snapshot_data)

    reviews = db.query(Review).filter(Review.product_id == product_id).all()
    review_data = [
        {"created_at": r.created_at.isoformat() if r.created_at else ""}
        for r in reviews
    ]
    review_chart = generate_chart_data_from_reviews(review_data, f"{product.name}-{product.id}")

    if snapshot_chart and len(snapshot_chart) >= 5:
        combined = combine_chart_data(snapshot_chart, review_chart)
        chart_points = [ChartDataPoint(**d) for d in combined]
    else:
        try:
            chart_data_raw = generate_product_chart_data(
                sold_count=product.sold_count or 0,
                keyword=f"{product.name}-{product.id}",
            )
        except Exception:
            chart_data_raw = []

        if not chart_data_raw and (product.sold_count or 0) > 0:
            chart_data_raw = generate_product_chart_data(
                sold_count=product.sold_count,
                keyword=f"{product.name}-{product.id}",
            )

        if not chart_data_raw and (product.review_count or 0) > 0:
            chart_data_raw = generate_product_chart_data(
                sold_count=max(product.review_count, 24),
                keyword=f"{product.name}-{product.id}",
            )

        chart_points = [ChartDataPoint(**d) for d in chart_data_raw]

    competitors = (
        db.query(Product)
        .filter(
            Product.search_id == product.search_id,
            Product.id != product_id,
        )
        .order_by(Product.sold_count.desc())
        .all()
    )

    reviews = (
        db.query(Review)
        .filter(Review.product_id == product_id)
        .order_by(Review.created_at.desc())
        .limit(review_limit)
        .all()
    )

    return ProductDetailResponse(
        product=ProductResponse.from_product(product),
        chart_data=chart_points,
        competitors=[ProductResponse.from_product(c) for c in competitors],
        reviews=[ReviewResponse.model_validate(r) for r in reviews],
    )


@router.get("/{product_id}/competitors", response_model=list[ProductResponse])
def get_competitors(
    product_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_auth),
):
    product = _get_owned_product(db, product_id, user)

    competitors = (
        db.query(Product)
        .filter(
            Product.search_id == product.search_id,
            Product.id != product_id,
        )
        .order_by(Product.sold_count.desc())
        .limit(5)
        .all()
    )

    return [ProductResponse.from_product(c) for c in competitors]


@router.get("/{product_id}/reviews")
async def get_product_reviews(
    product_id: int,
    limit: int = Query(default=10, ge=1, le=40),
    db: Session = Depends(get_db),
    user: User = Depends(require_auth),
):
    product = _get_owned_product(db, product_id, user)

    existing_reviews = db.query(Review).filter(Review.product_id == product_id).count()
    if existing_reviews > 0:
        reviews = (
            db.query(Review)
            .filter(Review.product_id == product_id)
            .order_by(Review.created_at.desc())
            .limit(limit)
            .all()
        )
        raw_reviews = [{"username": r.username, "rating": r.rating, "comment": r.comment} for r in reviews]
        summary = parse_review_summary(raw_reviews)
        return {"reviews": [ReviewResponse.model_validate(r) for r in reviews], "summary": summary, "source": "cache"}

    if not product.shopee_url:
        return {"reviews": [], "summary": parse_review_summary([]), "source": "no_url"}

    if (product.sold_count or 0) == 0 and (product.review_count or 0) == 0:
        return {"reviews": [], "summary": parse_review_summary([]), "source": "no_sales"}

    reviews_data = await asyncio.to_thread(scrape_product_reviews, product.shopee_url, limit)

    if not reviews_data:
        return {"reviews": [], "summary": parse_review_summary([]), "source": "none"}

    saved_reviews = []
    for r in reviews_data:
        try:
            created = datetime.fromisoformat(r["created_at"]) if r.get("created_at") else datetime.now(timezone.utc)
        except Exception:
            created = datetime.now(timezone.utc)
        review = Review(
            product_id=product_id,
            username=r["username"],
            rating=r["rating"],
            comment=r["comment"],
            created_at=created,
        )
        db.add(review)
        saved_reviews.append(review)

    db.commit()

    total_reviews = db.query(Review).filter(Review.product_id == product_id).count()
    product.review_count = total_reviews
    db.commit()

    summary = parse_review_summary(reviews_data)
    return {
        "reviews": [ReviewResponse.model_validate(r) for r in saved_reviews],
        "summary": summary,
        "source": "scraped",
    }

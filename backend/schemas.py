import re
from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class UserRegister(BaseModel):
    email: str
    name: str
    password: str

    @field_validator("email")
    @classmethod
    def _valid_email(cls, v: str) -> str:
        v = (v or "").strip().lower()
        if not _EMAIL_RE.match(v) or len(v) > 255:
            raise ValueError("Format email tidak valid")
        return v

    @field_validator("name")
    @classmethod
    def _valid_name(cls, v: str) -> str:
        v = (v or "").strip()
        if len(v) < 2 or len(v) > 100:
            raise ValueError("Nama harus antara 2 hingga 100 karakter")
        return v

    @field_validator("password")
    @classmethod
    def _valid_password(cls, v: str) -> str:
        if not v or len(v) < 8 or len(v.encode("utf-8")) > 72:
            raise ValueError("Kata sandi minimal 8 karakter dan maksimal 72 byte")
        return v


class UserLogin(BaseModel):
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def _normalize_email(cls, v: str) -> str:
        return (v or "").strip().lower()


class GoogleAuthRequest(BaseModel):
    credential: str

    @field_validator("credential")
    @classmethod
    def _valid_cred(cls, v: str) -> str:
        v = (v or "").strip()
        if not v or len(v) > 4096:
            raise ValueError("Token Google tidak valid")
        return v


class ForgotPasswordRequest(BaseModel):
    email: str

    @field_validator("email")
    @classmethod
    def _valid_forgot_email(cls, v: str) -> str:
        v = (v or "").strip().lower()
        if not _EMAIL_RE.match(v) or len(v) > 255:
            raise ValueError("Format email tidak valid")
        return v


class ResetPasswordRequest(BaseModel):
    email: str
    code: str
    new_password: str

    @field_validator("email")
    @classmethod
    def _valid_reset_email(cls, v: str) -> str:
        v = (v or "").strip().lower()
        if not _EMAIL_RE.match(v) or len(v) > 255:
            raise ValueError("Format email tidak valid")
        return v

    @field_validator("code")
    @classmethod
    def _valid_code(cls, v: str) -> str:
        v = (v or "").strip()
        if not v or len(v) < 6 or len(v) > 32:
            raise ValueError("Kode verifikasi tidak valid")
        return v

    @field_validator("new_password")
    @classmethod
    def _valid_new_pwd(cls, v: str) -> str:
        if not v or len(v) < 8 or len(v.encode("utf-8")) > 72:
            raise ValueError("Kata sandi minimal 8 karakter dan maksimal 72 byte")
        return v


class UserResponse(BaseModel):
    id: int
    email: str
    name: str
    role: str = "user"
    created_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


class SearchRequest(BaseModel):
    keyword: str
    sort_by: str = "default"
    product_limit: int = 10
    review_limit: int = 10
    marketplace: str = "tokopedia"

    @field_validator("keyword")
    @classmethod
    def _valid_keyword(cls, v: str) -> str:
        v = (v or "").strip()
        if not v or len(v) > 120:
            raise ValueError("Kata kunci harus 1 hingga 120 karakter")
        return v

    @field_validator("marketplace")
    @classmethod
    def _valid_mp(cls, v: str) -> str:
        v = (v or "tokopedia").strip().lower()
        if v not in ("tokopedia", "tiktok", "shopee", "all"):
            raise ValueError("Marketplace tidak valid")
        return v

    @field_validator("sort_by")
    @classmethod
    def _valid_sort(cls, v: str) -> str:
        v = (v or "default").strip()
        if v not in ("default", "8", "5", "best"):
            raise ValueError("Opsi sortir tidak valid")
        return v

    @field_validator("product_limit")
    @classmethod
    def _valid_prod_limit(cls, v: int) -> int:
        return max(1, min(int(v or 10), 20))

    @field_validator("review_limit")
    @classmethod
    def _valid_rev_limit(cls, v: int) -> int:
        return max(1, min(int(v or 10), 40))


class MetricsResponse(BaseModel):
    total_products: int
    avg_price: float
    market_volume: str
    top_velocity: str
    total_tokopedia: int = 0
    total_shopee: int = 0
    total_tiktok: int = 0


class ChartDataPoint(BaseModel):
    hour: str = ""
    date: str = ""
    transactions: int = 0
    reviews_delta: int = 0
    estimated_sales: int = 0
    source: str = ""
    marketplace: str = ""


class ProductResponse(BaseModel):
    id: int
    name: str
    price: int
    sold_count: int
    rating: float
    review_count: int
    shop_name: str
    image_url: str
    shopee_url: str
    velocity: str
    title: str = ""
    sold: str = ""
    shop_url: str = ""
    product_url: str = ""
    original_url: str = ""
    description: str = ""
    product_category: str = ""
    condition: str = ""
    weight: str = ""
    variants: str = ""
    stock: int = 0
    marketplace: str = "tokopedia"

    class Config:
        from_attributes = True

    @classmethod
    def from_product(cls, p):
        shopee_url = p.shopee_url or ""
        shop_url = ""
        product_url = shopee_url
        original_url = shopee_url

        if shopee_url:
            from urllib.parse import quote_plus
            if "tiktok.com/view/product/" in shopee_url:
                if p.name:
                    product_url = f"https://www.tiktok.com/search?q={quote_plus(p.name[:80])}"
                    original_url = product_url
                shop_url = ""
            elif "tiktok.com" in shopee_url:
                shop_url = ""
            elif "shopee.co.id" in shopee_url and "-i." in shopee_url:
                try:
                    parts = shopee_url.split("-i.")
                    if len(parts) > 1:
                        ids = parts[1].split("?")[0].split(".")
                        if len(ids) >= 1:
                            shop_id = ids[0]
                            shop_url = f"https://shopee.co.id/shop/{shop_id}"
                except Exception:
                    pass
            elif "shopee.co.id" in shopee_url and "/product/" in shopee_url:
                try:
                    parts = shopee_url.split("/product/")
                    if len(parts) > 1:
                        ids = parts[1].split("?")[0].split("/")
                        if len(ids) >= 1:
                            shop_url = f"https://shopee.co.id/shop/{ids[0]}"
                except Exception:
                    pass
            elif "shop-id.tokopedia.com" in shopee_url:
                if p.name:
                    product_url = f"https://www.tokopedia.com/search?q={quote_plus(p.name[:80])}"
                    original_url = product_url
                if p.shop_name:
                    shop_url = f"https://www.tokopedia.com/search?st=shop&q={quote_plus(p.shop_name)}"
            elif "tokopedia.com/" in shopee_url:
                try:
                    from urllib.parse import urlsplit
                    parts = urlsplit(shopee_url)
                    segs = [s for s in parts.path.split("/") if s]
                    if segs:
                        shop_url = f"https://www.tokopedia.com/{segs[0]}"
                except Exception:
                    pass

        return cls(
            id=p.id, name=p.name, price=p.price, sold_count=p.sold_count,
            rating=p.rating, review_count=p.review_count, shop_name=p.shop_name,
            image_url=p.image_url, shopee_url=shopee_url, velocity=p.velocity,
            title=p.name, sold=f"{p.sold_count} terjual",
            shop_url=shop_url, product_url=product_url,
            original_url=original_url,
            description=getattr(p, "description", "") or "",
            product_category=getattr(p, "product_category", "") or "",
            condition=getattr(p, "condition", "") or "",
            weight=getattr(p, "weight", "") or "",
            variants=getattr(p, "variants", "") or "",
            stock=getattr(p, "stock", 0) or 0,
            marketplace=getattr(p, "marketplace", "tokopedia") or "tokopedia",
        )


class ReviewResponse(BaseModel):
    id: int
    username: str
    rating: float
    comment: str
    created_at: datetime

    class Config:
        from_attributes = True


class ProductDetailResponse(BaseModel):
    product: ProductResponse
    chart_data: list[ChartDataPoint] = []
    competitors: list[ProductResponse] = []
    reviews: list[ReviewResponse] = []


class SearchHistoryResponse(BaseModel):
    id: int
    keyword: str
    category: str
    segment: str
    product_count: int
    total_products: int
    avg_price: float
    avg_rating: float = 0.0
    market_volume: str
    top_velocity: str
    sort_by: str = "default"
    marketplace: str = "tokopedia"
    created_at: datetime

    class Config:
        from_attributes = True


class SearchDetailResponse(BaseModel):
    search: SearchHistoryResponse
    products: list[ProductResponse]
    chart_data: list[ChartDataPoint] = []


class SearchApiResponse(BaseModel):
    search_id: int
    keyword: str
    products: list[ProductResponse]
    metrics: MetricsResponse
    chart_data: list[ChartDataPoint]
    scraper_error: str | None = None


class SyncRequest(BaseModel):
    marketplace: str = ""

    @field_validator("marketplace")
    @classmethod
    def _valid_marketplace(cls, v: str) -> str:
        """Hanya nilai yang dikenal — nilai aneh tidak boleh masuk ke sync."""
        v = (v or "").strip().lower()
        if v not in ("", "tokopedia", "tiktok", "shopee", "all"):
            raise ValueError("marketplace harus tokopedia, tiktok, shopee, all, atau kosong")
        return v


class SyncResponse(BaseModel):
    search_id: int
    keyword: str
    products: list[ProductResponse]
    metrics: MetricsResponse
    chart_data: list[ChartDataPoint]
    synced_at: str
    message: str
    scraper_error: str | None = None


class AutoCrawlKeywordItem(BaseModel):
    search_id: int
    auto_crawl: bool


class AutoCrawlRequest(BaseModel):
    crawl_hour: int
    keywords: list[AutoCrawlKeywordItem]


class AutoCrawlKeywordResponse(BaseModel):
    search_id: int
    keyword: str
    auto_crawl: bool
    last_crawled_at: str | None = None


class AutoCrawlSettingsResponse(BaseModel):
    crawl_hour: int
    keywords: list[AutoCrawlKeywordResponse]


class ScrapeRequest(BaseModel):
    keyword: str
    limit: int = 10


class ReportRequest(BaseModel):
    error_type: str
    details: str

    @field_validator("error_type")
    @classmethod
    def _valid_err_type(cls, v: str) -> str:
        v = (v or "").strip()
        if not v or len(v) > 80:
            raise ValueError("Jenis laporan harus 1 hingga 80 karakter")
        return v

    @field_validator("details")
    @classmethod
    def _valid_details(cls, v: str) -> str:
        v = (v or "").strip()
        if len(v) < 5 or len(v) > 2000:
            raise ValueError("Detail laporan minimal 5 karakter dan maksimal 2000 karakter")
        return v


class ReviewSummaryResponse(BaseModel):
    total_reviews: int
    average_rating: float
    rating_breakdown: dict
    top_variants: list[str]
    recent_snippets: list[str]


class AdminStatsResponse(BaseModel):
    total_users: int
    total_keywords: int
    total_products: int
    total_reviews: int
    db_size_mb: float
    api_status: str


class AdminUserResponse(BaseModel):
    id: int
    email: str
    name: str
    role: str
    last_active_at: Optional[datetime] = None
    search_count: int
    created_at: Optional[datetime] = None


class MergeRequest(BaseModel):
    search_ids: list[int]


class MergeResponse(BaseModel):
    keywords: list[str]
    products: list[ProductResponse]
    metrics: MetricsResponse
    chart_data: list[ChartDataPoint]
    merged_at: str
    marketplaces: list[str] = []

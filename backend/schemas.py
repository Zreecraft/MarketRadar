from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class UserRegister(BaseModel):
    email: str
    name: str
    password: str


class UserLogin(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    name: str
    created_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


class SearchRequest(BaseModel):
    keyword: str
    category: str = ""
    segment: str = ""


class MetricsResponse(BaseModel):
    total_products: int
    avg_price: float
    market_volume: str
    top_velocity: str


class ChartDataPoint(BaseModel):
    hour: str
    transactions: int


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

    class Config:
        from_attributes = True

    @classmethod
    def from_product(cls, p):
        shop_url = ""
        if p.shopee_url:
            parts = p.shopee_url.split("/")
            if len(parts) >= 4:
                shop_url = "/".join(parts[:3])
        original_url = p.shopee_url or ""
        return cls(
            id=p.id, name=p.name, price=p.price, sold_count=p.sold_count,
            rating=p.rating, review_count=p.review_count, shop_name=p.shop_name,
            image_url=p.image_url, shopee_url=p.shopee_url, velocity=p.velocity,
            title=p.name, sold=f"{p.sold_count} terjual",
            shop_url=shop_url or p.shopee_url, product_url=p.shopee_url,
            original_url=original_url,
            description=getattr(p, "description", "") or "",
            product_category=getattr(p, "product_category", "") or "",
            condition=getattr(p, "condition", "") or "",
            weight=getattr(p, "weight", "") or "",
            variants=getattr(p, "variants", "") or "",
            stock=getattr(p, "stock", 0) or 0,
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
    market_volume: str
    top_velocity: str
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


class SyncResponse(BaseModel):
    search_id: int
    keyword: str
    products: list[ProductResponse]
    metrics: MetricsResponse
    chart_data: list[ChartDataPoint]
    synced_at: str
    message: str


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

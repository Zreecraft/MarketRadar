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

    class Config:
        from_attributes = True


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


class MetricsResponse(BaseModel):
    total_products: int
    avg_price: float
    market_volume: str
    top_velocity: str


class ChartDataPoint(BaseModel):
    hour: str
    transactions: int


class SearchApiResponse(BaseModel):
    search_id: int
    keyword: str
    products: list[ProductResponse]
    metrics: MetricsResponse
    chart_data: list[ChartDataPoint]
    scraper_error: str | None = None

from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), default="user")
    crawl_hour = Column(Integer, default=9)
    last_active_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    searches = relationship("SearchHistory", back_populates="user", cascade="all, delete-orphan")


class SearchHistory(Base):
    __tablename__ = "search_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    keyword = Column(String(255), nullable=False)
    category = Column(String(100), default="Semua Kategori")
    segment = Column(String(100), default="Semua Segmen")
    product_count = Column(Integer, default=0)
    total_products = Column(Integer, default=0)
    avg_price = Column(Float, default=0)
    market_volume = Column(String(50), default="0")
    top_velocity = Column(String(50), default="0%")
    sort_by = Column(String(20), default="default")
    marketplace = Column(String(50), default="tokopedia")
    auto_crawl = Column(Boolean, default=False)
    last_crawled_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="searches")
    products = relationship("Product", back_populates="search")


class ProductSnapshot(Base):
    __tablename__ = "product_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    product_name = Column(String(500), default="")
    review_count = Column(Integer, default=0)
    sold_count = Column(Integer, default=0)
    price = Column(Integer, default=0)
    rating = Column(Float, default=0)
    scraped_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    search_id = Column(Integer, ForeignKey("search_history.id"), nullable=False)
    name = Column(String(500), nullable=False)
    price = Column(Integer, default=0)
    sold_count = Column(Integer, default=0)
    rating = Column(Float, default=0)
    review_count = Column(Integer, default=0)
    shop_name = Column(String(255), default="")
    image_url = Column(Text, default="")
    shopee_url = Column(Text, default="")
    velocity = Column(String(50), default="0%/jam")
    description = Column(Text, default="")
    product_category = Column(String(255), default="")
    condition = Column(String(50), default="")
    weight = Column(String(50), default="")
    variants = Column(Text, default="")
    stock = Column(Integer, default=0)
    marketplace = Column(String(50), default="tokopedia")
    scraped_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    search = relationship("SearchHistory", back_populates="products")
    reviews = relationship("Review", back_populates="product", cascade="all, delete-orphan")


class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    username = Column(String(255), default="")
    rating = Column(Float, default=0)
    comment = Column(Text, default="")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    product = relationship("Product", back_populates="reviews")


class ScrapeCache(Base):
    """Cache hasil scrape (hemat kuota Apify). Key = hash(keyword|sort|marketplace|limit)."""
    __tablename__ = "scrape_cache"

    id = Column(Integer, primary_key=True, index=True)
    cache_key = Column(String(64), unique=True, index=True, nullable=False)
    marketplace = Column(String(50), default="")
    result_json = Column(Text, default="")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class ProductCache(Base):
    """
    Cache detail+review per PRODUK (dedupe lintas keyword & user).
    Key unik: marketplace + item_id. Dipakai jalur on-demand saat user buka produk.
    """
    __tablename__ = "product_cache"
    __table_args__ = (
        UniqueConstraint("marketplace", "item_id", name="uq_product_cache_key"),
    )

    id = Column(Integer, primary_key=True, index=True)
    marketplace = Column(String(50), nullable=False, index=True)
    item_id = Column(String(64), nullable=False, index=True)
    detail_json = Column(Text, default="")
    reviews_json = Column(Text, default="")
    last_fetch = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class PasswordResetToken(Base):
    """Token OTP reset kata sandi (disimpan dalam bentuk hash SHA-256, berlaku 15 menit)."""
    __tablename__ = "password_reset_tokens"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    token_hash = Column(String(64), nullable=False, index=True)
    used = Column(Boolean, default=False)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class DailyQuotaUsage(Base):
    """Pemakaian kuota live-scrape harian per user (tidak ikut terhapus saat riwayat dihapus)."""
    __tablename__ = "daily_quota_usage"
    __table_args__ = (
        UniqueConstraint("user_id", "date_wib", name="uq_daily_quota_user_date"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    date_wib = Column(String(10), nullable=False, index=True)  # YYYY-MM-DD (UTC+7)
    used_count = Column(Integer, default=0)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

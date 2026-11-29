"""
Auto-Crawl Scheduler - APScheduler background job untuk auto-crawling Tokopedia.
- Sequential: satu keyword per satu, tunggu selesai
- Auto-pause: skip user inaktif >14 hari
- Overwrite: hapus produk lama, insert baru
"""
import sys
import os
import random
import time
from datetime import datetime, timezone, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from apscheduler.schedulers.background import BackgroundScheduler
from database import SessionLocal
from models import User, SearchHistory, Product, Review, ProductSnapshot
from scraper.adapter import scrape_search
from services.backup import backup_database
from config import SYNC_JITTER_MAX_SECONDS
from services.cache import make_cache_key
from services.scrape_manager import get_scrape

scheduler = BackgroundScheduler()


def init_scheduler():
    scheduler.add_job(auto_crawl_job, "cron", minute=0, id="auto_crawl")
    scheduler.add_job(backup_database, "cron", hour=3, minute=0, id="daily_backup", misfire_grace_time=3600)
    scheduler.start()
    print("[Scheduler] APScheduler started - auto-crawl check setiap menit ke-0")
    print("[Scheduler] Auto-backup database harian aktif - tiap jam 03:00 (folder backend/backups/)")
    # Backup saat server menyala (aman kalau server sempat mati lama)
    backup_database()


def shutdown_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
        print("[Scheduler] APScheduler stopped")


def auto_crawl_job():
    db = SessionLocal()
    try:
        now_utc = datetime.now(timezone.utc)
        now_wib = now_utc + timedelta(hours=7)
        current_hour = now_wib.hour

        users = db.query(User).filter(User.crawl_hour == current_hour).all()

        if not users:
            return

        total_keywords = 0
        total_success = 0
        total_failed = 0

        for user in users:
            if user.last_active_at:
                last_active = user.last_active_at
                if last_active.tzinfo is None:
                    last_active = last_active.replace(tzinfo=timezone.utc)
                inactive_days = (now_utc - last_active).days
                if inactive_days > 14:
                    db.query(SearchHistory).filter(
                        SearchHistory.user_id == user.id,
                        SearchHistory.auto_crawl == True,
                    ).update({"auto_crawl": False})
                    db.commit()
                    print(f"[AutoCrawl] PAUSE {user.name} - inaktif {inactive_days} hari")
                    continue

            keywords = (
                db.query(SearchHistory)
                .filter(
                    SearchHistory.user_id == user.id,
                    SearchHistory.auto_crawl == True,
                )
                .all()
            )

            if not keywords:
                continue

            print(f"[AutoCrawl] User '{user.name}': {len(keywords)} keyword")

            # Jitter: sebar waktu mulai antar-user supaya tidak menumpuk di detik ke-0
            if SYNC_JITTER_MAX_SECONDS > 0:
                delay = random.uniform(0, SYNC_JITTER_MAX_SECONDS)
                print(f"[AutoCrawl]   jitter {delay:.1f}s untuk '{user.name}'")
                time.sleep(delay)

            for search in keywords:
                total_keywords += 1
                try:
                    print(f"[AutoCrawl]   Crawling '{search.keyword}'...")

                    existing_products = db.query(Product).filter(Product.search_id == search.id).all()
                    for p in existing_products:
                        db.add(ProductSnapshot(
                            product_id=p.id,
                            product_name=p.name,
                            review_count=p.review_count or 0,
                            sold_count=p.sold_count or 0,
                            price=p.price or 0,
                            rating=p.rating or 0,
                        ))
                    db.flush()

                    mp = search.marketplace or "tokopedia"
                    crawl_key = make_cache_key(search.keyword, "default", mp, 10)

                    # Hemat kuota: kalau budget Apify habis atau semua token mati,
                    # jangan nembak actor Shopee yang pasti gagal. Lewati jujur.
                    if mp == "shopee":
                        from scraper.shopee_scraper import apify_budget_exhausted, _dead_tokens
                        from config import APIFY_TOKENS
                        if apify_budget_exhausted():
                            print(f"[AutoCrawl]   SKIP '{search.keyword}' - budget Apify habis hari ini")
                            continue
                        if all(t in _dead_tokens for t in APIFY_TOKENS):
                            print(f"[AutoCrawl]   SKIP '{search.keyword}' - semua token Apify kena blacklist")
                            continue

                    def _produce_crawl(kw=search.keyword, market=mp):
                        return scrape_search(kw, 10, marketplace=market)

                    # read_cache=False -> auto-crawl ambil data segar; TETAP kena dedupe + limiter
                    result, _src = get_scrape(crawl_key, mp, _produce_crawl, crawl_key, False)
                    print(f"[AutoCrawl]   source={_src}")

                    db.query(Review).filter(
                        Review.product_id.in_(
                            db.query(Product.id).filter(Product.search_id == search.id)
                        )
                    ).delete(synchronize_session=False)
                    db.query(Product).filter(Product.search_id == search.id).delete()

                    for p in result["products"]:
                        db.add(
                            Product(
                                search_id=search.id,
                                name=p["name"],
                                price=p["price"],
                                sold_count=p["sold_count"],
                                rating=p["rating"],
                                review_count=p["review_count"],
                                shop_name=p["shop_name"],
                                image_url=p["image_url"],
                                shopee_url=p["shopee_url"],
                                velocity=p["velocity"],
                                description=p.get("description", ""),
                                marketplace=p.get("marketplace", search.marketplace or "tokopedia"),
                            )
                        )

                    search.last_crawled_at = now_utc
                    search.product_count = len(result["products"])
                    if result.get("metrics"):
                        search.total_products = result["metrics"]["total_products"]
                        search.avg_price = result["metrics"]["avg_price"]
                        search.market_volume = result["metrics"]["market_volume"]
                        search.top_velocity = result["metrics"]["top_velocity"]
                    db.commit()

                    total_success += 1
                    print(f"[AutoCrawl]   OK '{search.keyword}': {len(result['products'])} produk")

                except Exception as e:
                    db.rollback()
                    total_failed += 1
                    print(f"[AutoCrawl]   ERR '{search.keyword}': {e}")

        if total_keywords > 0:
            print(f"[AutoCrawl] Selesai: {total_success}/{total_keywords} berhasil, {total_failed} gagal")

    except Exception as e:
        print(f"[AutoCrawl] Fatal error: {e}")
    finally:
        db.close()

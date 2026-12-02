"""
Auto-Backup Database SQLite - salin marketradar.db ke folder backups/ dengan timestamp.
- Pakai sqlite3 backup API (aman walau database sedang dipakai server).
- Otomatis hapus backup yang lebih tua dari RETENTION_DAYS.
- Restore: python scripts/restore_backup.py backups/marketradar_YYYYMMDD_HHMMSS.db
"""
import os
import sqlite3
import shutil
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "marketradar.db")
BACKUP_DIR = os.path.join(BASE_DIR, "backups")
RETENTION_DAYS = 30


def backup_database() -> str | None:
    """Buat backup database. Mengembalikan path backup, atau None jika gagal/tidak ada DB."""
    from config import IS_SQLITE
    if not IS_SQLITE:
        print("[Backup] Non-SQLite database aktif, auto-backup file SQLite dilewati.")
        return None
    if not os.path.exists(DB_PATH):
        print("[Backup] DB tidak ditemukan, skip backup:", DB_PATH)
        return None

    try:
        os.makedirs(BACKUP_DIR, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        dest_path = os.path.join(BACKUP_DIR, f"marketradar_{timestamp}.db")

        # sqlite3 backup API: konsisten walau server sedang menulis
        src = sqlite3.connect(DB_PATH)
        dest = sqlite3.connect(dest_path)
        try:
            with dest:
                src.backup(dest)
        finally:
            dest.close()
            src.close()

        size_kb = round(os.path.getsize(dest_path) / 1024, 1)
        print(f"[Backup] OK -> {os.path.basename(dest_path)} ({size_kb} KB)")

        _cleanup_old_backups()
        return dest_path
    except Exception as e:
        print(f"[Backup] GAGAL: {e}")
        return None


def _cleanup_old_backups():
    """Hapus backup yang lebih tua dari RETENTION_DAYS."""
    if not os.path.isdir(BACKUP_DIR):
        return
    cutoff = datetime.now() - timedelta(days=RETENTION_DAYS)
    removed = 0
    for name in os.listdir(BACKUP_DIR):
        if not (name.startswith("marketradar_") and name.endswith(".db")):
            continue
        path = os.path.join(BACKUP_DIR, name)
        try:
            # timestamp format: marketradar_YYYYMMDD_HHMMSS.db
            ts_str = name[len("marketradar_"):-len(".db")]
            created = datetime.strptime(ts_str, "%Y%m%d_%H%M%S")
            if created < cutoff:
                os.remove(path)
                removed += 1
        except (ValueError, OSError):
            continue
    if removed:
        print(f"[Backup] Cleanup: {removed} backup lama (> {RETENTION_DAYS} hari) dihapus")


def restore_backup(backup_path: str) -> bool:
    """Restore database dari file backup. Database lama di-suffix .pre-restore (tidak dihapus)."""
    if not os.path.exists(backup_path):
        print("[Restore] File backup tidak ditemukan:", backup_path)
        return False

    # Validasi bahwa file memang database SQLite yang sehat
    try:
        conn = sqlite3.connect(f"file:{backup_path}?mode=ro", uri=True)
        conn.execute("SELECT count(*) FROM sqlite_master").fetchone()
        conn.close()
    except Exception as e:
        print(f"[Restore] File backup tidak valid: {e}")
        return False

    try:
        if os.path.exists(DB_PATH):
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            suffix = f".pre-restore-{stamp}"
            shutil.move(DB_PATH, DB_PATH + suffix)
            print(f"[Restore] DB lama dipindah -> marketradar.db{suffix}")
        shutil.copy2(backup_path, DB_PATH)
        print("[Restore] OK. Database sudah diganti dari:", backup_path)
        return True
    except Exception as e:
        print(f"[Restore] GAGAL: {e}")
        return False


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "restore":
        target = sys.argv[2] if len(sys.argv) > 2 else ""
        if not target:
            print("Pakai: python services/backup.py restore backups/marketradar_YYYYMMDD_HHMMSS.db")
        else:
            restore_backup(target)
    else:
        backup_database()

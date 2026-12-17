import os
import time
import logging
from pathlib import Path

logger = logging.getLogger("RetentionCleaner")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

STORAGE_DIR = Path(__file__).resolve().parent.parent.parent / "storage"

def clean_old_files(directory: Path, max_age_days: int = 30) -> int:
    """
    Deletes files older than max_age_days in directory.
    Returns count of deleted files.
    """
    if not directory.exists():
        return 0

    now = time.time()
    cutoff = now - (max_age_days * 86400)
    deleted_count = 0

    for file_path in directory.glob("*.*"):
        if file_path.is_file():
            try:
                mtime = file_path.stat().st_mtime
                if mtime < cutoff:
                    size_mb = file_path.stat().st_size / (1024 * 1024)
                    file_path.unlink()
                    deleted_count += 1
                    logger.info(f"Purged expired file: {file_path.name} ({size_mb:.2f} MB)")
            except Exception as e:
                logger.warning(f"Error deleting {file_path.name}: {e}")

    return deleted_count

def run_retention_check(max_vod_days: int = 60, max_highlight_days: int = 30):
    logger.info("Running storage retention check...")
    vod_dir = STORAGE_DIR / "vods"
    hl_dir = STORAGE_DIR / "highlights"

    v_del = clean_old_files(vod_dir, max_age_days=max_vod_days)
    h_del = clean_old_files(hl_dir, max_age_days=max_highlight_days)

    logger.info(f"Retention complete: Cleaned {v_del} old VODs, {h_del} old highlights.")

if __name__ == "__main__":
    run_retention_check()

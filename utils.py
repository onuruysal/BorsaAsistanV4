"""Yardımcı fonksiyonlar ve logging"""
import os
import sys
import io
import math
import glob
import logging
from datetime import datetime, timedelta

from config import SCRIPT_DIR, CACHE_MAX_AGE_DAYS

# Encoding fix
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Logging
LOG_DIR = os.path.join(SCRIPT_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

log_file = os.path.join(LOG_DIR, f"borsa_{datetime.now().strftime('%Y%m%d')}.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(log_file, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ]
)
logger = logging.getLogger("borsa")


def safe_float(val, default=0.0):
    try:
        v = float(val)
        return default if math.isnan(v) else v
    except (TypeError, ValueError):
        return default


def safe_int(val, default=0):
    try:
        v = float(val)
        return default if math.isnan(v) else int(v)
    except (TypeError, ValueError):
        return default


def compute_target_price(close: float, stop_loss: float, rr: float = 2.5) -> float:
    """Risk mesafesinin rr katı kadar hedef fiyat (varsayılan 2.5R)."""
    denom = close - stop_loss
    if denom == 0:
        return close
    return close + denom * rr


# Cache
def get_cache_dir() -> str:
    cache_dir = os.path.join(SCRIPT_DIR, ".cache")
    os.makedirs(cache_dir, exist_ok=True)
    return cache_dir


def clean_old_cache():
    cache_dir = get_cache_dir()
    cutoff = datetime.now() - timedelta(days=CACHE_MAX_AGE_DAYS)
    deleted = 0
    for f in glob.glob(os.path.join(cache_dir, "*.pkl")):
        try:
            mtime = datetime.fromtimestamp(os.path.getmtime(f))
            if mtime < cutoff:
                os.remove(f)
                deleted += 1
        except Exception:
            pass
    if deleted > 0:
        logger.info(f"Cache temizlendi: {deleted} eski dosya silindi")


def find_latest_cache(ticker: str):
    cache_dir = get_cache_dir()
    pattern = os.path.join(cache_dir, f"{ticker}_*.pkl")
    files = glob.glob(pattern)
    if not files:
        return None
    return max(files, key=os.path.getmtime)
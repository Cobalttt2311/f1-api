"""
Lightweight Thread-Safe In-Memory TTL Cache & Table Existence Cache
"""

import threading
from datetime import datetime
from functools import wraps
from typing import Any, Callable, Dict
from cachetools import TTLCache
from core.database import get_db_cursor

_cache_lock = threading.Lock()

# Warm caches segmented by data volatility
_historical_cache: TTLCache = TTLCache(maxsize=512, ttl=3600)  # 1 hour for immutable/historical seasons
_active_cache: TTLCache = TTLCache(maxsize=256, ttl=180)       # 3 minutes for active season data
_table_exists_cache: Dict[str, bool] = {}


def is_historical_year(year: Any) -> bool:
    try:
        return int(year) < datetime.utcnow().year
    except Exception:
        return False


def ttl_cached(key_prefix: str, year_arg_index: int = None, year_kwarg: str = "year"):
    """
    Caches service method return values in RAM using TTLCache.
    Uses longer TTL for historical seasons (immutable data) and shorter TTL for current season.
    """
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Skip self if bound method
            cache_args = args[1:] if args and hasattr(args[0], func.__name__) else args
            year_val = kwargs.get(year_kwarg)
            if year_val is None and year_arg_index is not None and len(cache_args) > year_arg_index:
                year_val = cache_args[year_arg_index]

            bucket = _historical_cache if (year_val is not None and is_historical_year(year_val)) else _active_cache
            cache_key = (key_prefix, cache_args, tuple(sorted(kwargs.items())))

            with _cache_lock:
                if cache_key in bucket:
                    return bucket[cache_key]

            result = func(*args, **kwargs)

            with _cache_lock:
                bucket[cache_key] = result
            return result

        return wrapper
    return decorator


def table_exists(table_name: str) -> bool:
    """
    Checks once whether a PostgreSQL table exists and caches the result in process memory,
    avoiding repeated `SELECT to_regclass(...)` round-trips on every API request.
    """
    qualified = table_name if "." in table_name else f"public.{table_name}"
    with _cache_lock:
        if qualified in _table_exists_cache:
            return _table_exists_cache[qualified]

    exists = False
    try:
        with get_db_cursor() as cur:
            cur.execute("SELECT to_regclass(%s) AS tbl;", (qualified,))
            row = cur.fetchone()
            exists = bool(row and row.get("tbl"))
    except Exception:
        exists = False

    with _cache_lock:
        if exists:
            _table_exists_cache[qualified] = True
    return exists


def clear_all_caches() -> None:
    with _cache_lock:
        _historical_cache.clear()
        _active_cache.clear()
        _table_exists_cache.clear()

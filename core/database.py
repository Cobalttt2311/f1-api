"""
Database Connection Pool & Context Manager
"""

import threading
import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager
from core.config import settings

_pool_lock = threading.Lock()
_db_pool = None


def _get_pool():
    global _db_pool
    if _db_pool is None:
        with _pool_lock:
            if _db_pool is None:
                _db_pool = pool.ThreadedConnectionPool(
                    minconn=1,
                    maxconn=10,
                    dbname=settings.DB_NAME,
                    user=settings.DB_USER,
                    password=settings.DB_PASSWORD,
                    host=settings.DB_HOST,
                    port=settings.DB_PORT,
                )
    return _db_pool


@contextmanager
def get_db_cursor():
    """
    Context manager for safe pooled PostgreSQL connection handling with dict results.
    Automatically validates stale connections, commits, and returns connection to pool.
    """
    db_pool = _get_pool()
    conn = db_pool.getconn()
    try:
        if conn.closed:
            db_pool.putconn(conn, close=True)
            conn = db_pool.getconn()
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            yield cur
            conn.commit()
    except (psycopg2.OperationalError, psycopg2.InterfaceError):
        try:
            db_pool.putconn(conn, close=True)
        except Exception:
            pass
        # Retry once on fresh connection if pooler dropped an idle connection
        conn = db_pool.getconn()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                yield cur
                conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            db_pool.putconn(conn)
        return
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
        raise
    finally:
        if conn and not conn.closed:
            try:
                db_pool.putconn(conn)
            except Exception:
                pass

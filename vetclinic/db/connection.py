"""Модуль подключения к PostgreSQL."""
from contextlib import contextmanager

import psycopg2
import psycopg2.extras

from config import DB_CONFIG


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


@contextmanager
def db_cursor(dict_cursor=True):
    conn = get_connection()
    try:
        factory = psycopg2.extras.RealDictCursor if dict_cursor else None
        cur = conn.cursor(cursor_factory=factory)
        try:
            yield cur
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cur.close()
    finally:
        conn.close()


def test_connection() -> str:
    with db_cursor() as cur:
        cur.execute("SELECT version()")
        row = cur.fetchone()
        return row["version"] if isinstance(row, dict) else row[0]

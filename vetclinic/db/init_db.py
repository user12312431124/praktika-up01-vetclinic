"""Создание БД uchet, таблиц и демо-данных."""
from __future__ import annotations

import os
import sys

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from config import DB_CONFIG


def _admin_connect(dbname="postgres"):
    cfg = DB_CONFIG.copy()
    cfg["dbname"] = dbname
    return psycopg2.connect(**cfg)


def ensure_database():
    conn = _admin_connect("postgres")
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (DB_CONFIG["dbname"],))
    exists = cur.fetchone()
    if not exists:
        cur.execute(f'CREATE DATABASE "{DB_CONFIG["dbname"]}" ENCODING \'UTF8\'')
        print(f"Создана база {DB_CONFIG['dbname']}")
    else:
        print(f"База {DB_CONFIG['dbname']} уже существует")
    cur.close()
    conn.close()


def run_sql_file(path: str):
    with open(path, "r", encoding="utf-8") as f:
        sql = f.read()
    conn = _admin_connect(DB_CONFIG["dbname"])
    try:
        cur = conn.cursor()
        cur.execute(sql)
        conn.commit()
        print(f"Выполнено: {os.path.basename(path)}")
    finally:
        conn.close()


def main():
    ensure_database()
    base = os.path.dirname(os.path.abspath(__file__))
    run_sql_file(os.path.join(base, "schema_tables.sql"))
    run_sql_file(os.path.join(base, "seed.sql"))
    print("Инициализация БД завершена.")


if __name__ == "__main__":
    main()

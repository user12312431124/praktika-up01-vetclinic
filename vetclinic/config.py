"""Настройки подключения к PostgreSQL."""
import os

DB_CONFIG = {
    "host": os.getenv("VET_DB_HOST", "localhost"),
    "port": int(os.getenv("VET_DB_PORT", "5432")),
    "dbname": os.getenv("VET_DB_NAME", "uchet"),
    "user": os.getenv("VET_DB_USER", "postgres"),
    "password": os.getenv("VET_DB_PASSWORD", "postgres"),
}

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXPORTS_DIR = os.path.join(BASE_DIR, "exports")
SAMPLES_DIR = os.path.join(BASE_DIR, "samples")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

os.makedirs(EXPORTS_DIR, exist_ok=True)

import os
from dotenv import load_dotenv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")

def get_required_env(name: str) -> str:

    value = os.getenv(name)

    if not value:
        raise RuntimeError(f"Missing environment variable: {name}")
    return value

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")

DB_MIN_POOL_SIZE = int(os.getenv("DB_MIN_POOL_SIZE", "2"))
DB_MAX_POOL_SIZE = int(os.getenv("DB_MAX_POOL_SIZE", "10"))

if DB_MIN_POOL_SIZE < 0:

    raise RuntimeError("DB_MIN_POOL_SIZE cannot be negative")


if DB_MAX_POOL_SIZE < 1 or DB_MAX_POOL_SIZE < DB_MIN_POOL_SIZE:

    raise RuntimeError("Invalid connection pool size configuration")
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool
from app.core.config import (
    DB_HOST,
    DB_NAME,
    DB_PASSWORD,
    DB_PORT,
    DB_USER,
    DB_MAX_POOL_SIZE,
    DB_MIN_POOL_SIZE
)

pool = ConnectionPool(
    kwargs={
        "host": DB_HOST,
        "port": DB_PORT,
        "dbname": DB_NAME,
        "user": DB_USER,
        "password": DB_PASSWORD,
        "row_factory": dict_row,
    },
    min_size=DB_MIN_POOL_SIZE,
    max_size=DB_MAX_POOL_SIZE,
    open=False
)
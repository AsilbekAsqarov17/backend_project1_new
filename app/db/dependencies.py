from app.db.pool import pool
from psycopg.connection import Connection

def get_db_connection():
    connection = pool.getconn()

    try:
        with connection.transaction():
            yield connection
    finally:
        pool.putconn(connection)
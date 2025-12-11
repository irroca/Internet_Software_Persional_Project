"""
AI Service - 数据库连接模块
"""
import mysql.connector
from mysql.connector import pooling
from contextlib import contextmanager
from config import settings

# 创建连接池
db_pool = pooling.MySQLConnectionPool(
    pool_name="ai_service_pool",
    pool_size=5,
    host=settings.DB_HOST,
    port=settings.DB_PORT,
    database=settings.DB_NAME,
    user=settings.DB_USER,
    password=settings.DB_PASSWORD,
    charset='utf8mb4',
    collation='utf8mb4_unicode_ci'
)


@contextmanager
def get_db_connection():
    """获取数据库连接的上下文管理器"""
    conn = db_pool.get_connection()
    try:
        yield conn
    finally:
        conn.close()


@contextmanager  
def get_db_cursor(dictionary=True):
    """获取数据库游标的上下文管理器"""
    with get_db_connection() as conn:
        cursor = conn.cursor(dictionary=dictionary)
        try:
            yield cursor
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()

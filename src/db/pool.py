"""
Database connection pool management.
"""
import os
from contextlib import asynccontextmanager
from psycopg_pool import AsyncConnectionPool

_pool = None

async def init_db_pool(conn_str: str = None, min_size: int = 1, max_size: int = 10):
    """
    Initializes the global database connection pool.
    """
    global _pool
    if _pool is not None:
        return

    if conn_str is None:
        conn_str = os.getenv("DATABASE_DSN") or os.getenv("DATABASE_URL")
    
    if not conn_str:
        raise ValueError("DATABASE_DSN is not set")

    _pool = AsyncConnectionPool(
        conninfo=conn_str,
        min_size=min_size,
        max_size=max_size,
        open=False, # Don't open immediately, let the context manager or explicit open handle it if needed, or just open=True
        kwargs={"autocommit": True} # Ensure autocommit is on for async
    )
    await _pool.open()

async def close_db_pool():
    """
    Closes the global database connection pool.
    Should be called during application shutdown to ensure all connections are released gracefully.
    """
    global _pool
    if _pool:
        await _pool.close()
        _pool = None

@asynccontextmanager
async def get_db_connection():
    """
    Yields a connection from the pool.
    
    Usage:
        async with get_db_connection() as conn:
            async with conn.cursor() as cur:
                await cur.execute(...)
    
    This context manager handles borrowing a connection from the pool and returning it
    automatically when the block exits, even if an exception occurs.
    """
    global _pool
    if _pool is None:
        raise RuntimeError("DB pool is not initialized. Call init_db_pool() first.")
    
    async with _pool.connection() as conn:
        yield conn

import pytest
import os
import asyncio
import sys
from dotenv import load_dotenv
from src.db.pool import init_db_pool, close_db_pool, get_db_connection

# Load environment variables from .env file
load_dotenv()

# Force SelectorEventLoop on Windows for psycopg compatibility
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

@pytest.fixture(scope="session")
def event_loop():
    """
    Create an instance of the default event loop for each test case.
    """
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session", autouse=True)
async def db_pool(event_loop):
    """
    Initialize the DB pool for the test session.
    """
    # You might want to read from a .env.test or similar here
    db_url = os.getenv("DATABASE_DSN") or os.getenv("DATABASE_URL")
    if not db_url:
        pytest.skip("DATABASE_DSN not set")
        
    await init_db_pool(db_url, min_size=1, max_size=5)
    yield
    await close_db_pool()

@pytest.fixture(autouse=True)
async def clean_db():
    """
    Clean up tables before/after each test.
    """
    async with get_db_connection() as conn:
        async with conn.cursor() as cur:
            await cur.execute("TRUNCATE auth_users, user_profiles, refresh_tokens CASCADE;")
    yield

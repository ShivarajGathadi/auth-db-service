import asyncio
import os
from src.db.pool import init_db_pool, close_db_pool, get_db_connection

async def main():
    db_url = os.getenv("DATABASE_DSN")
    if not db_url:
        print("Error: DATABASE_DSN environment variable is not set.")
        return

    print(f"Connecting to DB...")
    # Initialize pool with min_size=1 to ensure we can connect
    await init_db_pool(db_url, min_size=1, max_size=1)

    try:
        async with get_db_connection() as conn:
            async with conn.cursor() as cur:
                migration_file = "migrations/0001_create_auth_tables.sql"
                if os.path.exists(migration_file):
                    with open(migration_file, "r") as f:
                        sql = f.read()
                        print(f"Applying {migration_file}...")
                        await cur.execute(sql)
                        print("Migration applied successfully.")
                else:
                    print(f"Error: {migration_file} not found.")
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        await close_db_pool()

if __name__ == "__main__":
    # Fix for Windows: Psycopg requires SelectorEventLoop, not ProactorEventLoop
    if os.name == 'nt':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())

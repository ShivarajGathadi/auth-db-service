import pytest
import asyncio
from datetime import datetime, timedelta, timezone
from src.db import repo

@pytest.mark.asyncio
async def test_concurrent_pool_usage():
    """
    Stress test the connection pool with concurrent requests.
    This ensures we don't hit 'pool exhausted' errors or deadlocks under load.
    """
    # 1. Setup: Create a user and a token
    username = "concurrent_user"
    user_id = await repo.create_user_with_profile(username, "hash", {})
    
    raw_token = "concurrent-token-123"
    expires = datetime.now(timezone.utc) + timedelta(days=1)
    await repo.store_refresh_token(user_id, raw_token, expires)

    # 2. Define a task that hits the DB
    async def verify_task():
        return await repo.verify_refresh_token(user_id, raw_token)

    # 3. Run many concurrent tasks (more than default pool min size)
    # Default max is usually 10 in our settings, let's try 20 concurrent ops
    # The pool should queue them and process them as connections become available.
    count = 50
    tasks = [verify_task() for _ in range(count)]
    
    results = await asyncio.gather(*tasks)

    # 4. Verify all succeeded
    assert len(results) == count
    assert all(r is not None for r in results)
    assert all(r["user_id"] == user_id for r in results)

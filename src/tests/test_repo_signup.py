import pytest
from src.db import repo

@pytest.mark.asyncio
async def test_create_user_with_profile():
    username = "testuser"
    pw_hash = "hashed_secret"
    profile = {
        "full_name": "Test User",
        "avatar_url": "http://example.com/avatar.jpg"
    }
    
    user_id = await repo.create_user_with_profile(username, pw_hash, profile)
    assert user_id is not None
    
    user = await repo.get_user_by_username(username)
    assert user["username"] == username
    assert user["password_hash"] == pw_hash
    assert user["is_active"] is True

@pytest.mark.asyncio
async def test_duplicate_username():
    username = "dupuser"
    await repo.create_user_with_profile(username, "hash", {})
    
    with pytest.raises(Exception): # psycopg.errors.UniqueViolation
        await repo.create_user_with_profile(username, "hash2", {})

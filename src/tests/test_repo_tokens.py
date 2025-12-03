import pytest
from datetime import datetime, timedelta, timezone
from src.db import repo

@pytest.mark.asyncio
async def test_store_and_verify_refresh_token():
    # Setup user
    user_id = await repo.create_user_with_profile("tokenuser", "hash", {})
    
    raw_token = "raw-token-string-123"
    expires_at = datetime.now(timezone.utc) + timedelta(days=7)
    
    # Store
    token_id = await repo.store_refresh_token(user_id, raw_token, expires_at, jti="jti-1")
    assert token_id is not None
    
    # Verify valid
    token_data = await repo.verify_refresh_token(user_id, raw_token)
    assert token_data is not None
    assert token_data["id"] == token_id
    assert token_data["jti"] == "jti-1"
    
    # Verify invalid (wrong token)
    assert await repo.verify_refresh_token(user_id, "wrong-token") is None

@pytest.mark.asyncio
async def test_revoke_refresh_token():
    user_id = await repo.create_user_with_profile("revokeuser", "hash", {})
    raw_token = "revoke-me"
    expires_at = datetime.now(timezone.utc) + timedelta(days=1)
    
    token_id = await repo.store_refresh_token(user_id, raw_token, expires_at)
    
    # Revoke
    await repo.revoke_refresh_token_by_id(token_id)
    
    # Verify fails
    assert await repo.verify_refresh_token(user_id, raw_token) is None

@pytest.mark.asyncio
async def test_replace_refresh_token():
    user_id = await repo.create_user_with_profile("rotateuser", "hash", {})
    old_token = "old-token"
    new_token = "new-token"
    expires = datetime.now(timezone.utc) + timedelta(days=1)
    
    old_id = await repo.store_refresh_token(user_id, old_token, expires)
    
    # Rotate
    new_id = await repo.replace_refresh_token(old_id, new_token, expires, new_jti="new-jti")
    
    # Old should be revoked
    assert await repo.verify_refresh_token(user_id, old_token) is None
    
    # New should be valid
    new_data = await repo.verify_refresh_token(user_id, new_token)
    assert new_data is not None
    assert new_data["id"] == new_id

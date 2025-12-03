"""
Repository layer for Database operations.
Contains functions for user creation, token management, etc.
Strictly DB interaction logic. No JWT generation or password hashing implementation here.
"""
import os
import hashlib
import hmac
from typing import Optional, Dict, Any
from datetime import datetime
from .pool import get_db_connection

def _hash_token(raw_token: str) -> str:
    """
    Helper to hash a raw token using HMAC-SHA256.
    Uses REFRESH_TOKEN_HASH_SECRET from environment.
    """
    secret = os.getenv("REFRESH_TOKEN_HASH_SECRET", "default-insecure-secret-for-dev")
    return hmac.new(
        secret.encode('utf-8'),
        raw_token.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()

async def create_user_with_profile(username: str, password_hash: str, profile_dict: Dict[str, Any]) -> str:
    """
    Creates a new user and their profile in a transaction.
    
    Args:
        username: Unique identifier (email/handle).
        password_hash: Pre-hashed password string.
        profile_dict: Dictionary containing profile fields (full_name, avatar_url, etc).
        
    Returns:
        The new user ID (UUID string).
        
    Raises:
        psycopg.errors.UniqueViolation: If username already exists.
    """
    async with get_db_connection() as conn:
        async with conn.cursor() as cur:
            # Insert User
            await cur.execute(
                "INSERT INTO auth_users (username, password_hash) VALUES (%s, %s) RETURNING id",
                (username, password_hash)
            )
            user_id = (await cur.fetchone())[0]
            
            # Insert Profile
            # Extract known fields, default to None
            full_name = profile_dict.get("full_name")
            avatar_url = profile_dict.get("avatar_url")
            preferences = profile_dict.get("preferences", "{}") # Assuming json string or dict handled by adapter
            
            await cur.execute(
                """
                INSERT INTO user_profiles (user_id, full_name, avatar_url, preferences) 
                VALUES (%s, %s, %s, %s)
                """,
                (user_id, full_name, avatar_url, preferences)
            )
            
            return str(user_id)

async def get_user_by_username(username: str) -> Optional[Dict[str, Any]]:
    """
    Retrieves a user by username. Returns minimal auth fields.
    """
    async with get_db_connection() as conn:
        async with conn.cursor() as cur:
            await cur.execute(
                "SELECT id, username, password_hash, is_active FROM auth_users WHERE username = %s",
                (username,)
            )
            row = await cur.fetchone()
            if row:
                return {
                    "id": str(row[0]),
                    "username": row[1],
                    "password_hash": row[2],
                    "is_active": row[3]
                }
            return None

async def store_refresh_token(user_id: str, raw_refresh_token: str, expires_at: datetime, jti: str = None, device_info: str = None) -> str:
    """
    Hashes and stores a refresh token.
    
    Args:
        user_id: The user owning the token.
        raw_refresh_token: The actual token string (will be hashed).
        expires_at: Expiration timestamp.
        jti: Optional JWT ID for tracking.
        device_info: Optional metadata about the client.
        
    Returns:
        The database ID of the stored token record.
    """
    token_hash = _hash_token(raw_refresh_token)
    
    async with get_db_connection() as conn:
        async with conn.cursor() as cur:
            await cur.execute(
                """
                INSERT INTO refresh_tokens (user_id, token_hash, expires_at, jti, device_info)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id
                """,
                (user_id, token_hash, expires_at, jti, device_info)
            )
            token_id = (await cur.fetchone())[0]
            return str(token_id)

async def verify_refresh_token(user_id: str, raw_refresh_token: str) -> Optional[Dict[str, Any]]:
    """
    Verifies a refresh token by hashing it and checking the DB.
    Checks for revocation and expiration.
    
    Returns:
        Token metadata dict if valid, None otherwise.
    """
    token_hash = _hash_token(raw_refresh_token)
    
    async with get_db_connection() as conn:
        async with conn.cursor() as cur:
            await cur.execute(
                """
                SELECT id, user_id, expires_at, jti, revoked 
                FROM refresh_tokens 
                WHERE token_hash = %s AND user_id = %s
                """,
                (token_hash, user_id)
            )
            row = await cur.fetchone()
            
            if not row:
                return None
                
            token_data = {
                "id": str(row[0]),
                "user_id": str(row[1]),
                "expires_at": row[2],
                "jti": row[3],
                "revoked": row[4]
            }
            
            # Check validity
            if token_data["revoked"]:
                return None # Or raise specific RevokedError
            
            # Ensure timezone awareness compatibility
            now = datetime.now(token_data["expires_at"].tzinfo)
            if token_data["expires_at"] < now:
                return None # Expired
                
            return token_data

async def revoke_refresh_token_by_id(token_id: str):
    """
    Revokes a specific refresh token by its DB ID.
    """
    async with get_db_connection() as conn:
        async with conn.cursor() as cur:
            await cur.execute(
                "UPDATE refresh_tokens SET revoked = TRUE WHERE id = %s",
                (token_id,)
            )

async def revoke_all_refresh_tokens_for_user(user_id: str):
    """
    Revokes all refresh tokens for a user (e.g. password reset or 'logout all').
    """
    async with get_db_connection() as conn:
        async with conn.cursor() as cur:
            await cur.execute(
                "UPDATE refresh_tokens SET revoked = TRUE WHERE user_id = %s",
                (user_id,)
            )

async def replace_refresh_token(old_token_id: str, new_raw_refresh: str, new_expires: datetime, new_jti: str = None) -> str:
    """
    Atomically rotates a refresh token: revokes the old one and creates a new one.
    This is often done in a single transaction to ensure we don't issue a new one if we can't revoke the old one.
    
    Returns:
        The ID of the new token record.
    """
    new_token_hash = _hash_token(new_raw_refresh)
    
    async with get_db_connection() as conn:
        async with conn.cursor() as cur:
            # 1. Revoke old token
            await cur.execute(
                "UPDATE refresh_tokens SET revoked = TRUE WHERE id = %s RETURNING user_id",
                (old_token_id,)
            )
            row = await cur.fetchone()
            if not row:
                raise ValueError("Old token not found")
            
            user_id = row[0]
            
            # 2. Insert new token
            await cur.execute(
                """
                INSERT INTO refresh_tokens (user_id, token_hash, expires_at, jti)
                VALUES (%s, %s, %s, %s)
                RETURNING id
                """,
                (user_id, new_token_hash, new_expires, new_jti)
            )
            new_id = (await cur.fetchone())[0]
            
            return str(new_id)

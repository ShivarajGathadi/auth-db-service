"""
Configuration settings documentation.

This module documents the expected environment variables.
Actual loading should be done via `os.environ` or a library like `pydantic-settings` in the main application,
but this file serves as the reference for what is needed by the DB layer.
"""

# Expected Environment Variables:
#
# DATABASE_DSN: str
#   Format: postgresql://user:password@host:port/dbname
#   Description: Connection string for the PostgreSQL database.
#
# POOL_MIN_SIZE: int
#   Default: 1
#   Description: Minimum number of connections in the pool.
#
# POOL_MAX_SIZE: int
#   Default: 10
#   Description: Maximum number of connections in the pool.
#
# REFRESH_TOKEN_HASH_SECRET: str
#   Description: Secret key used for HMAC-SHA256 hashing of refresh tokens before storage.
#   Security: Must be kept secret and rotated with care (rotations invalidate all existing tokens unless dual-verification is implemented).

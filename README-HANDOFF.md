# Handoff: Auth DB Service

## Deliverables

- **Database Schema**: `migrations/0001_create_auth_tables.sql` (Tables: `auth_users`, `user_profiles`, `refresh_tokens`).
- **Python Client**: `src/db/repo.py` (Async functions for user/token management).
- **Connection Pooling**: `src/db/pool.py` (Async `psycopg_pool`).

## Scope Boundaries

- **IN SCOPE**: Database schema, connection pooling, CRUD for users/tokens, token hashing (HMAC), atomic rotation.
- **OUT OF SCOPE**: 
    - **API Endpoints**: No FastAPI/Flask code.
    - **JWT Generation**: I store the refresh token hash, but I do not generate the JWTs.
    - **Password Hashing**: I expect `password_hash` to be passed in already hashed (e.g. Argon2).

## Configuration

Set these environment variables:
- `DATABASE_DSN`: Postgres connection string.
- `REFRESH_TOKEN_HASH_SECRET`: Secret for HMAC hashing of refresh tokens.
- `POOL_MIN_SIZE` / `POOL_MAX_SIZE`: Connection pool tuning.

## Usage Example

```python
from src.db.pool import init_db_pool, close_db_pool
from src.db import repo

# 1. Startup
await init_db_pool(dsn)

# 2. Create User
user_id = await repo.create_user_with_profile(
    username="alice", 
    password_hash="argon2$...", 
    profile_dict={"full_name": "Alice Wonderland"}
)

# 3. Store Token
token_id = await repo.store_refresh_token(
    user_id=user_id, 
    raw_refresh_token="raw_token_string", 
    expires_at=future_date
)

# 4. Verify Token
data = await repo.verify_refresh_token(user_id, "raw_token_string")
if data:
    print("Valid!")

# 5. Shutdown
await close_db_pool()
```

## Testing

Run `pytest` in the root directory.
Ensure you have a test database available and `DATABASE_DSN` set (or rely on `conftest.py` defaults if configured).

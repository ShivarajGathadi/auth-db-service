# Token Security Strategy

## Refresh Tokens

We do not store raw refresh tokens in the database. Instead, we store a hash of the token.

### Hashing Scheme

- **Algorithm**: HMAC-SHA256.
- **Secret**: `REFRESH_TOKEN_HASH_SECRET` (env var).
- **Storage**: The `refresh_tokens` table stores `token_hash`.

**Why HMAC?**
Using a secret key (HMAC) prevents an attacker with read-only database access from generating valid token hashes or brute-forcing the original tokens easily, adding a layer of defense in depth.

### Token Rotation & JTI

- **JTI (JWT ID)**: A unique identifier for the token. Useful for tracking token families.
- **Rotation**: When a refresh token is used to get a new access token, we also issue a *new* refresh token and revoke the *old* one.
- **Atomicity**: The rotation operation (`replace_refresh_token`) is performed in a single database transaction to ensure we don't end up with two valid tokens or zero valid tokens in case of errors.

### Verification Flow

1. Client presents `raw_refresh_token`.
2. Server computes `HMAC-SHA256(raw_refresh_token, secret)`.
3. DB lookup: `SELECT * FROM refresh_tokens WHERE token_hash = computed_hash`.
4. Checks:
   - `revoked` must be `FALSE`.
   - `expires_at` must be in the future.

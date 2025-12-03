-- 0001_create_auth_tables.sql

-- Table: auth_users
-- Core identity table. Stores authentication credentials and status.
CREATE TABLE IF NOT EXISTS auth_users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(255) UNIQUE NOT NULL, -- Unique identifier for login (e.g., email or handle)
    password_hash VARCHAR(255) NOT NULL,   -- Argon2/Bcrypt hash (managed by app layer)
    is_active BOOLEAN DEFAULT TRUE,        -- Soft deletion/ban flag
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Table: user_profiles
-- Extended user information. Separated to keep auth_users lightweight.
CREATE TABLE IF NOT EXISTS user_profiles (
    user_id UUID PRIMARY KEY REFERENCES auth_users(id) ON DELETE CASCADE, -- 1:1 relationship, deletes with user
    full_name VARCHAR(255),
    avatar_url TEXT,
    preferences JSONB DEFAULT '{}'::jsonb, -- Flexible storage for UI preferences
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Table: refresh_tokens
-- Long-lived tokens for obtaining new access tokens. Stored as hashes.
CREATE TABLE IF NOT EXISTS refresh_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES auth_users(id) ON DELETE CASCADE,
    token_hash VARCHAR(255) NOT NULL,      -- HMAC-SHA256 hash of the raw token
    jti VARCHAR(255),                      -- JWT ID or unique identifier for the token family
    device_info TEXT,                      -- User-Agent or device name for UI display
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    revoked BOOLEAN DEFAULT FALSE          -- Manual revocation flag
);

-- Indexes for performance
CREATE INDEX idx_auth_users_username ON auth_users(username);
CREATE INDEX idx_refresh_tokens_user_id ON refresh_tokens(user_id);
CREATE INDEX idx_refresh_tokens_token_hash ON refresh_tokens(token_hash);
CREATE INDEX idx_refresh_tokens_jti ON refresh_tokens(jti);

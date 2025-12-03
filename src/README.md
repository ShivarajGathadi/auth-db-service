# Auth DB Service

This module handles the database interactions for the Authentication service.

## Structure

- `migrations/`: SQL files for schema changes.
- `src/config/`: Configuration references.
- `src/db/`: Database connection pool and repository functions.
- `src/security/`: Security documentation and logic (e.g. token hashing strategies).
- `src/tests/`: Pytest suite.

## Usage

1. Set `DATABASE_URL` environment variable.
2. Call `src.db.pool.init_db_pool()` at application startup.
3. Use functions in `src.db.repo` for data access.
4. Call `src.db.pool.close_db_pool()` at shutdown.

## QA Checklist

- [ ] Migrations run successfully against a fresh DB.
- [ ] All tests pass with `pytest`.
- [ ] Connection pool handles load/concurrency correctly.

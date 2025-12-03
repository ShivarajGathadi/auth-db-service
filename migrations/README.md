# Migrations

This directory contains SQL migration files.

## How to run

You can use a tool like `psql` or a migration runner (e.g., `yoyo-migrations`, `alembic` if using SQLAlchemy, or just a shell script).

Example using psql:

```bash
psql "$DATABASE_URL" -f 0001_create_auth_tables.sql
```

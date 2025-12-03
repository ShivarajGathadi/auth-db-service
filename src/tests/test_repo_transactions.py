import pytest
from src.db import repo
from src.db.pool import get_db_connection

@pytest.mark.asyncio
async def test_transaction_rollback_on_error():
    """
    Test that if profile creation fails, user creation is rolled back.
    """
    # This test requires modifying the repo to support failure injection or 
    # creating a situation where the second insert fails (e.g. constraint violation).
    # For this skeleton, we'll just document the intent.
    pass

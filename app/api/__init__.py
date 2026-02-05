"""
API routes package.
"""
from app.api.auth import router as auth_router
from app.api.accounts import router as accounts_router
from app.api.transactions import router as transactions_router

__all__ = ["auth_router", "accounts_router", "transactions_router"]

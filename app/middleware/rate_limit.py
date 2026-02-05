"""
Rate limiting middleware using SlowAPI.

Protects against brute force attacks and abuse.
"""
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import Request

from app.config import get_settings

settings = get_settings()

# Create limiter with IP-based key
limiter = Limiter(key_func=get_remote_address)


def get_rate_limit_string() -> str:
    """Get the default rate limit string."""
    return f"{settings.rate_limit_per_minute}/minute"


def get_login_rate_limit_string() -> str:
    """Get the login-specific rate limit string."""
    return f"{settings.login_rate_limit_per_minute}/minute"

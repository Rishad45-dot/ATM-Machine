"""
JWT (JSON Web Token) utilities for authentication.

Implements access + refresh token pattern:
- Access tokens: Short-lived (30 min), used for API requests
- Refresh tokens: Long-lived (7 days), used to get new access tokens
"""
from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt

from app.config import get_settings

settings = get_settings()


class TokenError(Exception):
    """Raised when token validation fails."""
    pass


def create_access_token(
    data: dict,
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create a short-lived access token.
    
    Args:
        data: Payload data to encode (typically {"sub": user_id})
        expires_delta: Optional custom expiration time
        
    Returns:
        Encoded JWT string
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.access_token_expire_minutes
        )
    
    to_encode.update({
        "exp": expire,
        "type": "access",
        "iat": datetime.utcnow(),
    })
    
    return jwt.encode(
        to_encode,
        settings.secret_key,
        algorithm=settings.algorithm
    )


def create_refresh_token(data: dict) -> str:
    """
    Create a long-lived refresh token.
    
    Refresh tokens are used to obtain new access tokens without
    requiring the user to re-authenticate.
    
    Args:
        data: Payload data to encode
        
    Returns:
        Encoded JWT string
    """
    to_encode = data.copy()
    
    expire = datetime.utcnow() + timedelta(days=settings.refresh_token_expire_days)
    
    to_encode.update({
        "exp": expire,
        "type": "refresh",
        "iat": datetime.utcnow(),
    })
    
    return jwt.encode(
        to_encode,
        settings.secret_key,
        algorithm=settings.algorithm
    )


def decode_token(token: str, expected_type: str = "access") -> dict:
    """
    Decode and validate a JWT token.
    
    Args:
        token: The JWT string to decode
        expected_type: Expected token type ("access" or "refresh")
        
    Returns:
        Decoded payload dictionary
        
    Raises:
        TokenError: If token is invalid, expired, or wrong type
    """
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm]
        )
        
        # Verify token type
        token_type = payload.get("type")
        if token_type != expected_type:
            raise TokenError(f"Invalid token type. Expected {expected_type}")
        
        # Verify subject exists
        if payload.get("sub") is None:
            raise TokenError("Token missing subject claim")
        
        return payload
        
    except JWTError as e:
        raise TokenError(f"Token validation failed: {str(e)}")

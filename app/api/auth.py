"""
Authentication API endpoints.

Handles login, token refresh, and logout with security features:
- Rate limiting on login attempts
- Account lockout after failed attempts
- JWT access/refresh token pattern
"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, LoginResponse, RefreshRequest, TokenResponse, LogoutResponse
from app.security.hashing import verify_pin
from app.security.jwt import create_access_token, create_refresh_token, decode_token, TokenError
from app.config import get_settings

router = APIRouter(prefix="/auth", tags=["Authentication"])
settings = get_settings()


@router.post(
    "/login",
    response_model=LoginResponse,
    summary="Authenticate with card and PIN",
    responses={
        401: {"description": "Invalid credentials"},
        403: {"description": "Account locked"},
        429: {"description": "Too many attempts"},
    },
)
async def login(
    request: LoginRequest,
    db: Session = Depends(get_db),
):
    """
    Authenticate using card number and PIN.
    
    Returns access and refresh tokens on success.
    
    **Security Features:**
    - Account locks after 3 failed attempts for 15 minutes
    - PINs are verified against bcrypt hashes
    - Rate limited to 5 attempts per minute (via middleware)
    """
    # Find user by card number
    user = db.query(User).filter(User.card_number == request.card_number).first()
    
    if user is None:
        # Use same error message to prevent user enumeration
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid card number or PIN",
        )
    
    # Check if account is locked
    if user.is_locked():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is locked due to too many failed attempts. Try again later.",
        )
    
    # Check if account is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated. Please contact support.",
        )
    
    # Verify PIN
    if not verify_pin(request.pin, user.hashed_pin):
        # Increment failed attempts
        user.increment_failed_attempts(
            max_attempts=settings.max_login_attempts,
            lockout_minutes=settings.lockout_duration_minutes,
        )
        db.commit()
        
        remaining = settings.max_login_attempts - user.failed_attempts
        if remaining > 0:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Invalid card number or PIN. {remaining} attempts remaining.",
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account locked due to too many failed attempts.",
            )
    
    # Successful login - reset failed attempts
    user.reset_failed_attempts()
    db.commit()
    
    # Generate tokens
    token_data = {"sub": str(user.id)}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    
    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        message="Login successful",
    )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh access token",
    responses={
        401: {"description": "Invalid refresh token"},
    },
)
async def refresh_token(
    request: RefreshRequest,
    db: Session = Depends(get_db),
):
    """
    Get a new access token using a valid refresh token.
    
    Use this when your access token expires to avoid re-authentication.
    """
    try:
        payload = decode_token(request.refresh_token, expected_type="refresh")
        user_id = payload.get("sub")
    except TokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )
    
    # Verify user still exists and is active
    user = db.query(User).filter(User.id == int(user_id)).first()
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )
    
    # Generate new tokens
    token_data = {"sub": str(user.id)}
    access_token = create_access_token(token_data)
    new_refresh_token = create_refresh_token(token_data)
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token,
    )


@router.post(
    "/logout",
    response_model=LogoutResponse,
    summary="Logout (client-side)",
)
async def logout():
    """
    Logout endpoint.
    
    Note: With stateless JWT, logout is handled client-side by 
    discarding tokens. This endpoint exists for API completeness
    and could be extended for token blacklisting if needed.
    """
    return LogoutResponse(message="Logged out successfully. Please discard your tokens.")

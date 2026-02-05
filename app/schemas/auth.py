"""
Authentication-related Pydantic schemas.

These schemas handle request/response validation for auth endpoints.
"""
from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    """Request body for user login."""
    card_number: str = Field(
        ...,
        min_length=16,
        max_length=16,
        pattern=r"^\d{16}$",
        description="16-digit card number",
        examples=["1234567890123456"],
    )
    pin: str = Field(
        ...,
        min_length=4,
        max_length=6,
        pattern=r"^\d{4,6}$",
        description="4-6 digit PIN",
        examples=["1234"],
    )


class TokenResponse(BaseModel):
    """Response containing JWT tokens."""
    access_token: str = Field(..., description="Short-lived access token")
    refresh_token: str = Field(..., description="Long-lived refresh token")
    token_type: str = Field(default="bearer", description="Token type")


class LoginResponse(TokenResponse):
    """Response for successful login."""
    message: str = Field(default="Login successful")


class RefreshRequest(BaseModel):
    """Request body for token refresh."""
    refresh_token: str = Field(..., description="Valid refresh token")


class LogoutResponse(BaseModel):
    """Response for logout."""
    message: str = Field(default="Logged out successfully")

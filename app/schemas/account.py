"""
Account-related Pydantic schemas.
"""
from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, Field


class AccountResponse(BaseModel):
    """Response containing account details."""
    id: int
    account_number: str
    account_type: str
    balance: Decimal = Field(..., decimal_places=2)
    daily_limit: Decimal = Field(..., decimal_places=2)
    daily_remaining: Decimal = Field(..., decimal_places=2, description="Remaining daily withdrawal limit")
    created_at: datetime
    
    class Config:
        from_attributes = True


class BalanceResponse(BaseModel):
    """Response for balance inquiry."""
    account_number: str
    balance: Decimal = Field(..., decimal_places=2)
    available_withdrawal: Decimal = Field(..., decimal_places=2, description="Amount available for withdrawal today")
    as_of: datetime = Field(default_factory=datetime.utcnow)

"""
Transaction-related Pydantic schemas.
"""
from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator


class WithdrawRequest(BaseModel):
    """Request body for withdrawal."""
    account_id: int = Field(..., gt=0, description="Account ID to withdraw from")
    amount: Decimal = Field(
        ...,
        gt=0,
        decimal_places=2,
        description="Amount to withdraw",
        examples=[100.00],
    )
    
    @field_validator("amount")
    @classmethod
    def validate_amount(cls, v: Decimal) -> Decimal:
        if v <= 0:
            raise ValueError("Amount must be positive")
        if v > 10000:
            raise ValueError("Maximum single withdrawal is $10,000")
        return v


class DepositRequest(BaseModel):
    """Request body for deposit."""
    account_id: int = Field(..., gt=0, description="Account ID to deposit to")
    amount: Decimal = Field(
        ...,
        gt=0,
        decimal_places=2,
        description="Amount to deposit",
        examples=[500.00],
    )
    
    @field_validator("amount")
    @classmethod
    def validate_amount(cls, v: Decimal) -> Decimal:
        if v <= 0:
            raise ValueError("Amount must be positive")
        if v > 50000:
            raise ValueError("Maximum single deposit is $50,000")
        return v


class TransactionResponse(BaseModel):
    """Response for a completed transaction."""
    reference_id: str = Field(..., description="Unique transaction reference")
    transaction_type: str
    amount: Decimal = Field(..., decimal_places=2)
    balance_before: Decimal = Field(..., decimal_places=2)
    balance_after: Decimal = Field(..., decimal_places=2)
    status: str
    created_at: datetime
    message: str = Field(default="Transaction completed successfully")
    
    class Config:
        from_attributes = True


class TransactionHistoryItem(BaseModel):
    """Single transaction in history."""
    reference_id: str
    transaction_type: str
    amount: Decimal
    balance_after: Decimal
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class TransactionHistoryResponse(BaseModel):
    """Response for transaction history."""
    account_number: str
    transactions: List[TransactionHistoryItem]
    total_count: int
    page: int = 1
    page_size: int = 20

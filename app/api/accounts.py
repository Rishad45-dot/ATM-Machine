"""
Account management API endpoints.
"""
from datetime import datetime
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.user import User
from app.models.account import Account
from app.schemas.account import AccountResponse, BalanceResponse
from app.security.dependencies import get_current_user

router = APIRouter(prefix="/accounts", tags=["Accounts"])


@router.get(
    "/me",
    response_model=List[AccountResponse],
    summary="Get current user's accounts",
)
async def get_my_accounts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Retrieve all accounts belonging to the authenticated user.
    """
    accounts = db.query(Account).filter(Account.user_id == current_user.id).all()
    
    result = []
    for account in accounts:
        account.check_daily_limit_reset()
        daily_remaining = account.daily_limit - account.daily_withdrawn
        
        result.append(AccountResponse(
            id=account.id,
            account_number=account.account_number,
            account_type=account.account_type.value,
            balance=account.balance,
            daily_limit=account.daily_limit,
            daily_remaining=daily_remaining,
            created_at=account.created_at,
        ))
    
    return result


@router.get(
    "/{account_id}/balance",
    response_model=BalanceResponse,
    summary="Check account balance",
    responses={
        404: {"description": "Account not found"},
        403: {"description": "Access denied"},
    },
)
async def get_balance(
    account_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get the current balance and available withdrawal amount for an account.
    
    Only accessible by the account owner.
    """
    account = db.query(Account).filter(Account.id == account_id).first()
    
    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found",
        )
    
    # Verify ownership
    if account.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this account",
        )
    
    # Calculate available withdrawal
    account.check_daily_limit_reset()
    daily_remaining = account.daily_limit - account.daily_withdrawn
    available = min(account.balance, daily_remaining)
    
    return BalanceResponse(
        account_number=account.account_number,
        balance=account.balance,
        available_withdrawal=available,
        as_of=datetime.utcnow(),
    )

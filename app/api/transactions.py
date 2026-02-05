"""
Transaction API endpoints.

Handles withdrawals, deposits, and transaction history.
"""
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, status, Request, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.models.user import User
from app.models.account import Account
from app.models.transaction import Transaction, TransactionType, TransactionStatus
from app.schemas.transaction import (
    WithdrawRequest,
    DepositRequest,
    TransactionResponse,
    TransactionHistoryResponse,
    TransactionHistoryItem,
)
from app.security.dependencies import get_current_user

router = APIRouter(prefix="/transactions", tags=["Transactions"])


def get_client_ip(request: Request) -> str:
    """Extract client IP for audit logging."""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def verify_account_ownership(
    account: Optional[Account],
    user_id: int,
) -> Account:
    """Verify account exists and belongs to user."""
    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found",
        )
    
    if account.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this account",
        )
    
    return account


@router.post(
    "/withdraw",
    response_model=TransactionResponse,
    summary="Withdraw funds",
    responses={
        400: {"description": "Insufficient funds or limit exceeded"},
        403: {"description": "Access denied"},
        404: {"description": "Account not found"},
    },
)
async def withdraw(
    request_data: WithdrawRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Withdraw funds from an account.
    
    **Business Rules:**
    - Must have sufficient balance
    - Cannot exceed daily withdrawal limit
    - Maximum single withdrawal: $10,000
    """
    # Get and verify account
    account = db.query(Account).filter(Account.id == request_data.account_id).first()
    account = verify_account_ownership(account, current_user.id)
    
    # Check if withdrawal is allowed
    can_withdraw, error_message = account.can_withdraw(request_data.amount)
    if not can_withdraw:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_message,
        )
    
    # Create transaction record
    balance_before = account.balance
    reference_id = Transaction.generate_reference_id()
    
    # Perform withdrawal
    success = account.withdraw(request_data.amount)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Withdrawal failed",
        )
    
    # Record transaction
    transaction = Transaction(
        account_id=account.id,
        reference_id=reference_id,
        transaction_type=TransactionType.WITHDRAWAL,
        amount=request_data.amount,
        balance_before=balance_before,
        balance_after=account.balance,
        status=TransactionStatus.COMPLETED,
        ip_address=get_client_ip(request),
    )
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    
    return TransactionResponse(
        reference_id=transaction.reference_id,
        transaction_type=transaction.transaction_type.value,
        amount=transaction.amount,
        balance_before=transaction.balance_before,
        balance_after=transaction.balance_after,
        status=transaction.status.value,
        created_at=transaction.created_at,
        message=f"Successfully withdrew ${request_data.amount:.2f}",
    )


@router.post(
    "/deposit",
    response_model=TransactionResponse,
    summary="Deposit funds",
    responses={
        400: {"description": "Invalid amount"},
        403: {"description": "Access denied"},
        404: {"description": "Account not found"},
    },
)
async def deposit(
    request_data: DepositRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Deposit funds into an account.
    
    **Business Rules:**
    - Amount must be positive
    - Maximum single deposit: $50,000
    """
    # Get and verify account
    account = db.query(Account).filter(Account.id == request_data.account_id).first()
    account = verify_account_ownership(account, current_user.id)
    
    # Create transaction record
    balance_before = account.balance
    reference_id = Transaction.generate_reference_id()
    
    # Perform deposit
    success = account.deposit(request_data.amount)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Deposit failed. Amount must be positive.",
        )
    
    # Record transaction
    transaction = Transaction(
        account_id=account.id,
        reference_id=reference_id,
        transaction_type=TransactionType.DEPOSIT,
        amount=request_data.amount,
        balance_before=balance_before,
        balance_after=account.balance,
        status=TransactionStatus.COMPLETED,
        ip_address=get_client_ip(request),
    )
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    
    return TransactionResponse(
        reference_id=transaction.reference_id,
        transaction_type=transaction.transaction_type.value,
        amount=transaction.amount,
        balance_before=transaction.balance_before,
        balance_after=transaction.balance_after,
        status=transaction.status.value,
        created_at=transaction.created_at,
        message=f"Successfully deposited ${request_data.amount:.2f}",
    )


@router.get(
    "/history",
    response_model=TransactionHistoryResponse,
    summary="Get transaction history",
    responses={
        403: {"description": "Access denied"},
        404: {"description": "Account not found"},
    },
)
async def get_transaction_history(
    account_id: int = Query(..., gt=0, description="Account ID"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get paginated transaction history for an account.
    
    Returns transactions in reverse chronological order (newest first).
    """
    # Get and verify account
    account = db.query(Account).filter(Account.id == account_id).first()
    account = verify_account_ownership(account, current_user.id)
    
    # Count total transactions
    total_count = db.query(Transaction).filter(
        Transaction.account_id == account_id
    ).count()
    
    # Get paginated transactions
    offset = (page - 1) * page_size
    transactions = (
        db.query(Transaction)
        .filter(Transaction.account_id == account_id)
        .order_by(Transaction.created_at.desc())
        .offset(offset)
        .limit(page_size)
        .all()
    )
    
    # Convert to response format
    items = [
        TransactionHistoryItem(
            reference_id=t.reference_id,
            transaction_type=t.transaction_type.value,
            amount=t.amount,
            balance_after=t.balance_after,
            status=t.status.value,
            created_at=t.created_at,
        )
        for t in transactions
    ]
    
    return TransactionHistoryResponse(
        account_number=account.account_number,
        transactions=items,
        total_count=total_count,
        page=page,
        page_size=page_size,
    )

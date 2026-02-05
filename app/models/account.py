"""
Account model representing bank accounts.
Supports multiple account types with balance and daily limits.
"""
from datetime import datetime
from decimal import Decimal
from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
import enum

from app.database import Base


class AccountType(enum.Enum):
    """Types of bank accounts."""
    CHECKING = "checking"
    SAVINGS = "savings"


class Account(Base):
    """
    Bank account model.
    
    Attributes:
        user_id: Foreign key to the account owner
        account_number: Unique account identifier
        account_type: Type of account (checking/savings)
        balance: Current account balance (using Decimal for precision)
        daily_limit: Maximum daily withdrawal amount
        daily_withdrawn: Amount withdrawn today (resets daily)
        last_transaction_date: Date of last transaction (for daily limit reset)
    """
    __tablename__ = "accounts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    account_number = Column(String(20), unique=True, index=True, nullable=False)
    account_type = Column(Enum(AccountType), default=AccountType.CHECKING, nullable=False)
    balance = Column(Numeric(precision=12, scale=2), default=0.00, nullable=False)
    daily_limit = Column(Numeric(precision=10, scale=2), default=1000.00, nullable=False)
    daily_withdrawn = Column(Numeric(precision=10, scale=2), default=0.00, nullable=False)
    last_transaction_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="accounts")
    transactions = relationship("Transaction", back_populates="account", lazy="selectin")
    
    def check_daily_limit_reset(self):
        """Reset daily withdrawn amount if it's a new day."""
        today = datetime.utcnow().date()
        if self.last_transaction_date is None or self.last_transaction_date.date() < today:
            self.daily_withdrawn = Decimal("0.00")
    
    def can_withdraw(self, amount: Decimal) -> tuple[bool, str]:
        """
        Check if withdrawal is allowed.
        
        Returns:
            Tuple of (is_allowed, error_message)
        """
        self.check_daily_limit_reset()
        
        if amount <= 0:
            return False, "Amount must be positive"
        
        if amount > self.balance:
            return False, "Insufficient funds"
        
        if self.daily_withdrawn + amount > self.daily_limit:
            remaining = self.daily_limit - self.daily_withdrawn
            return False, f"Daily limit exceeded. Remaining: ${remaining:.2f}"
        
        return True, ""
    
    def withdraw(self, amount: Decimal) -> bool:
        """
        Perform withdrawal if allowed.
        
        Returns:
            True if successful, False otherwise
        """
        can_withdraw, _ = self.can_withdraw(amount)
        if not can_withdraw:
            return False
        
        self.balance -= amount
        self.daily_withdrawn += amount
        self.last_transaction_date = datetime.utcnow()
        return True
    
    def deposit(self, amount: Decimal) -> bool:
        """
        Deposit funds into account.
        
        Returns:
            True if successful, False otherwise
        """
        if amount <= 0:
            return False
        
        self.balance += amount
        self.last_transaction_date = datetime.utcnow()
        return True

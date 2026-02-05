"""
Transaction model for recording all account transactions.
Provides complete audit trail for compliance and debugging.
"""
from datetime import datetime
from decimal import Decimal
from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey, Enum, Text
from sqlalchemy.orm import relationship
import enum
import uuid

from app.database import Base


class TransactionType(enum.Enum):
    """Types of transactions."""
    WITHDRAWAL = "withdrawal"
    DEPOSIT = "deposit"
    TRANSFER = "transfer"


class TransactionStatus(enum.Enum):
    """Transaction processing status."""
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Transaction(Base):
    """
    Transaction record for audit trail.
    
    Attributes:
        account_id: The account involved in the transaction
        reference_id: Unique transaction reference (for idempotency)
        transaction_type: Type of transaction
        amount: Transaction amount
        balance_before: Account balance before transaction
        balance_after: Account balance after transaction
        status: Current status of the transaction
        description: Optional description or notes
        ip_address: IP address of the request (for security audit)
    """
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)
    reference_id = Column(String(36), unique=True, index=True, nullable=False)
    transaction_type = Column(Enum(TransactionType), nullable=False)
    amount = Column(Numeric(precision=12, scale=2), nullable=False)
    balance_before = Column(Numeric(precision=12, scale=2), nullable=False)
    balance_after = Column(Numeric(precision=12, scale=2), nullable=False)
    status = Column(Enum(TransactionStatus), default=TransactionStatus.PENDING, nullable=False)
    description = Column(Text, nullable=True)
    ip_address = Column(String(45), nullable=True)  # Supports IPv6
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Relationships
    account = relationship("Account", back_populates="transactions")
    
    @classmethod
    def generate_reference_id(cls) -> str:
        """Generate unique transaction reference ID."""
        return str(uuid.uuid4())

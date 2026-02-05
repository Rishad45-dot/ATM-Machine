"""
User model representing ATM card holders.
Includes security features like failed attempt tracking and account lockout.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    """
    User/Cardholder model with security features.
    
    Attributes:
        card_number: Unique card identifier (like a debit card number)
        hashed_pin: bcrypt-hashed PIN (never store plaintext!)
        is_active: Whether the user account is active
        failed_attempts: Count of consecutive failed login attempts
        locked_until: Timestamp when lockout expires (None if not locked)
    """
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    card_number = Column(String(16), unique=True, index=True, nullable=False)
    hashed_pin = Column(String(128), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    failed_attempts = Column(Integer, default=0, nullable=False)
    locked_until = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    accounts = relationship("Account", back_populates="user", lazy="selectin")
    
    def is_locked(self) -> bool:
        """Check if user account is currently locked."""
        if self.locked_until is None:
            return False
        return datetime.utcnow() < self.locked_until
    
    def reset_failed_attempts(self):
        """Reset failed attempts counter after successful login."""
        self.failed_attempts = 0
        self.locked_until = None
    
    def increment_failed_attempts(self, max_attempts: int, lockout_minutes: int):
        """
        Increment failed attempts and lock account if threshold reached.
        
        Args:
            max_attempts: Maximum allowed failed attempts
            lockout_minutes: Duration of lockout in minutes
        """
        from datetime import timedelta
        self.failed_attempts += 1
        if self.failed_attempts >= max_attempts:
            self.locked_until = datetime.utcnow() + timedelta(minutes=lockout_minutes)

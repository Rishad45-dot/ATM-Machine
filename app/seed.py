"""
Seed script to create test data for development.

Run this script to populate the database with sample users and accounts.
Usage: python -m app.seed
"""
from app.database import SessionLocal, init_db
from app.models.user import User
from app.models.account import Account, AccountType
from app.security.hashing import hash_pin


def seed_database():
    """Create sample data for development and testing."""
    
    # Initialize database
    init_db()
    
    db = SessionLocal()
    
    try:
        # Check if data already exists
        existing_user = db.query(User).first()
        if existing_user:
            print("Database already seeded. Skipping...")
            return
        
        # Create test user 1
        user1 = User(
            card_number="1234567890123456",
            hashed_pin=hash_pin("1234"),  # PIN: 1234
            is_active=True,
        )
        db.add(user1)
        db.flush()  # Get the user ID
        
        # Create accounts for user 1
        checking1 = Account(
            user_id=user1.id,
            account_number="CHK-0001-0001",
            account_type=AccountType.CHECKING,
            balance=5000.00,
            daily_limit=1000.00,
        )
        savings1 = Account(
            user_id=user1.id,
            account_number="SAV-0001-0001",
            account_type=AccountType.SAVINGS,
            balance=10000.00,
            daily_limit=500.00,
        )
        db.add_all([checking1, savings1])
        
        # Create test user 2
        user2 = User(
            card_number="9876543210987654",
            hashed_pin=hash_pin("5678"),  # PIN: 5678
            is_active=True,
        )
        db.add(user2)
        db.flush()
        
        # Create account for user 2
        checking2 = Account(
            user_id=user2.id,
            account_number="CHK-0002-0001",
            account_type=AccountType.CHECKING,
            balance=2500.00,
            daily_limit=1000.00,
        )
        db.add(checking2)
        
        db.commit()
        
        print("=" * 50)
        print("DATABASE SEEDED SUCCESSFULLY!")
        print("=" * 50)
        print("\nTest Users:")
        print("-" * 50)
        print("User 1:")
        print(f"  Card Number: 1234567890123456")
        print(f"  PIN: 1234")
        print(f"  Accounts: CHK-0001-0001 ($5,000), SAV-0001-0001 ($10,000)")
        print()
        print("User 2:")
        print(f"  Card Number: 9876543210987654")
        print(f"  PIN: 5678")
        print(f"  Accounts: CHK-0002-0001 ($2,500)")
        print("-" * 50)
        
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()

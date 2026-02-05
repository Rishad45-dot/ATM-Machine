"""
Password/PIN hashing utilities using bcrypt.

bcrypt is the industry standard for password hashing because:
1. It's slow by design (prevents brute force attacks)
2. Automatically handles salting
3. Configurable work factor (rounds) for future-proofing
"""
import bcrypt

from app.config import get_settings

settings = get_settings()


def hash_pin(pin: str) -> str:
    """
    Hash a PIN using bcrypt.
    
    Args:
        pin: The plaintext PIN to hash
        
    Returns:
        The bcrypt hash of the PIN
        
    Example:
        >>> hashed = hash_pin("1234")
        >>> hashed.startswith("$2b$")
        True
    """
    # Convert PIN to bytes and generate salt with configured rounds
    pin_bytes = pin.encode('utf-8')
    salt = bcrypt.gensalt(rounds=settings.bcrypt_rounds)
    hashed = bcrypt.hashpw(pin_bytes, salt)
    return hashed.decode('utf-8')


def verify_pin(plain_pin: str, hashed_pin: str) -> bool:
    """
    Verify a PIN against its hash.
    
    This function is timing-safe to prevent timing attacks.
    
    Args:
        plain_pin: The plaintext PIN to verify
        hashed_pin: The bcrypt hash to verify against
        
    Returns:
        True if the PIN matches, False otherwise
        
    Example:
        >>> hashed = hash_pin("1234")
        >>> verify_pin("1234", hashed)
        True
        >>> verify_pin("wrong", hashed)
        False
    """
    try:
        plain_bytes = plain_pin.encode('utf-8')
        hashed_bytes = hashed_pin.encode('utf-8')
        return bcrypt.checkpw(plain_bytes, hashed_bytes)
    except Exception:
        return False

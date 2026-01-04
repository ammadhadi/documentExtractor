"""
Authentication and JWT token management.
"""
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import HTTPException, status
from config import settings
import logging

logger = logging.getLogger(__name__)

# Password hashing context
# Using bcrypt with proper configuration for compatibility
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12
)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    # Ensure password is not None and is a string
    if not plain_password or not isinstance(plain_password, str):
        return False
    
    if not hashed_password or not isinstance(hashed_password, str):
        return False
    
    # Bcrypt has a 72-byte limit, truncate if necessary
    password_bytes = plain_password.encode('utf-8')
    if len(password_bytes) > 72:
        password_bytes = password_bytes[:72]
    
    # Try direct bcrypt first (more reliable)
    try:
        import bcrypt
        hash_bytes = hashed_password.encode('utf-8')
        return bcrypt.checkpw(password_bytes, hash_bytes)
    except Exception as bcrypt_error:
        logger.warning(f"Direct bcrypt verification failed: {str(bcrypt_error)}, trying passlib")
        # Fallback to passlib
        try:
            return pwd_context.verify(plain_password, hashed_password)
        except Exception as passlib_error:
            logger.error(f"Password verification error (passlib): {str(passlib_error)}")
            return False


def get_password_hash(password: str) -> str:
    """Hash a password."""
    try:
        # Ensure password is a string and handle length limit
        if not isinstance(password, str):
            password = str(password)
        
        # Bcrypt has a 72-byte limit, truncate if necessary
        password_bytes = password.encode('utf-8')
        if len(password_bytes) > 72:
            password = password_bytes[:72].decode('utf-8', errors='ignore')
            logger.warning("Password truncated to 72 bytes for bcrypt compatibility")
        
        return pwd_context.hash(password)
    except Exception as e:
        logger.error(f"Password hashing with passlib failed: {str(e)}, using fallback")
        # Fallback: try with explicit bcrypt
        try:
            import bcrypt
            password_bytes = password.encode('utf-8')
            if len(password_bytes) > 72:
                password_bytes = password_bytes[:72]
            salt = bcrypt.gensalt(rounds=12)
            hashed = bcrypt.hashpw(password_bytes, salt)
            return hashed.decode('utf-8')
        except Exception as fallback_error:
            logger.error(f"Fallback password hashing also failed: {str(fallback_error)}")
            raise


def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.jwt_expiration_minutes)
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow()
    })
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm
    )
    
    return encoded_jwt


def decode_token(token: str) -> Dict[str, Any]:
    """Decode and validate a JWT token."""
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm]
        )
        return payload
    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )


def verify_token(token: str) -> Dict[str, Any]:
    """Verify token and return payload if valid."""
    return decode_token(token)


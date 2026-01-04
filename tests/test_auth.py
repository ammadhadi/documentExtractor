"""
Unit tests for authentication module.

This module contains comprehensive tests for:
- Password hashing and verification
- JWT token creation and validation
- Token decoding

Test Coverage:
    - test_get_password_hash: Tests password hashing
    - test_verify_password_correct: Tests correct password verification
    - test_verify_password_incorrect: Tests incorrect password verification
    - test_verify_password_empty: Tests empty password handling
    - test_create_access_token: Tests JWT token creation
    - test_create_access_token_with_expiry: Tests token with custom expiry
    - test_decode_token_valid: Tests valid token decoding
    - test_decode_token_invalid: Tests invalid token handling
    - test_decode_token_expired: Tests expired token handling
    - test_verify_token: Tests token verification
"""
import pytest
from datetime import timedelta, datetime
from jose import jwt
from auth import (
    get_password_hash,
    verify_password,
    create_access_token,
    decode_token,
    verify_token
)
from config import settings


class TestPasswordHashing:
    """Test suite for password hashing functions."""
    
    def test_get_password_hash(self):
        """Test that password hash is generated correctly."""
        password = "testpassword123"
        hash_result = get_password_hash(password)
        
        assert hash_result is not None
        assert isinstance(hash_result, str)
        assert len(hash_result) > 0
        assert hash_result != password
        assert hash_result.startswith("$2b$")  # bcrypt hash format
    
    def test_get_password_hash_different_passwords(self):
        """Test that different passwords produce different hashes."""
        hash1 = get_password_hash("password1")
        hash2 = get_password_hash("password2")
        
        assert hash1 != hash2
    
    def test_get_password_hash_same_password_different_hash(self):
        """Test that same password produces different hashes (salt)."""
        hash1 = get_password_hash("password")
        hash2 = get_password_hash("password")
        
        # Hashes should be different due to salt
        assert hash1 != hash2
    
    def test_verify_password_correct(self):
        """Test verification of correct password."""
        password = "testpassword"
        hash_result = get_password_hash(password)
        
        assert verify_password(password, hash_result) is True
    
    def test_verify_password_incorrect(self):
        """Test verification of incorrect password."""
        password = "testpassword"
        wrong_password = "wrongpassword"
        hash_result = get_password_hash(password)
        
        assert verify_password(wrong_password, hash_result) is False
    
    def test_verify_password_empty(self):
        """Test verification with empty password."""
        password = "testpassword"
        hash_result = get_password_hash(password)
        
        assert verify_password("", hash_result) is False
    
    def test_verify_password_none(self):
        """Test verification with None password."""
        password = "testpassword"
        hash_result = get_password_hash(password)
        
        assert verify_password(None, hash_result) is False
    
    def test_verify_password_long_password(self):
        """Test verification with very long password."""
        long_password = "a" * 100
        hash_result = get_password_hash(long_password[:72])  # bcrypt limit
        
        # Should handle long passwords (truncated to 72 bytes)
        result = verify_password(long_password, hash_result)
        assert isinstance(result, bool)


class TestJWTTokens:
    """Test suite for JWT token functions."""
    
    def test_create_access_token(self):
        """Test JWT token creation with default expiry."""
        data = {"id_usuario": 1, "role": "admin"}
        token = create_access_token(data)
        
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_create_access_token_with_expiry(self):
        """Test JWT token creation with custom expiry."""
        data = {"id_usuario": 1, "role": "admin"}
        expires_delta = timedelta(minutes=30)
        token = create_access_token(data, expires_delta)
        
        assert token is not None
        # Decode to verify expiry
        payload = decode_token(token)
        assert "exp" in payload
        assert "iat" in payload
    
    def test_create_access_token_contains_data(self):
        """Test that token contains original data."""
        data = {"id_usuario": 123, "role": "uploader"}
        token = create_access_token(data)
        payload = decode_token(token)
        
        assert payload["id_usuario"] == 123
        assert payload["role"] == "uploader"
    
    def test_decode_token_valid(self):
        """Test decoding of valid token."""
        data = {"id_usuario": 1, "role": "admin"}
        token = create_access_token(data)
        payload = decode_token(token)
        
        assert payload["id_usuario"] == 1
        assert payload["role"] == "admin"
        assert "exp" in payload
        assert "iat" in payload
    
    def test_decode_token_invalid(self):
        """Test decoding of invalid token."""
        invalid_token = "invalid.token.here"
        
        with pytest.raises(Exception):  # Should raise HTTPException or JWTError
            decode_token(invalid_token)
    
    def test_decode_token_expired(self):
        """Test decoding of expired token."""
        data = {"id_usuario": 1, "role": "admin"}
        # Create token with negative expiry (already expired)
        expires_delta = timedelta(minutes=-1)
        token = create_access_token(data, expires_delta)
        
        # Wait a moment to ensure expiry
        import time
        time.sleep(1)
        
        with pytest.raises(Exception):
            decode_token(token)
    
    def test_verify_token(self):
        """Test token verification function."""
        data = {"id_usuario": 1, "role": "admin"}
        token = create_access_token(data)
        payload = verify_token(token)
        
        assert payload["id_usuario"] == 1
        assert payload["role"] == "admin"
    
    def test_token_contains_timestamp(self):
        """Test that token contains issued at timestamp."""
        data = {"id_usuario": 1, "role": "admin"}
        token = create_access_token(data)
        payload = decode_token(token)
        
        assert "iat" in payload
        assert isinstance(payload["iat"], int)
        # Should be recent (within last minute)
        assert payload["iat"] > int(datetime.utcnow().timestamp()) - 60


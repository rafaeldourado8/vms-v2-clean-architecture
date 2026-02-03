"""Tests for JWT authentication."""
import pytest
from datetime import timedelta
from src.core.infrastructure.auth import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
    get_user_from_token
)


def test_hash_password():
    """Test password hashing."""
    password = "test123"
    hashed = hash_password(password)
    
    assert hashed != password
    assert verify_password(password, hashed)


def test_verify_password_invalid():
    """Test password verification with wrong password."""
    password = "test123"
    hashed = hash_password(password)
    
    assert not verify_password("wrong", hashed)


def test_create_access_token():
    """Test access token creation."""
    data = {"sub": "user-123", "role": "admin"}
    token = create_access_token(data)
    
    assert isinstance(token, str)
    assert len(token) > 0


def test_create_refresh_token():
    """Test refresh token creation."""
    data = {"sub": "user-123", "role": "admin"}
    token = create_refresh_token(data)
    
    assert isinstance(token, str)
    assert len(token) > 0


def test_decode_token():
    """Test token decoding."""
    data = {"sub": "user-123", "role": "admin"}
    token = create_access_token(data)
    
    payload = decode_token(token)
    
    assert payload["sub"] == "user-123"
    assert payload["role"] == "admin"
    assert payload["type"] == "access"


def test_decode_invalid_token():
    """Test decoding invalid token."""
    with pytest.raises(ValueError, match="Invalid token"):
        decode_token("invalid-token")


def test_get_user_from_token():
    """Test extracting user from token."""
    data = {"sub": "user-123", "role": "admin"}
    token = create_access_token(data)
    
    user = get_user_from_token(token)
    
    assert user["user_id"] == "user-123"
    assert user["role"] == "admin"

"""
Backend Authentication Tests
These tests verify JWT functionality and middleware
"""

import pytest
from datetime import timedelta
from unittest.mock import patch
from src.auth.jwt_handler import create_access_token, verify_token, get_current_user_from_token
from src.config.settings import settings

def test_create_access_token():
    """Test creating a valid access token"""
    test_data = {"sub": "test-user-id", "email": "test@example.com"}

    token = create_access_token(data=test_data)

    assert token is not None
    assert isinstance(token, str)
    assert len(token) > 0  # Token is properly formed


def test_verify_valid_token():
    """Test verifying a valid token"""
    test_data = {"sub": "test-user-id", "email": "test@example.com"}

    # Create a token
    token = create_access_token(data=test_data)

    # Verify the token
    payload = verify_token(token)

    assert payload is not None
    assert payload["sub"] == "test-user-id"
    assert payload["email"] == "test@example.com"


def test_verify_invalid_token():
    """Test that invalid tokens are rejected"""
    invalid_token = "invalid.token.string"

    payload = verify_token(invalid_token)

    assert payload is None


def test_verify_expired_token():
    """Test that expired tokens are rejected"""
    test_data = {"sub": "test-user-id", "email": "test@example.com"}

    # Create a token that expires immediately
    token = create_access_token(data=test_data, expires_delta=timedelta(seconds=-1))

    payload = verify_token(token)

    assert payload is None


def test_get_user_from_valid_token():
    """Test extracting user data from a valid token"""
    test_data = {"sub": "test-user-id", "email": "test@example.com", "name": "Test User"}

    token = create_access_token(data=test_data)

    user_data = get_current_user_from_token(token)

    assert user_data is not None
    assert user_data["user_id"] == "test-user-id"
    assert user_data["email"] == "test@example.com"
    assert user_data["name"] == "Test User"


def test_get_user_from_invalid_token():
    """Test that invalid tokens return None for user data"""
    invalid_token = "invalid.token.string"

    user_data = get_current_user_from_token(invalid_token)

    assert user_data is None


def test_jwt_secret_configured():
    """Test that JWT secret is properly configured"""
    assert settings.jwt_secret is not None
    assert settings.jwt_secret != ""  # Should not be empty
    assert len(settings.jwt_secret) >= 32  # Should be reasonably long


if __name__ == "__main__":
    pytest.main([__file__])
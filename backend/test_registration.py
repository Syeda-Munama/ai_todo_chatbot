#!/usr/bin/env python3
"""Test script to debug the registration functionality"""

import sys
import os
sys.path.insert(0, '.')

# Test the database connection
try:
    from src.database.engine import engine
    from sqlmodel import text

    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        print("✓ Database connection works")

        # Check if users table exists
        try:
            result = conn.execute(text("SELECT * FROM user LIMIT 1"))
            print("✓ Users table exists")
        except Exception as e:
            print(f"! Users table may not exist: {e}")

except Exception as e:
    print(f"✗ Database connection failed: {e}")

# Test the user model
try:
    from src.models.user import User
    print("✓ User model imports correctly")

    # Try to create a user instance
    user = User(
        email="test@example.com",
        hashed_password="test_hash",
        first_name="Test",
        last_name="User"
    )
    print("✓ User instance can be created")
except Exception as e:
    print(f"✗ Error with User model: {e}")

# Test the security utilities
try:
    from src.utils.security import hash_password
    hashed = hash_password("password123")
    print("✓ Password hashing works")
except Exception as e:
    print(f"✗ Error with password hashing: {e}")
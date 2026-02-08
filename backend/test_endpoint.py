#!/usr/bin/env python3
"""Test the registration endpoint logic directly"""

import sys
import os
sys.path.insert(0, '.')

# Import the auth router to see if there are issues
try:
    from src.api.auth import register_user
    print("✓ register_user function imported successfully")
except Exception as e:
    print(f"✗ Error importing register_user: {e}")
    import traceback
    traceback.print_exc()

# Test the dependencies individually
try:
    from src.database.session import get_session
    print("✓ get_session imported successfully")

    # Test if we can create a session
    for session in get_session():
        print("✓ Session can be created successfully")
        break
except Exception as e:
    print(f"✗ Error with session: {e}")
    import traceback
    traceback.print_exc()

# Test security utilities
try:
    from src.utils.security import hash_password
    hashed = hash_password("test_password")
    print("✓ Password hashing works")
except Exception as e:
    print(f"✗ Error with password hashing: {e}")
    import traceback
    traceback.print_exc()

# Test user creation
try:
    from src.models.user import UserCreate
    user_create = UserCreate(email="test@example.com", password="password123", first_name="Test", last_name="User")
    print("✓ UserCreate model works")
except Exception as e:
    print(f"✗ Error with UserCreate: {e}")
    import traceback
    traceback.print_exc()
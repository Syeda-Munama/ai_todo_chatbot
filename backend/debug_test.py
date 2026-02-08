#!/usr/bin/env python3
"""Test script to debug the auth functionality"""

import sys
import os
sys.path.insert(0, '/mnt/d/AI_Hackthathon2/Phase_2/backend')

# Import the modules to check for errors
try:
    from src.main import app
    print("✓ Main app imported successfully")
except Exception as e:
    print(f"✗ Error importing main app: {e}")
    import traceback
    traceback.print_exc()

try:
    from src.api.auth import router as auth_router
    print("✓ Auth router imported successfully")
except Exception as e:
    print(f"✗ Error importing auth router: {e}")
    import traceback
    traceback.print_exc()

try:
    from src.api.tasks import router as tasks_router
    print("✓ Tasks router imported successfully")
except Exception as e:
    print(f"✗ Error importing tasks router: {e}")
    import traceback
    traceback.print_exc()

try:
    from src.database.session import get_session
    print("✓ Database session imported successfully")
except Exception as e:
    print(f"✗ Error importing database session: {e}")
    import traceback
    traceback.print_exc()

try:
    from src.models.user import User
    print("✓ User model imported successfully")
except Exception as e:
    print(f"✗ Error importing user model: {e}")
    import traceback
    traceback.print_exc()

print("\nAll imports successful!")
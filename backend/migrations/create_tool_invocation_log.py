"""
Migration: Create ToolInvocationLog table

This migration creates the ToolInvocationLog table for auditing
all MCP tool invocations per Constitution Principle VII.

Run this script to create the table in the database.
"""

import sys
import os
from dotenv import load_dotenv

# Add parent directory to path to import from src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from sqlmodel import SQLModel, create_engine
from src.models.tool_invocation_log import ToolInvocationLog


def create_tool_invocation_log_table():
    """Create ToolInvocationLog table for audit trail"""
    # Load environment variables
    load_dotenv()

    # Get database URL from environment
    database_url = os.getenv("DATABASE_URL", "sqlite:///./todo_app.db")
    print(f"Using database: {database_url}")

    # Create database engine
    engine = create_engine(database_url, echo=False)

    try:
        # Create the ToolInvocationLog table
        SQLModel.metadata.create_all(engine)
        print("[SUCCESS] ToolInvocationLog table created successfully")
    except Exception as e:
        print(f"[ERROR] Error creating ToolInvocationLog table: {e}")
        return False

    return True


if __name__ == "__main__":
    success = create_tool_invocation_log_table()
    sys.exit(0 if success else 1)

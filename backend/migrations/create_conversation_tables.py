"""
Migration: Create Conversation Tables

Creates tables for AI Agent & Chat Orchestration feature:
- conversation: Chat sessions belonging to users
- message: Individual messages in conversations (user/assistant/tool)
- tool_call: MCP tool invocations triggered by AI agent

Run this script to create the tables in PostgreSQL database.
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlmodel import SQLModel, Session, create_engine, select
from src.models.conversation import Conversation
from src.models.message import Message
from src.models.tool_call import ToolCall
from src.models.user import User
from src.models.task import Task
from src.models.tool_invocation_log import ToolInvocationLog
from sqlalchemy import text


def create_conversation_tables():
    """
    Create conversation, message, and tool_call tables.

    This migration creates the database schema for the AI Agent & Chat
    Orchestration feature, enabling:
    - Conversation persistence across chat sessions
    - Message history tracking for multi-turn conversations
    - Tool call audit trail for agent transparency
    """

    print("[INFO] Creating conversation tables...")

    # Get database URL from environment
    from dotenv import load_dotenv
    load_dotenv()

    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        print("[ERROR] DATABASE_URL not found in environment")
        print("[ERROR] Please set DATABASE_URL in .env file")
        sys.exit(1)

    # Create database engine
    engine = create_engine(database_url)

    try:
        # Create all tables
        SQLModel.metadata.create_all(engine)

        print("[SUCCESS] Created 'conversation' table")
        print("[SUCCESS] Created 'message' table")
        print("[SUCCESS] Created 'tool_call' table")
        print("[SUCCESS] Migration complete!")

        return True

    except Exception as e:
        print(f"[ERROR] Failed to create conversation tables: {e}")
        sys.exit(1)


def verify_tables():
    """
    Verify that the conversation tables were created successfully.
    """

    print("[INFO] Verifying table creation...")

    from dotenv import load_dotenv
    load_dotenv()

    database_url = os.getenv("DATABASE_URL")
    engine = create_engine(database_url)

    try:
        with Session(engine) as session:
            # Check conversation table
            result = session.exec(text("SELECT COUNT(*) FROM conversation"))
            conversation_count = result.one()
            print(f"[INFO] Conversation table verified: {conversation_count} rows")

            # Check message table
            result = session.exec(text("SELECT COUNT(*) FROM message"))
            message_count = result.one()
            print(f"[INFO] Message table verified: {message_count} rows")

            # Check tool_call table
            result = session.exec(text("SELECT COUNT(*) FROM tool_call"))
            tool_call_count = result.one()
            print(f"[INFO] ToolCall table verified: {tool_call_count} rows")

        print("[SUCCESS] All tables verified successfully")
        return True

    except Exception as e:
        print(f"[ERROR] Table verification failed: {e}")
        return False


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Create conversation tables")
    parser.add_argument("--verify", action="store_true", help="Verify tables after creation")
    args = parser.parse_args()

    if args.verify:
        verify_tables()
    else:
        create_conversation_tables()

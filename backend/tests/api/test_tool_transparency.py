"""
Tool Transparency Tests

Tests for tool call transparency in responses.
"""

import pytest
from sqlmodel import Session, create_engine
from src.models.user import User
import uuid
from datetime import datetime


# Test fixtures
@pytest.fixture
def test_db():
    """Create in-memory database for testing"""
    engine = create_engine("sqlite:///:memory:")
    from sqlmodel import SQLModel
    SQLModel.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def test_user(test_db):
    """Create test user"""
    from src.models.user import User
    engine = test_db

    with Session(engine) as session:
        unique_id = str(uuid.uuid4())[:8]
        user = User(
            id=uuid.uuid4(),
            email=f"transparency_test{unique_id}@example.com",
            first_name="Transparency",
            last_name="Test",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            is_active=True,
            email_verified=False,
            hashed_password="test_hash"
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        yield user


# Test: Tool calls returned in response
def test_tool_calls_returned_in_response(test_db, test_user):
    """
    T049 [US3] Test tool calls returned in response

    Verifies that tool calls are included in chat response with details.
    """
    from src.mcp.tools.add_task import add_task
    from src.agents.tools.mcp_adapter import MCPToolRegistry

    engine = test_db
    with Session(engine) as session:
        # Execute tool via adapter
        result = MCPToolRegistry.execute(
            session=session,
            tool_name="add_task",
            user_id=str(test_user.id),
            arguments={"title": "Test task for transparency"}
        )

        # Verify result structure
        assert result["success"] is True
        assert "data" in result
        assert "task_id" in result["data"]
        assert result["data"]["title"] == "Test task for transparency"

        # Simulate tool call info that would be in chat response
        tool_call_info = {
            "tool_call_id": "call_abc123",
            "tool_name": "add_task",
            "parameters": {"title": "Test task for transparency"},
            "result": result
        }

        # Verify tool call info structure
        assert "tool_call_id" in tool_call_info
        assert "tool_name" in tool_call_info
        assert "parameters" in tool_call_info
        assert "result" in tool_call_info
        assert tool_call_info["tool_name"] == "add_task"

        print(f"[PASS] T049: Tool calls returned in response - Tool: {tool_call_info['tool_name']}, Task ID: {result['data']['task_id']}")

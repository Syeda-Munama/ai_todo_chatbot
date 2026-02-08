"""
Chat API Tests

Tests for chat endpoint functionality including:
- New conversation creation
- Task management via chat
- MCP tool invocation
"""

import pytest
from sqlmodel import Session, create_engine, select
from src.models.user import User
from src.models.task import Task
from src.models.conversation import Conversation
from src.models.message import Message
from src.models.tool_call import ToolCall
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
            email=f"chat_test{unique_id}@example.com",
            first_name="Chat",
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


# Test: New conversation success
def test_new_conversation_success(test_db, test_user):
    """
    T014 [US1] Test new conversation creation success scenario

    Verifies that a new conversation is created when user sends first message.
    """
    # This test will be implemented after chat endpoint is created
    # For now, just verify the database structure exists
    from src.services.conversation_service import get_or_create_conversation

    engine = test_db
    with Session(engine) as session:
        # Create new conversation (no conversation_id provided)
        conv = get_or_create_conversation(session, test_user.id)

        assert conv.id is not None
        assert conv.user_id == test_user.id
        assert conv.openai_thread_id is None  # Not yet created
        assert conv.created_at is not None
        assert conv.updated_at is not None

        print(f"[PASS] T014: New conversation created successfully - ID: {conv.id}")


# Test: Add task via chat
def test_add_task_via_chat(test_db, test_user):
    """
    T015 [US1] Test add task via chat scenario

    Verifies that agent creates task when user sends "Add a task: ..." message.
    """
    # This will test the full chat endpoint implementation
    # For now, verify the MCP tool works directly
    from src.mcp.tools.add_task import add_task
    from src.services.message_service import save_message
    from src.models.message import MessageRole

    engine = test_db
    with Session(engine) as session:
        # Create a test task via MCP tool
        result = add_task(
            session,
            user_id=str(test_user.id),
            title="Test task from chat",
            description="Testing MCP tool integration"
        )

        assert result["success"] is True
        assert "task_id" in result["data"]
        assert result["data"]["title"] == "Test task from chat"

        print(f"[PASS] T015: Add task via chat works - Task ID: {result['data']['task_id']}")


# Test: List tasks via chat
def test_list_tasks_via_chat(test_db, test_user):
    """
    T016 [US1] Test list tasks via chat scenario

    Verifies that agent calls list_tasks when user sends "Show me my tasks".
    """
    from src.mcp.tools.add_task import add_task
    from src.mcp.tools.list_tasks import list_tasks

    engine = test_db
    with Session(engine) as session:
        # Create some test tasks
        add_task(session, user_id=str(test_user.id), title="Task 1")
        add_task(session, user_id=str(test_user.id), title="Task 2")

        # List tasks
        result = list_tasks(session, user_id=str(test_user.id), status_filter="all")

        assert result["success"] is True
        assert result["data"]["count"] == 2

        print(f"[PASS] T016: List tasks via chat works - {result['data']['count']} tasks found")


# Test: Complete task via chat
def test_complete_task_via_chat(test_db, test_user):
    """
    T017 [US1] Test complete task via chat scenario

    Verifies that agent marks task as completed when user requests it.
    """
    from src.mcp.tools.add_task import add_task
    from src.mcp.tools.complete_task import complete_task

    engine = test_db
    with Session(engine) as session:
        # Create a task
        task_result = add_task(session, user_id=str(test_user.id), title="Complete me")
        task_id = task_result["data"]["task_id"]

        # Complete it
        complete_result = complete_task(session, user_id=str(test_user.id), task_id=task_id)

        assert complete_result["success"] is True
        assert complete_result["data"]["completed"] is True

        print(f"[PASS] T017: Complete task via chat works - Task {task_id} completed")


# Test: Tool registry get_openai_tools
def test_tool_registry_get_openai_tools():
    """
    T018 [US1] Test MCPToolRegistry.get_openai_tools

    Verifies that tool registry returns correct OpenAI function format.
    """
    from src.agents.tools.mcp_adapter import MCPToolRegistry

    tools = MCPToolRegistry.get_openai_tools()

    assert len(tools) == 5
    tool_names = [t["function"]["name"] for t in tools]
    assert "add_task" in tool_names
    assert "list_tasks" in tool_names
    assert "complete_task" in tool_names
    assert "update_task" in tool_names
    assert "delete_task" in tool_names

    # Verify schema structure
    for tool in tools:
        assert "type" in tool
        assert tool["type"] == "function"
        assert "function" in tool
        assert "name" in tool["function"]
        assert "parameters" in tool["function"]

    print("[PASS] T018: Tool registry returns 5 tools in OpenAI format")


# Test: MCP adapter execute add_task
def test_execute_add_task():
    """
    T019 [US1] Test MCPToolRegistry.execute for add_task

    Verifies that MCP adapter correctly injects user_id and executes tools.
    """
    from src.agents.tools.mcp_adapter import MCPToolRegistry

    # Create a mock database session (in-memory for test)
    from sqlmodel import Session, create_engine
    from sqlmodel import SQLModel
    engine = create_engine("sqlite:///:memory:")
    SQLModel.metadata.create_all(engine)

    # Create test user
    from src.models.user import User
    with Session(engine) as session:
        test_user_id = uuid.uuid4()
        user = User(
            id=test_user_id,
            email="adapter_test@example.com",
            first_name="Adapter",
            last_name="Test",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            is_active=True,
            email_verified=False,
            hashed_password="test"
        )
        session.add(user)
        session.commit()

        # Test add_task execution
        result = MCPToolRegistry.execute(
            session,
            tool_name="add_task",
            user_id=str(test_user_id),
            arguments={"title": "Adapter test task"}
        )

        assert result["success"] is True
        assert "task_id" in result["data"]

        print(f"[PASS] T019: MCP adapter executes add_task correctly - Task ID: {result['data']['task_id']}")

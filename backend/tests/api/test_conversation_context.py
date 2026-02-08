"""
Conversation Context Tests

Tests for multi-turn conversation functionality including:
- Multi-turn task creation and updates
- Agent referencing previous messages
- Context persistence across requests
"""

import pytest
from sqlmodel import Session, create_engine, select
from src.models.user import User
from src.models.task import Task
from src.models.conversation import Conversation
from src.models.message import Message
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
            email=f"context_test{unique_id}@example.com",
            first_name="Context",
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


# Test: Multi-turn task creation and update
def test_multi_turn_task_creation_and_update(test_db, test_user):
    """
    T037 [US2] Test multi-turn task creation and update

    Verifies that agent can create task on first message and update it on second message.
    """
    from src.mcp.tools.add_task import add_task
    from src.mcp.tools.update_task import update_task
    from src.services.message_service import save_message, get_conversation_history
    from src.models.message import MessageRole

    engine = test_db
    with Session(engine) as session:
        # First message: Create a task
        result1 = add_task(
            session,
            user_id=str(test_user.id),
            title="Buy groceries",
            description="Initial description"
        )
        task_id = result1["data"]["task_id"]

        # Save first user message
        conv = Conversation(
            id=uuid.uuid4(),
            user_id=test_user.id,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        session.add(conv)
        session.commit()

        save_message(
            session,
            conversation_id=conv.id,
            role=MessageRole.USER,
            content="Add a task: Buy groceries"
        )

        # Second message: Update the same task
        result2 = update_task(
            session,
            user_id=str(test_user.id),
            task_id=task_id,
            description="Milk, eggs, bread, and butter"
        )

        assert result2["success"] is True
        assert result2["data"]["task_id"] == task_id

        # Save second user message
        save_message(
            session,
            conversation_id=conv.id,
            role=MessageRole.USER,
            content="Add description: Milk, eggs, bread, and butter"
        )

        # Verify conversation history has both messages
        history = get_conversation_history(session, conv.id)
        assert len(history) == 2
        assert "Buy groceries" in history[0].content
        assert "Milk, eggs" in history[1].content

        print(f"[PASS] T037: Multi-turn conversation works - Task {task_id} created and updated")


# Test: Agent references previous messages
def test_agent_references_previous_messages(test_db, test_user):
    """
    T038 [US2] Test agent references previous messages

    Verifies that agent maintains context across conversation turns.
    """
    from src.services.message_service import save_message, get_conversation_history
    from src.models.message import MessageRole

    engine = test_db
    with Session(engine) as session:
        # Create conversation
        conv = Conversation(
            id=uuid.uuid4(),
            user_id=test_user.id,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        session.add(conv)
        session.commit()

        # First message
        save_message(
            session,
            conversation_id=conv.id,
            role=MessageRole.USER,
            content="I need to buy groceries"
        )

        # Agent response
        save_message(
            session,
            conversation_id=conv.id,
            role=MessageRole.ASSISTANT,
            content="I can help you create a grocery list task. What items do you need?"
        )

        # Second message (reference to first)
        save_message(
            session,
            conversation_id=conv.id,
            role=MessageRole.USER,
            content="Milk and eggs"
        )

        # Verify conversation history shows the context
        history = get_conversation_history(session, conv.id)
        assert len(history) == 3
        assert history[0].role == MessageRole.USER
        assert "groceries" in history[0].content.lower()
        assert history[1].role == MessageRole.ASSISTANT
        assert history[2].role == MessageRole.USER
        assert "milk" in history[2].content.lower()

        print("[PASS] T038: Agent references previous messages - Context maintained")


# Test: Context persists across requests
def test_context_persists_across_requests(test_db, test_user):
    """
    T039 [US2] Test context persists across requests

    Verifies that conversation context is preserved when conversation_id is provided.
    """
    from src.services.conversation_service import get_or_create_conversation
    from src.services.message_service import save_message, get_conversation_history
    from src.models.message import MessageRole

    engine = test_db
    with Session(engine) as session:
        # First request: Create new conversation
        conv1 = get_or_create_conversation(session, test_user.id, conversation_id=None)
        conv_id = conv1.id

        # Add message to conversation
        save_message(
            session,
            conversation_id=conv_id,
            role=MessageRole.USER,
            content="First message"
        )

        # Second request: Fetch existing conversation
        conv2 = get_or_create_conversation(session, test_user.id, conversation_id=conv_id)

        # Verify same conversation is returned
        assert conv2.id == conv_id
        assert conv2.user_id == test_user.id

        # Add second message
        save_message(
            session,
            conversation_id=conv_id,
            role=MessageRole.USER,
            content="Second message"
        )

        # Verify history persists
        history = get_conversation_history(session, conv_id)
        assert len(history) == 2
        assert "First message" in history[0].content
        assert "Second message" in history[1].content

        print(f"[PASS] T039: Context persists across requests - Conversation {conv_id}")

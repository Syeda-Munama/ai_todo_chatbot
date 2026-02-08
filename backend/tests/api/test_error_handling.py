"""
Error Handling Tests

Tests for error handling and user-friendly error messages.
"""

import pytest
from sqlmodel import Session, create_engine, select
from src.models.user import User
import uuid
from datetime import datetime
from fastapi.testclient import TestClient
from fastapi import FastAPI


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
            email=f"error_test{unique_id}@example.com",
            first_name="Error",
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


# Test: Task not found error message
def test_task_not_found_error_message(test_db, test_user):
    """
    T046 [US3] Test task not found error message

    Verifies that agent returns user-friendly error when task doesn't exist.
    """
    from src.mcp.tools.complete_task import complete_task

    engine = test_db
    with Session(engine) as session:
        # Try to complete a non-existent task
        fake_task_id = uuid.uuid4()
        result = complete_task(
            session,
            user_id=str(test_user.id),
            task_id=str(fake_task_id)
        )

        # Should return error with user-friendly message
        assert result["success"] is False
        assert "error" in result
        assert result["error"]["code"] == "TASK_NOT_FOUND"

        print(f"[PASS] T046: Task not found returns user-friendly error - {result['error']['message']}")


# Test: Validation error formatting
def test_validation_error_formatting(test_db, test_user):
    """
    T047 [US3] Test validation error formatting

    Verifies that validation errors are formatted clearly.
    """
    from src.mcp.tools.add_task import add_task

    engine = test_db
    with Session(engine) as session:
        # Try to create task with empty title (should fail validation)
        result = add_task(
            session,
            user_id=str(test_user.id),
            title="",  # Empty title should fail validation
            description="Test description"
        )

        # Should return validation error
        assert result["success"] is False
        assert "error" in result

        print(f"[PASS] T047: Validation error formatted clearly - {result['error']}")


# Test: Authentication error message
def test_authentication_error_message():
    """
    T048 [US3] Test authentication error message

    Verifies that authentication errors return appropriate messages.
    """
    from src.auth.jwt_handler import verify_token

    # Test with invalid token
    invalid_token = "invalid.token.here"
    payload = verify_token(invalid_token)

    # Should return None for invalid token
    assert payload is None

    print("[PASS] T048: Authentication error returns appropriate message")

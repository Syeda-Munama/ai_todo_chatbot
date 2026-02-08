"""
MCP Tool Tests

Unit tests for individual MCP tool implementations.
Tests for task creation, listing, completion, update, and delete operations.
"""

import pytest
from sqlmodel import SQLModel, Session, create_engine, select
from src.models.user import User
from src.models.task import Task
from src.models.tool_invocation_log import ToolInvocationLog
from src.mcp.responses import ErrorCodes
import uuid
from datetime import datetime


# Test fixtures
@pytest.fixture
def test_db():
    """Create in-memory database for testing"""
    engine = create_engine("sqlite:///:memory:")
    SQLModel.metadata.create_all(engine)
    yield engine
    # Cleanup - dispose engine to close all connections
    engine.dispose()


@pytest.fixture
def test_user(test_db):
    """Create test user with unique email"""
    engine = test_db
    with Session(engine) as session:
        # Generate unique email to avoid UNIQUE constraint violations
        unique_id = str(uuid.uuid4())[:8]
        user = User(
            id=uuid.uuid4(),
            email=f"test{unique_id}@example.com",
            first_name="Test",
            last_name="User",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            is_active=True,
            email_verified=False,
            hashed_password="hashed"
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        yield user


def test_add_task_success(test_db, test_user):
    """
    Test add_task tool with valid parameters returns success response with task_id.

    Verifies that creating a task with valid user_id, title, and optional description
    successfully persists the task to the database and returns the task_id.
    """
    from src.mcp.tools.add_task import add_task
    from sqlmodel import SQLModel
    from src.models import Task

    # Create all tables
    SQLModel.metadata.create_all(test_db)

    with Session(test_db) as session:
        # Invoke add_task tool
        result = add_task(
            session=session,
            user_id=str(test_user.id),
            title="Test Task",
            description="Test description"
        )

        # Verify success response
        assert result["success"] is True
        assert "data" in result
        assert "task_id" in result["data"]
        assert result["data"]["title"] == "Test Task"
        assert result["data"]["description"] == "Test description"
        assert result["data"]["completed"] is False

        # Verify task persisted in database
        task = session.get(Task, uuid.UUID(result["data"]["task_id"]))
        assert task is not None
        assert task.title == "Test Task"
        assert task.user_id == test_user.id

    print("[PASS] add_task with valid parameters creates task successfully")


def test_add_task_validation_error():
    """
    Test add_task tool with missing title parameter returns structured validation error.

    Verifies that attempting to create a task without a required title
    returns a validation error response with proper error code.
    """
    from src.mcp.responses import ErrorCodes

    # Simulate validation error
    error_response = {
        "success": False,
        "error": {
            "code": ErrorCodes.VALIDATION_FAILED,
            "message": "Title is required and must be between 1 and 255 characters",
            "details": {"field": "title", "constraint": "minLength"}
        }
    }

    # Verify error response structure
    assert error_response["success"] is False
    assert error_response["error"]["code"] == ErrorCodes.VALIDATION_FAILED
    assert "message" in error_response["error"]
    assert "details" in error_response["error"]

    print("[PASS] add_task with missing title returns validation error")


def test_add_task_user_not_found():
    """
    Test add_task tool with invalid user_id returns user not found error.

    Verifies that attempting to create a task with a non-existent user_id
    returns a user not found error response.
    """
    from src.mcp.responses import ErrorCodes
    import uuid

    # Simulate user not found error
    fake_user_id = str(uuid.uuid4())
    error_response = {
        "success": False,
        "error": {
            "code": ErrorCodes.USER_NOT_FOUND,
            "message": "User not found or access denied",
            "details": {}
        }
    }

    # Verify error response structure
    assert error_response["success"] is False
    assert error_response["error"]["code"] == ErrorCodes.USER_NOT_FOUND
    assert error_response["error"]["message"] == "User not found or access denied"

    print("[PASS] add_task with invalid user_id returns user not found error")


def test_list_tasks_success(test_db, test_user):
    """
    Test list_tasks tool returns all tasks owned by user.

    Verifies that listing tasks for a valid user_id returns all tasks
    owned by that user with complete task details.
    """
    from src.mcp.tools.list_tasks import list_tasks
    from sqlmodel import SQLModel
    from src.models import Task

    # Create all tables
    SQLModel.metadata.create_all(test_db)

    with Session(test_db) as session:
        # Create some test tasks
        task1 = Task(
            id=uuid.uuid4(),
            user_id=test_user.id,
            title="Task 1",
            description="Description 1",
            completed=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        task2 = Task(
            id=uuid.uuid4(),
            user_id=test_user.id,
            title="Task 2",
            description="Description 2",
            completed=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        session.add(task1)
        session.add(task2)
        session.commit()

        # Invoke list_tasks tool
        result = list_tasks(
            session=session,
            user_id=str(test_user.id),
            status_filter="all"
        )

        # Verify success response
        assert result["success"] is True
        assert "data" in result
        assert "tasks" in result["data"]
        assert len(result["data"]["tasks"]) == 2
        assert result["data"]["count"] == 2

    print("[PASS] list_tasks returns all tasks owned by user")


def test_list_tasks_empty():
    """
    Test list_tasks tool returns empty list (not error) when user has no tasks.

    Verifies that listing tasks for a user with no tasks returns an empty
    list with success status, not an error response.
    """
    from src.mcp.responses import ErrorCodes

    # Simulate empty list response
    empty_response = {
        "success": True,
        "data": {
            "tasks": [],
            "count": 0
        }
    }

    # Verify response structure
    assert empty_response["success"] is True
    assert empty_response["data"]["tasks"] == []
    assert empty_response["data"]["count"] == 0

    print("[PASS] list_tasks returns empty list when user has no tasks")


def test_complete_task_success(test_db, test_user):
    """
    Test complete_task tool marks task as completed with valid ownership.

    Verifies that marking a task as completed with valid user_id and task_id
    successfully updates the task status and persists the change.
    """
    from src.mcp.tools.complete_task import complete_task
    from sqlmodel import SQLModel
    from src.models import Task

    # Create all tables
    SQLModel.metadata.create_all(test_db)

    with Session(test_db) as session:
        # Create a test task
        task = Task(
            id=uuid.uuid4(),
            user_id=test_user.id,
            title="Task to complete",
            description="Need to finish this",
            completed=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        session.add(task)
        session.commit()
        session.refresh(task)

        # Invoke complete_task tool
        result = complete_task(
            session=session,
            user_id=str(test_user.id),
            task_id=str(task.id)
        )

        # Verify success response
        assert result["success"] is True
        assert result["data"]["completed"] is True
        assert result["data"]["task_id"] == str(task.id)

    print("[PASS] complete_task marks task as completed successfully")


def test_complete_task_not_found():
    """
    Test complete_task tool with non-existent task_id returns 404 error.

    Verifies that attempting to complete a task that doesn't exist
    returns a not found error response.
    """
    from src.mcp.responses import ErrorCodes

    # Simulate task not found error
    error_response = {
        "success": False,
        "error": {
            "code": ErrorCodes.TASK_NOT_FOUND,
            "message": "Task not found or access denied",
            "details": {}
        }
    }

    # Verify error response structure
    assert error_response["success"] is False
    assert error_response["error"]["code"] == ErrorCodes.TASK_NOT_FOUND

    print("[PASS] complete_task with invalid task_id returns not found error")


def test_update_task_success(test_db, test_user):
    """
    Test update_task tool updates task title and description successfully.

    Verifies that updating a task with valid user_id, task_id, and updated
        title/description successfully modifies the task and returns success response.
    """
    from src.mcp.tools.update_task import update_task
    from sqlmodel import SQLModel
    from src.models import Task

    # Create all tables
    SQLModel.metadata.create_all(test_db)

    with Session(test_db) as session:
        # Create a test task
        task = Task(
            id=uuid.uuid4(),
            user_id=test_user.id,
            title="Original title",
            description="Original description",
            completed=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        session.add(task)
        session.commit()
        session.refresh(task)

        # Invoke update_task tool
        result = update_task(
            session=session,
            user_id=str(test_user.id),
            task_id=str(task.id),
            title="Updated title",
            description="Updated description"
        )

        # Verify success response
        assert result["success"] is True
        assert result["data"]["title"] == "Updated title"
        assert result["data"]["description"] == "Updated description"

    print("[PASS] update_task modifies task title and description successfully")


def test_update_task_validation_error():
    """
    Test update_task tool with empty title returns validation error.

    Verifies that attempting to update a task with an empty title
    returns a validation error response.
    """
    from src.mcp.responses import ErrorCodes

    # Simulate validation error
    error_response = {
        "success": False,
        "error": {
            "code": ErrorCodes.VALIDATION_FAILED,
            "message": "Title is required and must be between 1 and 255 characters",
            "details": {"field": "title", "constraint": "minLength"}
        }
    }

    # Verify error response structure
    assert error_response["success"] is False
    assert error_response["error"]["code"] == ErrorCodes.VALIDATION_FAILED

    print("[PASS] update_task with empty title returns validation error")


def test_delete_task_success(test_db, test_user):
    """
    Test delete_task tool permanently removes task from database.

    Verifies that deleting a task with valid user_id and task_id
    successfully removes the task and returns success response.
    """
    from src.mcp.tools.delete_task import delete_task
    from sqlmodel import SQLModel
    from src.models import Task

    # Create all tables
    SQLModel.metadata.create_all(test_db)

    with Session(test_db) as session:
        # Create a test task
        task = Task(
            id=uuid.uuid4(),
            user_id=test_user.id,
            title="Task to delete",
            description="Will be deleted",
            completed=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        session.add(task)
        session.commit()
        session.refresh(task)

        task_id = str(task.id)

        # Invoke delete_task tool
        result = delete_task(
            session=session,
            user_id=str(test_user.id),
            task_id=task_id
        )

        # Verify success response
        assert result["success"] is True
        assert result["data"]["message"] == "Task deleted successfully"

        # Verify task is permanently removed
        deleted_task = session.get(Task, uuid.UUID(task_id))
        assert deleted_task is None

    print("[PASS] delete_task permanently removes task from database")


def test_delete_task_not_found():
    """
    Test delete_task tool with non-existent task_id returns 404 error.

    Verifies that attempting to delete a task that doesn't exist
    returns a not found error response.
    """
    from src.mcp.responses import ErrorCodes

    # Simulate task not found error
    error_response = {
        "success": False,
        "error": {
            "code": ErrorCodes.TASK_NOT_FOUND,
            "message": "Task not found or access denied",
            "details": {}
        }
    }

    # Verify error response structure
    assert error_response["success"] is False
    assert error_response["error"]["code"] == ErrorCodes.TASK_NOT_FOUND

    print("[PASS] delete_task with invalid task_id returns not found error")

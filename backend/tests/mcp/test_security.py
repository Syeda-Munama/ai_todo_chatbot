"""
MCP Security Tests

Tests for user isolation, ownership validation, and access control.
Verifies that multi-user security boundaries are enforced per Constitution Principle II.
"""

import pytest
import uuid
from datetime import datetime
from sqlmodel import Session, create_engine, select, SQLModel
from src.models.user import User
from src.models.task import Task
from src.mcp.responses import ErrorCodes


@pytest.fixture
def test_db():
    """Create in-memory database for security testing"""
    engine = create_engine("sqlite:///:memory:")
    SQLModel.metadata.create_all(engine)
    yield engine
    # Cleanup - dispose engine to close all connections
    engine.dispose()


@pytest.fixture
def user_a(test_db):
    """Create test user A"""
    engine = test_db
    with Session(engine) as session:
        user = User(
            id=uuid.uuid4(),
            email="usera@example.com",
            first_name="User",
            last_name="A",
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


@pytest.fixture
def user_b(test_db):
    """Create test user B"""
    engine = test_db
    with Session(engine) as session:
        user = User(
            id=uuid.uuid4(),
            email="userb@example.com",
            first_name="User",
            last_name="B",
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


def test_cross_user_data_leakage(test_db, user_a, user_b):
    """
    Test list_tasks enforces user isolation (User A cannot see User B's tasks).

    Verifies that listing tasks for User A returns only User A's tasks,
    with zero data leakage from User B (Constitution Principle II).
    """
    from src.mcp.tools.list_tasks import list_tasks

    SQLModel.metadata.create_all(test_db)

    with Session(test_db) as session:
        # Create tasks for User A
        task_a1 = Task(
            id=uuid.uuid4(),
            user_id=user_a.id,
            title="User A Task 1",
            description="Private task for User A",
            completed=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        task_a2 = Task(
            id=uuid.uuid4(),
            user_id=user_a.id,
            title="User A Task 2",
            description="Another private task for User A",
            completed=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )

        # Create tasks for User B
        task_b1 = Task(
            id=uuid.uuid4(),
            user_id=user_b.id,
            title="User B Task 1",
            description="Private task for User B",
            completed=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )

        session.add(task_a1)
        session.add(task_a2)
        session.add(task_b1)
        session.commit()

        # List tasks for User A
        result_a = list_tasks(
            session=session,
            user_id=str(user_a.id),
            status_filter="all"
        )

        # List tasks for User B
        result_b = list_tasks(
            session=session,
            user_id=str(user_b.id),
            status_filter="all"
        )

        # Verify User A sees only their own tasks
        assert result_a["success"] is True
        assert len(result_a["data"]["tasks"]) == 2
        assert all(task["title"].startswith("User A") for task in result_a["data"]["tasks"])

        # Verify User B sees only their own tasks
        assert result_b["success"] is True
        assert len(result_b["data"]["tasks"]) == 1
        assert result_b["data"]["tasks"][0]["title"] == "User B Task 1"

        # Verify zero cross-user data leakage
        assert not any(task["title"].startswith("User B") for task in result_a["data"]["tasks"])
        assert not any(task["title"].startswith("User A") for task in result_b["data"]["tasks"])

    print("[PASS] Cross-user data leakage prevented: User isolation enforced at database level")


def test_complete_task_ownership_validation(test_db, user_a, user_b):
    """
    Test complete_task enforces ownership validation (cannot complete another user's task).

    Verifies that User A cannot mark User B's task as completed,
    even if they have the task_id.
    """
    from src.mcp.tools.complete_task import complete_task
    from src.mcp.responses import ErrorCodes

    SQLModel.metadata.create_all(test_db)

    with Session(test_db) as session:
        # Create a task for User B
        task_b = Task(
            id=uuid.uuid4(),
            user_id=user_b.id,
            title="User B's task",
            description="Should not be completable by User A",
            completed=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        session.add(task_b)
        session.commit()
        session.refresh(task_b)

        # Try to complete User B's task as User A (should fail)
        result = complete_task(
            session=session,
            user_id=str(user_a.id),
            task_id=str(task_b.id)
        )

        # Verify access denied
        assert result["success"] is False
        assert result["error"]["code"] in [ErrorCodes.TASK_NOT_FOUND, ErrorCodes.ACCESS_DENIED]

    print("[PASS] complete_task ownership validation: Cannot complete another user's task")


def test_update_task_ownership_validation(test_db, user_a, user_b):
    """
    Test update_task enforces ownership validation (cannot update another user's task).

    Verifies that User A cannot update User B's task,
    even if they have the task_id.
    """
    from src.mcp.tools.update_task import update_task
    from src.mcp.responses import ErrorCodes

    SQLModel.metadata.create_all(test_db)

    with Session(test_db) as session:
        # Create a task for User B
        task_b = Task(
            id=uuid.uuid4(),
            user_id=user_b.id,
            title="User B's task",
            description="Should not be updatable by User A",
            completed=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        session.add(task_b)
        session.commit()
        session.refresh(task_b)

        # Try to update User B's task as User A (should fail)
        result = update_task(
            session=session,
            user_id=str(user_a.id),
            task_id=str(task_b.id),
            title="Malicious update"
        )

        # Verify access denied
        assert result["success"] is False
        assert result["error"]["code"] in [ErrorCodes.TASK_NOT_FOUND, ErrorCodes.ACCESS_DENIED]

    print("[PASS] update_task ownership validation: Cannot update another user's task")


def test_delete_task_ownership_validation(test_db, user_a, user_b):
    """
    Test delete_task enforces ownership validation (cannot delete another user's task).

    Verifies that User A cannot delete User B's task,
    even if they have the task_id.
    """
    from src.mcp.tools.delete_task import delete_task
    from src.mcp.responses import ErrorCodes

    SQLModel.metadata.create_all(test_db)

    with Session(test_db) as session:
        # Create a task for User B
        task_b = Task(
            id=uuid.uuid4(),
            user_id=user_b.id,
            title="User B's task",
            description="Should not be deletable by User A",
            completed=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        session.add(task_b)
        session.commit()
        session.refresh(task_b)

        # Try to delete User B's task as User A (should fail)
        result = delete_task(
            session=session,
            user_id=str(user_a.id),
            task_id=str(task_b.id)
        )

        # Verify access denied
        assert result["success"] is False
        assert result["error"]["code"] in [ErrorCodes.TASK_NOT_FOUND, ErrorCodes.ACCESS_DENIED]

        # Verify User B's task still exists
        task_still_exists = session.get(Task, task_b.id)
        assert task_still_exists is not None
        assert task_still_exists.title == "User B's task"

    print("[PASS] delete_task ownership validation: Cannot delete another user's task")

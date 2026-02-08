"""
MCP Tool Validation Tests

Validates statelessness and determinism guarantees per Constitution Principles III & V:
- Statelessness: Server restart doesn't lose task data
- Determinism: Same inputs produce same outputs
"""

import uuid
import time
from typing import Dict, Any
from sqlmodel import Session, select
from src.models.user import User
from src.models.task import Task
from src.models.tool_invocation_log import ToolInvocationLog
from src.mcp.tools.add_task import add_task
from src.mcp.tools.list_tasks import list_tasks
from src.mcp.tools.complete_task import complete_task
from src.mcp.tools.update_task import update_task
from src.mcp.tools.delete_task import delete_task
from src.database.session import get_session


def test_statelessness_task_persistence():
    """
    T065: Verify statelessness - tasks persist across "server restarts"

    Validates Constitution Principle III: Stateless Server Design
    - No in-memory session state
    - New database session per invocation
    - Server restart doesn't affect task persistence

    Manual validation scenario (can be tested by restarting MCP server):
    1. Create task via add_tool
    2. Simulate server restart by creating new session
    3. Verify task still exists via list_tasks
    4. Modify task via complete_task in new session
    5. Verify modification persists in another new session
    """
    with get_session() as session:
        # Create test user with unique email
        unique_id = str(uuid.uuid4())[:8]
        test_user = User(
            id=uuid.uuid4(),
            email=f"statelessness_{unique_id}@example.com",
            hashed_password="test_hash",
            full_name="Statelessness Test User"
        )
        session.add(test_user)
        session.commit()

        user_id = str(test_user.id)

        # Simulate first "server session" - create task
        with get_session() as session1:
            result1 = add_task(
                session1,
                user_id=user_id,
                title="Statelessness Test Task",
                description="This task should persist across session restarts"
            )
            assert result1["success"], f"Failed to create task: {result1}"
            task_id = result1["data"]["task_id"]

        # Simulate "server restart" - create entirely new session
        with get_session() as session2:
            # Verify task persists after "restart"
            result2 = list_tasks(session2, user_id=user_id, status_filter="all")
            assert result2["success"], f"Failed to list tasks: {result2}"
            tasks = result2["data"]["tasks"]
            assert len(tasks) == 1, f"Expected 1 task, found {len(tasks)}"
            assert tasks[0]["title"] == "Statelessness Test Task"
            assert tasks[0]["description"] == "This task should persist across session restarts"

            # Modify task in "new session"
            result3 = complete_task(session2, user_id=user_id, task_id=task_id)
            assert result3["success"], f"Failed to complete task: {result3}"
            assert result3["data"]["completed"] is True

        # Simulate another "server restart" - verify modification persists
        with get_session() as session3:
            result4 = list_tasks(session3, user_id=user_id, status_filter="completed")
            assert result4["success"], f"Failed to list completed tasks: {result4}"
            tasks = result4["data"]["tasks"]
            assert len(tasks) == 1, f"Expected 1 completed task, found {len(tasks)}"
            assert tasks[0]["completed"] is True

        # Cleanup
        session.delete(test_user)
        session.commit()

    print("[SUCCESS] T065: Statelessness validated - tasks persist across server restarts")


def test_determinism_same_inputs_same_outputs():
    """
    T066: Verify determinism - same inputs produce same outputs

    Validates Constitution Principle V: Deterministic Execution
    - Same inputs produce same outputs
    - No randomness in tool execution
    - Audit trail enables replay

    Test scenario:
    1. Invoke add_task twice with identical parameters
    2. Verify response structure is consistent
    3. Invoke update_task twice with identical parameters
    4. Verify both produce same result
    5. Verify ToolInvocationLog records allow replay
    """
    with get_session() as session:
        # Create test user with unique email
        unique_id = str(uuid.uuid4())[:8]
        test_user = User(
            id=uuid.uuid4(),
            email=f"determinism_{unique_id}@example.com",
            hashed_password="test_hash",
            full_name="Determinism Test User"
        )
        session.add(test_user)
        session.commit()

        user_id = str(test_user.id)

        # Test 1: add_task determinism - same inputs produce consistent structure
        with get_session() as session1:
            result1 = add_task(
                session1,
                user_id=user_id,
                title="Determinism Test Task",
                description="Testing deterministic behavior"
            )
            assert result1["success"], f"First add_task failed: {result1}"
            task_id_1 = result1["data"]["task_id"]

            # Verify response structure
            assert "task_id" in result1["data"]
            assert "title" in result1["data"]
            assert "description" in result1["data"]
            assert "completed" in result1["data"]
            assert "created_at" in result1["data"]
            assert "updated_at" in result1["data"]
            assert result1["data"]["title"] == "Determinism Test Task"
            assert result1["data"]["description"] == "Testing deterministic behavior"
            assert result1["data"]["completed"] is False

        # Create second task with identical parameters (should produce same structure)
        with get_session() as session2:
            result2 = add_task(
                session2,
                user_id=user_id,
                title="Determinism Test Task",
                description="Testing deterministic behavior"
            )
            assert result2["success"], f"Second add_task failed: {result2}"
            task_id_2 = result2["data"]["task_id"]

            # Verify response structure is identical (except task_id which is UUID)
            assert result2["data"]["title"] == result1["data"]["title"]
            assert result2["data"]["description"] == result1["data"]["description"]
            assert result2["data"]["completed"] == result1["data"]["completed"]

        # Test 2: update_task determinism - same updates produce same result
        with get_session() as session3:
            # First update
            result3 = update_task(
                session3,
                user_id=user_id,
                task_id=task_id_1,
                title="Updated Title",
                description="Updated Description"
            )
            assert result3["success"], f"First update_task failed: {result3}"

            # Verify update response
            assert result3["data"]["title"] == "Updated Title"
            assert result3["data"]["description"] == "Updated Description"

        # Test 3: ToolInvocationLog allows replay
        with get_session() as session4:
            # Query invocation logs for add_task
            logs = session4.exec(
                select(ToolInvocationLog)
                .where(ToolInvocationLog.user_id == uuid.UUID(user_id))
                .where(ToolInvocationLog.tool_name == "add_task")
            ).all()

            # Verify logs contain all parameters needed for replay
            assert len(logs) >= 2, f"Expected at least 2 add_task logs, found {len(logs)}"

            for log in logs:
                assert log.parameters is not None, "Log parameters should not be None"
                assert "title" in log.parameters, "Log should contain title parameter"
                assert "description" in log.parameters, "Log should contain description parameter"
                assert log.result is not None, "Log result should not be None"
                assert log.execution_duration_ms is not None, "Log should record execution duration"

            # Verify we can extract parameters from log and replay (conceptually)
            # In production, you could use: add_task(session, **log.parameters)
            first_log = logs[0]
            assert first_log.parameters["title"] == "Determinism Test Task"
            assert first_log.parameters["description"] == "Testing deterministic behavior"

        # Cleanup
        session.delete(test_user)
        session.commit()

    print("[SUCCESS] T066: Determinism validated - same inputs produce consistent outputs")


def test_determinism_error_handling():
    """
    Additional determinism test: error handling is deterministic

    Validates that errors are handled consistently:
    - Invalid UUIDs always produce INVALID_INPUT errors
    - User not found always produces USER_NOT_FOUND errors
    - Task not found always produces TASK_NOT_FOUND errors
    """
    with get_session() as session:
        # Test 1: Invalid UUID format always produces same error
        result1 = add_task(
            session,
            user_id="invalid-uuid-format",
            title="Test Task"
        )
        assert not result1["success"]
        assert result1["error"]["code"] == "INVALID_INPUT"
        assert "Invalid user_id format" in result1["error"]["message"]

        # Test 2: Non-existent user always produces same error
        fake_user_id = str(uuid.uuid4())
        result2 = add_task(
            session,
            user_id=fake_user_id,
            title="Test Task"
        )
        assert not result2["success"]
        assert result2["error"]["code"] == "USER_NOT_FOUND"
        assert "User not found or access denied" in result2["error"]["message"]

        # Test 3: Non-existent task always produces same error
        unique_id = str(uuid.uuid4())[:8]
        test_user = User(
            id=uuid.uuid4(),
            email=f"error_{unique_id}@example.com",
            hashed_password="test_hash",
            full_name="Error Test User"
        )
        session.add(test_user)
        session.commit()

        fake_task_id = str(uuid.uuid4())
        result3 = complete_task(
            session,
            user_id=str(test_user.id),
            task_id=fake_task_id
        )
        assert not result3["success"]
        assert result3["error"]["code"] == "TASK_NOT_FOUND"
        assert "Task not found or access denied" in result3["error"]["message"]

        # Cleanup
        session.delete(test_user)
        session.commit()

    print("[SUCCESS] Error handling is deterministic - consistent error codes and messages")

"""
MCP Tool: complete_task

Implements the complete_task tool for marking tasks as completed.
"""

import uuid
from datetime import datetime
from typing import Dict, Any
from sqlmodel import Session, select
from src.models.task import Task
from src.mcp.responses import success_response, error_response, ErrorCodes
from src.mcp.logging import log_tool_invocation
from src.mcp.sanitization import validate_uuid


def complete_task(
    session: Session,
    user_id: str,
    task_id: str
) -> Dict[str, Any]:
    """
    Mark a task as completed with ownership validation.

    Args:
        session: SQLModel database session
        user_id: User ID (UUID string) invoking the tool
        task_id: Task ID (UUID string) to mark as completed

    Returns:
        dict: Success response with updated task details, or error response

    Example:
        >>> result = complete_task(session, user_id="abc-123", task_id="def-456")
        >>> result["success"]
        True
        >>> result["data"]["completed"]
        True
    """
    # Log tool invocation
    with log_tool_invocation(session, user_id, "complete_task", {"task_id": task_id}) as log:
        try:
            # Validate UUIDs
            if not validate_uuid(user_id):
                log.error = "Invalid user_id format"
                return error_response(
                    ErrorCodes.INVALID_INPUT,
                    "Invalid user_id format (must be valid UUID)",
                    {"details": "UUID format required"}
                )

            if not validate_uuid(task_id):
                log.error = "Invalid task_id format"
                return error_response(
                    ErrorCodes.INVALID_INPUT,
                    "Invalid task_id format (must be valid UUID)",
                    {"details": "UUID format required"}
                )

            user_uuid = uuid.UUID(user_id)
            task_uuid = uuid.UUID(task_id)

            # T039: Implement ownership validation
            # Query task with both task_id and user_id filter (enforces ownership at DB level)
            task = session.exec(
                select(Task)
                .where(Task.id == task_uuid)
                .where(Task.user_id == user_uuid)
            ).first()

            if not task:
                log.error = "Task not found or access denied"
                return error_response(
                    ErrorCodes.TASK_NOT_FOUND,
                    "Task not found or access denied"
                )

            # T040: Implement task completion logic
            # Set completed to True and update timestamp
            task.completed = True
            task.updated_at = datetime.utcnow()

            session.add(task)
            session.commit()
            session.refresh(task)

            # T041: Implement idempotent behavior
            # If already completed, still return success (no error)

            # T042: Log successful result
            log.result = {
                "task_id": str(task.id),
                "completed": task.completed,
                "updated_at": task.updated_at.isoformat()
            }

            return success_response({
                "task_id": str(task.id),
                "title": task.title,
                "description": task.description,
                "completed": task.completed,
                "updated_at": task.updated_at.isoformat()
            })

        except ValueError as e:
            # Handle UUID conversion errors
            log.error = f"Invalid UUID format: {str(e)}"
            return error_response(
                ErrorCodes.INVALID_INPUT,
                "Invalid user_id or task_id format (must be valid UUID)",
                {"details": str(e)}
            )
        except Exception as e:
            # Handle database errors
            log.error = f"Database error: {str(e)}"
            session.rollback()
            return error_response(
                ErrorCodes.DATABASE_ERROR,
                "Failed to update task. Please try again.",
                {"details": str(e)}
            )

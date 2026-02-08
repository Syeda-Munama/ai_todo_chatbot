"""
MCP Tool: delete_task

Implements the delete_task tool for permanently removing tasks.
"""

import uuid
from typing import Dict, Any
from sqlmodel import Session, select
from src.models.task import Task
from src.mcp.responses import success_response, error_response, ErrorCodes
from src.mcp.logging import log_tool_invocation
from src.mcp.sanitization import validate_uuid


def delete_task(
    session: Session,
    user_id: str,
    task_id: str
) -> Dict[str, Any]:
    """
    Permanently delete a task with ownership validation.

    Args:
        session: SQLModel database session
        user_id: User ID (UUID string) invoking the tool
        task_id: Task ID (UUID string) to delete

    Returns:
        dict: Success response with deletion confirmation, or error response

    Example:
        >>> result = delete_task(session, user_id="abc-123", task_id="def-456")
        >>> result["success"]
        True
        >>> result["data"]["message"]
        "Task deleted successfully"
    """
    # Log tool invocation
    with log_tool_invocation(session, user_id, "delete_task", {"task_id": task_id}) as log:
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

            # T057: Implement ownership validation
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

            # Store task_id for response before deletion
            deleted_task_id = str(task.id)
            task_title = task.title

            # T058: Implement task deletion logic
            session.delete(task)
            session.commit()

            # T059: Log successful result
            log.result = {
                "task_id": deleted_task_id,
                "task_title": task_title,
                "deleted": True
            }

            return success_response({
                "message": "Task deleted successfully",
                "task_id": deleted_task_id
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
                "Failed to delete task. Please try again.",
                {"details": str(e)}
            )

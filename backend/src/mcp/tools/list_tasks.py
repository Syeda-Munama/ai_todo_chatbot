"""
MCP Tool: list_tasks

Implements the list_tasks tool for retrieving user tasks with enforced isolation.
"""

import uuid
from typing import Dict, Any, Optional
from sqlmodel import Session, select
from src.models.user import User
from src.models.task import Task
from src.mcp.responses import success_response, error_response, ErrorCodes
from src.mcp.logging import log_tool_invocation
from src.mcp.sanitization import validate_uuid


def list_tasks(
    session: Session,
    user_id: str,
    status_filter: str = "all"
) -> Dict[str, Any]:
    """
    List all tasks for a specific user with enforced user isolation.

    Args:
        session: SQLModel database session
        user_id: User ID (UUID string) whose tasks to list
        status_filter: Optional filter by completion status ("all", "active", "completed")

    Returns:
        dict: Success response with list of tasks, or error response

    Example:
        >>> result = list_tasks(session, user_id="abc-123", status_filter="active")
        >>> result["success"]
        True
        >>> len(result["data"]["tasks"])
        5
    """
    # Log tool invocation
    with log_tool_invocation(session, user_id, "list_tasks", {"status_filter": status_filter}) as log:
        try:
            # Validate user_id format
            if not validate_uuid(user_id):
                log.error = "Invalid user_id format"
                return error_response(
                    ErrorCodes.INVALID_INPUT,
                    "Invalid user_id format (must be valid UUID)",
                    {"details": "UUID format required"}
                )

            user_uuid = uuid.UUID(user_id)

            # T030: Implement user isolation enforcement
            # Query tasks filtered by user_id at database level
            query = select(Task).where(Task.user_id == user_uuid)

            # T031: Implement status filtering logic
            if status_filter == "active":
                query = query.where(Task.completed == False)
            elif status_filter == "completed":
                query = query.where(Task.completed == True)
            elif status_filter != "all":
                log.error = f"Invalid status_filter: {status_filter}"
                return error_response(
                    ErrorCodes.INVALID_INPUT,
                    "Invalid status_filter. Must be 'all', 'active', or 'completed'",
                    {"allowed_values": ["all", "active", "completed"]}
                )

            # T032: Implement task retrieval logic
            tasks = session.exec(query).all()

            # Build response with all task details
            tasks_data = []
            for task in tasks:
                tasks_data.append({
                    "task_id": str(task.id),
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed,
                    "created_at": task.created_at.isoformat() if task.created_at else None,
                    "updated_at": task.updated_at.isoformat() if task.updated_at else None
                })

            # T033: Log successful result
            log.result = {
                "task_count": len(tasks_data),
                "status_filter": status_filter
            }

            # T034: Return success response
            return success_response({
                "tasks": tasks_data,
                "count": len(tasks_data)
            })

        except ValueError as e:
            # Handle UUID conversion errors
            log.error = f"Invalid UUID format: {str(e)}"
            return error_response(
                ErrorCodes.INVALID_INPUT,
                "Invalid user_id format (must be valid UUID)",
                {"details": str(e)}
            )
        except Exception as e:
            # Handle database errors
            log.error = f"Database error: {str(e)}"
            session.rollback()
            return error_response(
                ErrorCodes.DATABASE_ERROR,
                "Failed to retrieve tasks. Please try again.",
                {"details": str(e)}
            )

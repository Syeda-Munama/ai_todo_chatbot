"""
MCP Tool: add_task

Implements the add_task tool for creating new tasks on behalf of users.
"""

import uuid
from datetime import datetime
from typing import Dict, Any, Optional
from sqlmodel import Session, select
from src.models.user import User
from src.models.task import Task
from src.mcp.responses import success_response, error_response, ErrorCodes
from src.mcp.logging import log_tool_invocation
from src.mcp.sanitization import sanitize_task_title, sanitize_task_description, validate_uuid


def add_task(
    session: Session,
    user_id: str,
    title: str,
    description: Optional[str] = None
) -> Dict[str, Any]:
    """
    Create a new task for the authenticated user.

    Args:
        session: SQLModel database session
        user_id: User ID (UUID string) who owns the task
        title: Task title (1-255 characters, required)
        description: Optional task description (max 1000 characters)

    Returns:
        dict: Success response with task_id and task details, or error response

    Example:
        >>> result = add_task(session, user_id="abc-123", title="Buy groceries", description="Milk, eggs")
        >>> result["success"]
        True
        >>> result["data"]["task_id"]
        "f47ac10b-58cc-4372-a567-0e02b2c3d479"
    """
    # Log tool invocation
    with log_tool_invocation(session, user_id, "add_task", {"title": title, "description": description}) as log:
        try:
            # T021: Implement user_id validation
            if not validate_uuid(user_id):
                log.error = "Invalid user_id format"
                return error_response(
                    ErrorCodes.INVALID_INPUT,
                    "Invalid user_id format (must be valid UUID)",
                    {"details": "UUID format required"}
                )

            user_uuid = uuid.UUID(user_id)
            user = session.get(User, user_uuid)
            if not user:
                log.error = "User not found"
                return error_response(
                    ErrorCodes.USER_NOT_FOUND,
                    "User not found or access denied"
                )

            # T022 & T064: Implement title validation and sanitization
            sanitized_title = sanitize_task_title(title)
            if not sanitized_title:
                log.error = "Title is required and must be non-empty"
                return error_response(
                    ErrorCodes.VALIDATION_FAILED,
                    "Title is required and must be between 1 and 255 characters",
                    {"field": "title", "constraint": "minLength"}
                )

            # T064: Sanitize description if provided
            sanitized_description = sanitize_task_description(description) if description else None

            # Validate description length if provided
            if sanitized_description and len(sanitized_description) > 1000:
                log.error = "Description exceeds maximum length"
                return error_response(
                    ErrorCodes.VALIDATION_FAILED,
                    "Description must be at most 1000 characters",
                    {"field": "description", "constraint": "maxLength"}
                )

            # T023: Implement task creation logic
            current_time = datetime.utcnow()
            task = Task(
                id=uuid.uuid4(),
                user_id=user_uuid,
                title=sanitized_title,  # Use sanitized title
                description=sanitized_description,  # Use sanitized description
                completed=False,
                created_at=current_time,
                updated_at=current_time
            )

            session.add(task)
            session.commit()
            session.refresh(task)

            # T024: Log successful result
            log.result = {
                "task_id": str(task.id),
                "title": task.title,
                "description": task.description,
                "completed": task.completed
            }

            return success_response({
                "task_id": str(task.id),
                "title": task.title,
                "description": task.description,
                "completed": task.completed,
                "created_at": task.created_at.isoformat(),
                "updated_at": task.updated_at.isoformat()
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
                "Failed to create task. Please try again.",
                {"details": str(e)}
            )

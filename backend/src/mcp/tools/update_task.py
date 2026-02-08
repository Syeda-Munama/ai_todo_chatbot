"""
MCP Tool: update_task

Implements the update_task tool for modifying task title and/or description.
"""

import uuid
from datetime import datetime
from typing import Dict, Any, Optional
from sqlmodel import Session, select
from src.models.task import Task
from src.mcp.responses import success_response, error_response, ErrorCodes
from src.mcp.logging import log_tool_invocation
from src.mcp.sanitization import validate_uuid, sanitize_task_title, sanitize_task_description


def update_task(
    session: Session,
    user_id: str,
    task_id: str,
    title: Optional[str] = None,
    description: Optional[str] = None
) -> Dict[str, Any]:
    """
    Update task title and/or description with ownership validation.

    Args:
        session: SQLModel database session
        user_id: User ID (UUID string) invoking the tool
        task_id: Task ID (UUID string) to update
        title: New task title (optional, 1-255 characters if provided)
        description: New task description (optional, max 1000 characters or null to clear)

    Returns:
        dict: Success response with updated task details, or error response

    Example:
        >>> result = update_task(session, user_id="abc-123", task_id="def-456", title="New title")
        >>> result["success"]
        True
        >>> result["data"]["title"]
        "New title"
    """
    # Log tool invocation
    with log_tool_invocation(session, user_id, "update_task", {
        "task_id": task_id,
        "title": title,
        "description": description
    }) as log:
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

            # Validate at least one field is provided
            if title is None and description is None:
                log.error = "No fields to update"
                return error_response(
                    ErrorCodes.VALIDATION_FAILED,
                    "At least one field (title or description) must be provided",
                    {"allowed_fields": ["title", "description"]}
                )

            # T048: Implement ownership validation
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

            # T049: Implement partial update logic
            # Update only provided fields
            updated = False

            if title is not None:
                # T050 & T064: Implement field validation and sanitization
                sanitized_title = sanitize_task_title(title)
                if not sanitized_title:
                    log.error = "Title cannot be empty"
                    return error_response(
                        ErrorCodes.VALIDATION_FAILED,
                        "Title is required and must be between 1 and 255 characters",
                        {"field": "title", "constraint": "minLength"}
                    )

                # Update title
                task.title = sanitized_title
                updated = True

            if description is not None:
                # T064: Sanitize and validate description
                sanitized_description = sanitize_task_description(description)
                if sanitized_description is not None and len(sanitized_description) > 1000:
                    log.error = "Description exceeds maximum length"
                    return error_response(
                        ErrorCodes.VALIDATION_FAILED,
                        "Description must be at most 1000 characters",
                        {"field": "description", "constraint": "maxLength"}
                    )

                # Update description (can be set to null to clear)
                task.description = sanitized_description
                updated = True

            # Only commit if something actually changed
            if updated:
                task.updated_at = datetime.utcnow()
                session.add(task)
                session.commit()
                session.refresh(task)

                # T051: Log successful result
                log.result = {
                    "task_id": str(task.id),
                    "updated_fields": list(filter(lambda x: x is not None, [title, description])),
                    "updated_at": task.updated_at.isoformat()
                }

                return success_response({
                    "task_id": str(task.id),
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed,
                    "updated_at": task.updated_at.isoformat()
                })
            else:
                # No changes made
                log.result = {"task_id": str(task.id), "updated": False}
                return success_response({
                    "task_id": str(task.id),
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed,
                    "updated_at": task.updated_at.isoformat(),
                    "note": "No changes were made"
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

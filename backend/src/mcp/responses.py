"""
Standardized response builders for MCP tools.

Provides consistent success and error response formats across all MCP tools.
"""


def success_response(data: dict) -> dict:
    """
    Build a standardized success response.

    Args:
        data: Response data to include in the success response

    Returns:
        dict: Success response in format {success: true, data: {...}}

    Example:
        >>> success_response({"task_id": "abc-123", "title": "My Task"})
        {"success": True, "data": {"task_id": "abc-123", "title": "My Task"}}
    """
    return {
        "success": True,
        "data": data
    }


def error_response(code: str, message: str, details: dict = None) -> dict:
    """
    Build a standardized error response.

    Args:
        code: Error code (e.g., "VALIDATION_FAILED", "TASK_NOT_FOUND")
        message: Human-readable error message
        details: Optional additional error context

    Returns:
        dict: Error response in format {success: false, error: {...}}

    Example:
        >>> error_response("TASK_NOT_FOUND", "Task not found or access denied")
        {"success": False, "error": {"code": "TASK_NOT_FOUND", "message": "Task not found or access denied", "details": {}}}
    """
    return {
        "success": False,
        "error": {
            "code": code,
            "message": message,
            "details": details or {}
        }
    }


# Common error codes for consistency
class ErrorCodes:
    """Standard error codes for MCP tools."""

    # Validation errors (400-level)
    VALIDATION_FAILED = "VALIDATION_FAILED"
    INVALID_INPUT = "INVALID_INPUT"

    # Authorization errors (403-level)
    ACCESS_DENIED = "ACCESS_DENIED"

    # Not found errors (404-level)
    USER_NOT_FOUND = "USER_NOT_FOUND"
    TASK_NOT_FOUND = "TASK_NOT_FOUND"

    # Server errors (500-level)
    DATABASE_ERROR = "DATABASE_ERROR"
    INTERNAL_ERROR = "INTERNAL_ERROR"

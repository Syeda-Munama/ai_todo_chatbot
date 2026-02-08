"""
Input Sanitization Utilities

Provides helper functions for sanitizing user input to prevent
injection attacks and handle special characters/Unicode properly.
"""

import re
from typing import Optional


def sanitize_string(input_str: str, max_length: Optional[int] = None) -> str:
    """
    Sanitize string input by removing dangerous characters and limiting length.

    This function:
    - Removes null bytes and control characters (except newline, tab)
    - Strips leading/trailing whitespace
    - Optionally enforces max length
    - Preserves Unicode characters

    Args:
        input_str: String to sanitize
        max_length: Optional maximum length to enforce

    Returns:
        str: Sanitized string

    Example:
        >>> sanitize_string("  Test task\\x00  ")
        "Test task"
        >>> sanitize_string("Task with emoji 😀", 100)
        "Task with emoji 😀"
    """
    if not input_str:
        return ""

    # Remove null bytes and control characters (except \n, \r, \t)
    # This prevents injection attacks while preserving legitimate characters
    sanitized = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f]', '', input_str)

    # Strip leading/trailing whitespace
    sanitized = sanitized.strip()

    # Enforce max length if specified
    if max_length and len(sanitized) > max_length:
        sanitized = sanitized[:max_length].rstrip()

    return sanitized


def validate_uuid(uuid_str: str) -> bool:
    """
    Validate that a string is a valid UUID format.

    Args:
        uuid_str: String to validate

    Returns:
        bool: True if valid UUID format, False otherwise

    Example:
        >>> validate_uuid("f47ac10b-58cc-4372-a567-0e02b2c3d479")
        True
        >>> validate_uuid("invalid-uuid")
        False
    """
    uuid_pattern = re.compile(
        r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$',
        re.IGNORECASE
    )
    return bool(uuid_pattern.match(uuid_str))


def sanitize_task_title(title: str) -> str:
    """
    Sanitize task title specifically.

    Ensures title is safe, properly formatted, and within limits.

    Args:
        title: Raw task title from user input

    Returns:
        str: Sanitized task title

    Example:
        >>> sanitize_task_title("  Buy groceries \\x00  ")
        "Buy groceries"
    """
    # Apply general sanitization
    sanitized = sanitize_string(title, max_length=255)

    # Additional task-specific sanitization
    # Remove excessive whitespace
    sanitized = re.sub(r'\s+', ' ', sanitized)

    return sanitized


def sanitize_task_description(description: Optional[str]) -> Optional[str]:
    """
    Sanitize task description specifically.

    Preserves formatting while ensuring safety.

    Args:
        description: Raw task description from user input (can be None or empty)

    Returns:
        str: Sanitized task description, or None if input was None

    Example:
        >>> sanitize_task_description("  Detailed info \\x00  ")
        "Detailed info"
        >>> sanitize_task_description(None)
        None
    """
    if description is None:
        return None

    if not description.strip():
        return None

    # Apply general sanitization
    sanitized = sanitize_string(description, max_length=1000)

    # Preserve line breaks but collapse other whitespace
    sanitized = re.sub(r'[ \t]+', ' ', sanitized)

    return sanitized if sanitized else None

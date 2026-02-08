"""
Tool invocation logging for audit trail.

Provides context manager for logging all MCP tool invocations
to ToolInvocationLog table per Constitution Principle VII.
"""

import time
from contextlib import contextmanager
from typing import Dict, Any, Optional
from sqlmodel import Session
from src.models.tool_invocation_log import ToolInvocationLog
import uuid


@contextmanager
def log_tool_invocation(
    session: Session,
    user_id: str,
    tool_name: str,
    params: dict
):
    """
    Context manager for logging MCP tool execution.

    Logs tool invocation start/end to ToolInvocationLog table,
    including execution duration and success/failure status.

    Args:
        session: SQLModel database session
        user_id: User ID (UUID string) invoking the tool
        tool_name: Name of the tool being invoked
        params: Parameters passed to the tool

    Yields:
        ToolInvocationLog: Log entry for caller to optionally update

    Example:
        >>> with log_tool_invocation(session, user_id, "add_task", {"title": "Test"}) as log:
        ...     # Execute tool logic
        ...     result = create_task(...)
        ...     log.result = result
        ... # Session committed automatically, execution duration logged
    """
    start_time = time.time()
    log_entry = ToolInvocationLog(
        user_id=uuid.UUID(user_id),
        tool_name=tool_name,
        parameters=params
    )
    session.add(log_entry)

    try:
        yield log_entry
        # Success: Record result and execution duration
        log_entry.execution_duration_ms = int((time.time() - start_time) * 1000)
        session.commit()
    except Exception as e:
        # Failure: Record error and execution duration
        log_entry.error = str(e)
        log_entry.execution_duration_ms = int((time.time() - start_time) * 1000)
        session.commit()
        # Re-raise exception for caller to handle
        raise

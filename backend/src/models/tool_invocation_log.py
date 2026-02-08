from sqlmodel import SQLModel, Field, Column
from typing import Optional, Dict, Any
from sqlalchemy import JSON
import uuid
from datetime import datetime


class ToolInvocationLog(SQLModel, table=True):
    """
    Audit trail for MCP tool invocations.
    Enables traceability of agent behavior per Constitution Principle VII.

    Attributes:
        id: Unique log entry identifier
        timestamp: When the tool was invoked
        user_id: User who invoked the tool
        tool_name: Name of the tool that was invoked
        parameters: Parameters passed to the tool (JSON)
        result: Return value from successful tool execution (JSON, optional)
        error: Error message if tool execution failed (optional)
        execution_duration_ms: Tool execution time in milliseconds (optional)
    """
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    timestamp: datetime = Field(default_factory=datetime.utcnow, index=True)
    user_id: uuid.UUID = Field(foreign_key="user.id", index=True)
    tool_name: str = Field(max_length=100, index=True)
    parameters: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    result: Optional[Dict[str, Any]] = Field(default=None, sa_column=Column(JSON))
    error: Optional[str] = Field(default=None)
    execution_duration_ms: Optional[int] = Field(default=None)

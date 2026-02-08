"""
ToolCall Entity

Represents an MCP tool invocation triggered by the AI agent.
"""

from sqlmodel import SQLModel, Field
from typing import Optional, Dict, Any
from sqlalchemy import Column, JSON
from datetime import datetime
import uuid


class ToolCall(SQLModel, table=True):
    """
    MCP tool invocation for audit trail.

    Represents an MCP tool invocation triggered by the AI agent.
    Stored for transparency and debugging per Constitution Principle VII.

    Attributes:
        id: Unique tool call identifier (UUID)
        message_id: Assistant message that triggered this tool call (UUID, foreign key)
        tool_name: Name of the MCP tool that was called
        parameters: Parameters passed to the tool (JSON)
        result: Result returned from the tool (JSON, optional)
        execution_duration_ms: Tool execution time in milliseconds (optional)
        created_at: Timestamp when tool was called

    Relationships:
        - Belongs to: Message (many-to-one)
        - Belongs to: Conversation (through message)
        - Belongs to: User (through conversation and message)
    """

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    message_id: uuid.UUID = Field(foreign_key="message.id", index=True)
    tool_name: str = Field(max_length=100)
    parameters: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    result: Optional[Dict[str, Any]] = Field(default=None, sa_column=Column(JSON))
    execution_duration_ms: Optional[int] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)

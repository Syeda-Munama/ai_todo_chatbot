"""
Message Entity

Represents a single exchange in a conversation.
"""

from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum
import uuid


class MessageRole(str, Enum):
    """Message role enum"""
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class Message(SQLModel, table=True):
    """
    Individual message in a conversation.

    Represents a single exchange in a conversation (user message, assistant response, or tool call).

    Attributes:
        id: Unique message identifier (UUID)
        conversation_id: Conversation this message belongs to (UUID, foreign key)
        role: Message role - "user", "assistant", or "tool"
        content: Message content (text for user/assistant, JSON for tool calls)
        created_at: Timestamp when message was created
        openai_message_id: OpenAI message ID for API sync (optional)

    Relationships:
        - Belongs to: Conversation (many-to-one)
        - Has many: ToolCall (one-to-many, for role="tool" messages)
    """

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    conversation_id: uuid.UUID = Field(foreign_key="conversation.id", index=True)
    role: MessageRole = Field(default=MessageRole.USER)
    content: str = Field(min_length=1)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    openai_message_id: Optional[str] = Field(default=None)

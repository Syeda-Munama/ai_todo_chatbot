"""
Conversation Entity

Represents a chat session between a user and the AI agent.
"""

from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime
import uuid


class Conversation(SQLModel, table=True):
    """
    Chat session belonging to a user.

    Represents a conversation session between a user and the AI agent.
    Each conversation is owned by a single user and contains multiple messages.

    Attributes:
        id: Unique conversation identifier (UUID)
        user_id: User who owns this conversation (UUID, foreign key to User)
        openai_thread_id: OpenAI thread ID for API integration (optional, set on first OpenAI call)
        created_at: Timestamp when conversation was created
        updated_at: Timestamp of last activity in conversation

    Relationships:
        - Belongs to: User (many-to-one)
        - Has many: Message (one-to-many)
        - Has many: ToolCall (one-to-many, through messages)
    """

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="user.id", index=True)
    openai_thread_id: Optional[str] = Field(default=None, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

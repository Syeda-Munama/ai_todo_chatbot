"""
Message Service

Business logic for managing conversation messages and history.
"""

import uuid
from typing import List, Optional
from sqlmodel import Session, select
from src.models.message import Message, MessageRole
from datetime import datetime


def save_message(
    session: Session,
    conversation_id: uuid.UUID,
    role: MessageRole,
    content: str,
    openai_message_id: Optional[str] = None
) -> Message:
    """
    Save a message to the database.

    Args:
        session: Database session
        conversation_id: Conversation ID
        role: Message role (user/assistant/tool)
        content: Message content
        openai_message_id: Optional OpenAI message ID for API sync

    Returns:
        Message: The saved message

    Example:
        >>> msg = save_message(session, conv_id, MessageRole.USER, "Show my tasks")
        >>> msg.id
        UUID('...')
    """
    message = Message(
        id=uuid.uuid4(),
        conversation_id=conversation_id,
        role=role,
        content=content,
        created_at=datetime.utcnow(),
        openai_message_id=openai_message_id
    )

    session.add(message)
    session.commit()
    session.refresh(message)

    return message


def get_conversation_history(
    session: Session,
    conversation_id: uuid.UUID,
    limit: Optional[int] = 50
) -> List[Message]:
    """
    Retrieve conversation history in chronological order (T059).

    Enforces maximum limit to prevent exceeding OpenAI context window.

    Args:
        session: Database session
        conversation_id: Conversation ID
        limit: Maximum number of messages to retrieve (default 50, max 100)

    Returns:
        List[Message]: Messages in chronological order (oldest first)

    Example:
        >>> history = get_conversation_history(session, conv_id, limit=10)
        >>> len(history)
        5
    """
    # Enforce maximum limit to prevent context window overflow (T059)
    MAX_LIMIT = 100
    if limit is None or limit > MAX_LIMIT:
        limit = MAX_LIMIT

    messages = session.exec(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at)
        .limit(limit)
    ).all()

    return messages

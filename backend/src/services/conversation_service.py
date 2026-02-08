"""
Conversation Service

Business logic for managing chat conversations.
"""

import uuid
import logging
from typing import Optional
from sqlmodel import Session, select
from src.models.conversation import Conversation
from datetime import datetime

# Configure logging (T062)
logger = logging.getLogger(__name__)


def get_or_create_conversation(
    session: Session,
    user_id: uuid.UUID,
    conversation_id: Optional[uuid.UUID] = None
) -> Conversation:
    """
    Fetch existing conversation or create a new one (FR-006).

    Args:
        session: Database session
        user_id: User ID who owns the conversation
        conversation_id: Optional conversation ID to fetch existing conversation

    Returns:
        Conversation: The fetched or newly created conversation

    Example:
        >>> conv = get_or_create_conversation(session, user_id=uuid.uuid4())
        >>> conv.id
        UUID('...')
    """
    if conversation_id:
        # Fetch existing conversation
        conversation = session.get(Conversation, conversation_id)
        if conversation and conversation.user_id == user_id:
            # Update timestamp
            conversation.updated_at = datetime.utcnow()
            session.add(conversation)
            session.commit()
            session.refresh(conversation)
            logger.info(f"Conversation retrieved: {conversation.id} for user {user_id}")  # T062
            return conversation
        else:
            # Conversation doesn't exist or belongs to different user
            logger.warning(f"Conversation access denied: {conversation_id} for user {user_id}")  # T062
            raise ValueError("Conversation not found or access denied")

    # Create new conversation
    conversation = Conversation(
        user_id=user_id,
        openai_thread_id=None,  # Will be set on first OpenAI API call
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )

    session.add(conversation)
    session.commit()
    session.refresh(conversation)

    logger.info(f"New conversation created: {conversation.id} for user {user_id}")  # T062

    return conversation

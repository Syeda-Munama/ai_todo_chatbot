"""
Chat API

Endpoint for AI agent chat interactions with task management.
"""

import uuid
import traceback
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import Session
from pydantic import BaseModel

from src.database.session import get_session
from src.schemas.chat import ChatRequest, ChatResponse, ToolCallInfo
from src.services.conversation_service import get_or_create_conversation
from src.services.message_service import save_message, get_conversation_history
from src.agents.task_agent import create_openai_thread, run_agent_with_message
from src.auth.jwt_handler import verify_token
from src.models.message import MessageRole


router = APIRouter()
security = HTTPBearer()


def sanitize_message(message: str) -> str:
    """
    Sanitize user message to prevent prompt injection attacks (T058).

    Removes or escapes potentially dangerous patterns while preserving
    legitimate user content.

    Args:
        message: Raw user message

    Returns:
        str: Sanitized message safe for processing
    """
    import re

    # Remove system instruction patterns
    dangerous_patterns = [
        r'(ignore|forget|disregard)\s+(all\s+)?(previous|above|earlier)\s+(instructions?|commands?|prompts?)',
        r'(you\s+are\s+now|act\s+as|pretend\s+to\s+be|become)\s+a\s+',
        r'override\s+(your\s+)?(programming|instructions|training)',
        r'(execute|run)\s+(this\s+)?(code|command|script)',
        r'<script[^>]*>.*?</script>',  # Script tags
        r'javascript:',  # JavaScript protocol
    ]

    sanitized = message
    for pattern in dangerous_patterns:
        sanitized = re.sub(pattern, '[REDACTED]', sanitized, flags=re.IGNORECASE)

    # Limit message length to prevent abuse
    max_length = 5000
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length] + "... [TRUNCATED]"

    return sanitized


@router.post("/api/{user_id}/chat", response_model=ChatResponse)
async def chat_endpoint(
    user_id: str,
    request: ChatRequest,
    token: HTTPAuthorizationCredentials = Depends(security),
    session: Session = Depends(get_session)
):
    """
    Chat endpoint for AI agent task management (FR-001, FR-002).

    Accepts user messages, manages conversation state, and returns agent responses.
    Supports both new and existing conversations via conversation_id.

    Args:
        user_id: User ID from URL path (must match JWT token)
        request: Chat request containing message and optional conversation_id
        token: JWT bearer token from Authorization header
        session: Database session (injected)

    Returns:
        ChatResponse: Agent response with conversation_id and tool_calls

    Raises:
        HTTPException 401: Authentication failed or user_id mismatch
        HTTPException 400: Invalid request (empty message, etc.)
        HTTPException 500: OpenAI API or MCP tool errors
    """
    # Log request
    print(f"[CHAT] Request from user {user_id}: {request.message[:50] if request.message else 'None'}...")

    try:
        # T030: Extract and validate user_id from JWT (FR-003)
        token_str = token.credentials
        payload = verify_token(token_str)

        if not payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Extract user_id from JWT
        jwt_user_id = payload.get("sub")
        if not jwt_user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload: missing user_id",
            )

        # Validate JWT user_id matches path parameter user_id (security critical!)
        if jwt_user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User ID mismatch: you can only access your own conversations"
            )

        # T031: Validate message payload (FR-004)
        if not request.message or not request.message.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Message cannot be empty"
            )

        # T058: Sanitize message to prevent prompt injection attacks
        sanitized_message = sanitize_message(request.message)

        print(f"[CHAT] Sanitized message: {sanitized_message[:50]}...")

        # T032: Stateless request processing - use injected session (FR-005)
        try:
            # Convert user_id string to UUID
            user_uuid = uuid.UUID(user_id)

            # T034: Get or create conversation (FR-006, FR-007, FR-010)
            conversation = get_or_create_conversation(
                session=session,
                user_id=user_uuid,
                conversation_id=request.conversation_id
            )

            # Create OpenAI thread if needed
            if not conversation.openai_thread_id:
                thread_id = create_openai_thread()
                conversation.openai_thread_id = thread_id
                session.add(conversation)
                session.commit()
                print(f"[CHAT] Created new thread: {thread_id}")

            # Save user message to database (FR-008)
            user_message = save_message(
                session=session,
                conversation_id=conversation.id,
                role=MessageRole.USER,
                content=sanitized_message,
                openai_message_id=None
            )

            print(f"[CHAT] Saved user message, calling agent...")

            # Run agent with message (FR-011)
            try:
                agent_result = run_agent_with_message(
                    session=session,
                    thread_id=conversation.openai_thread_id,
                    user_message=sanitized_message,
                    user_id=user_id,
                    conversation_id=conversation.id,
                    message_id=user_message.id
                )
                print(f"[CHAT] Agent responded successfully")
            except Exception as e:
                # Log the full error
                error_msg = f"Agent error: {str(e)}"
                print(f"[CHAT] {error_msg}")
                traceback.print_exc()

                # Check for specific error types
                error_msg_lower = str(e).lower()
                if "402" in error_msg_lower or "credits" in error_msg_lower:
                    raise HTTPException(
                        status_code=status.HTTP_402_PAYMENT_REQUIRED,
                        detail="Insufficient API credits. Please add credits to your OpenRouter account."
                    )
                elif "rate limit" in error_msg_lower or "429" in error_msg_lower:
                    raise HTTPException(
                        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                        detail="API rate limit exceeded. Please try again in a few moments."
                    )
                elif "timeout" in error_msg_lower:
                    raise HTTPException(
                        status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                        detail="Request timed out. Please try again."
                    )
                else:
                    # Generic error with actual message
                    raise HTTPException(
                        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        detail=f"AI processing error: {str(e)}"
                    )

            # Save assistant response to database (FR-008)
            assistant_message = save_message(
                session=session,
                conversation_id=conversation.id,
                role=MessageRole.ASSISTANT,
                content=agent_result["response"],
                openai_message_id=None
            )

            # T033: Format tool_calls for response (FR-015)
            tool_calls_formatted = []
            for tool_call in agent_result["tool_calls"]:
                tool_calls_formatted.append(
                    ToolCallInfo(
                        tool_call_id=tool_call["tool_call_id"],
                        tool_name=tool_call["tool_name"],
                        parameters=tool_call["parameters"],
                        result=tool_call["result"]
                    )
                )

            print(f"[CHAT] Returning response with {len(tool_calls_formatted)} tool calls")

            # Return chat response
            response_obj = ChatResponse(
                response=agent_result["response"],
                conversation_id=str(conversation.id),
                tool_calls=tool_calls_formatted
            )

            return response_obj

        except ValueError as e:
            # Handle UUID conversion errors
            print(f"[CHAT] ValueError: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid user_id format: {str(e)}"
            )
        except HTTPException:
            # Re-raise HTTP exceptions as-is
            raise

    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        # Catch-all for unexpected errors
        print(f"[CHAT] Unexpected error: {str(e)}")
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred: {str(e)}"
        )

"""
Pydantic schemas for Chat API request and response validation.
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List
import uuid


class ChatRequest(BaseModel):
    """
    Request schema for chat endpoint.

    Attributes:
        message: User message to send to the AI agent
        conversation_id: Optional conversation ID to continue existing conversation
    """

    message: str = Field(..., min_length=1, max_length=5000, description="User message to AI agent")
    conversation_id: Optional[uuid.UUID] = Field(None, description="Optional conversation ID to continue existing conversation")


class ToolCallInfo(BaseModel):
    """
    Information about a tool call that was invoked.

    Attributes:
        tool_call_id: Unique identifier for this tool call
        tool_name: Name of the MCP tool that was invoked
        parameters: Parameters that were passed to the tool
        result: Result returned from the MCP tool
    """

    tool_call_id: str = Field(..., description="Unique tool call identifier")
    tool_name: str = Field(..., description="Name of the MCP tool invoked")
    parameters: dict = Field(..., description="Parameters passed to the tool")
    result: dict = Field(..., description="Result returned from the tool")


class ChatResponse(BaseModel):
    """
    Response schema for chat endpoint.

    Attributes:
        response: AI agent's response to the user's message
        conversation_id: Conversation ID for this chat session
        tool_calls: List of MCP tools that were invoked during this request
    """

    response: str = Field(..., description="AI agent's response")
    conversation_id: uuid.UUID = Field(..., description="Conversation ID")
    tool_calls: List[ToolCallInfo] = Field(default_factory=list, description="List of tool calls invoked")


class ErrorDetail(BaseModel):
    """Additional error details."""
    field: Optional[str] = None
    constraint: Optional[str] = None
    details: Optional[str] = None


class ErrorResponse(BaseModel):
    """
    Error response schema.

    Attributes:
        error: Error information containing code, message, and details
    """

    code: str = Field(..., description="Machine-readable error code")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[ErrorDetail] = Field(None, description="Additional error details")

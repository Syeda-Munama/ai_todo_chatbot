"""
Task Agent

OpenAI Chat Completions API integration for task management agent.
Compatible with OpenRouter and OpenAI.
"""

# import uuid
# import time
# import json
# from typing import Dict, Any, List, Optional
# from sqlmodel import Session
# from openai import OpenAI
# from src.agents.tools.mcp_adapter import MCPToolRegistry
# from src.models.tool_call import ToolCall
# from datetime import datetime
# from src.config.settings import settings


# # OpenAI client (initialized lazily)
# _client: Optional[OpenAI] = None


# def get_openai_client() -> OpenAI:
#     """
#     Get or create OpenAI client instance.

#     Supports OpenRouter, Gemini (via OpenAI-compatible API), or OpenAI directly.

#     Returns:
#         OpenAI: Configured OpenAI client

#     Raises:
#         ValueError: If required API key is not set
#     """
#     global _client
#     if _client is None:
#         # Use Gemini if configured (OpenAI-compatible endpoint)
#         if settings.use_gemini:
#             api_key = settings.gemini_api_key
#             if not api_key:
#                 raise ValueError("GEMINI_API_KEY environment variable is not set")
#             _client = OpenAI(
#                 api_key=api_key,
#                 base_url=settings.gemini_base_url
#             )
#         # Use OpenRouter if configured
#         elif settings.use_openrouter:
#             api_key = settings.openrouter_api_key
#             if not api_key:
#                 raise ValueError("OPENROUTER_API_KEY environment variable is not set")
#             _client = OpenAI(
#                 api_key=api_key,
#                 base_url=settings.openrouter_base_url
#             )
#         else:
#             # Use OpenAI directly
#             api_key = settings.openai_api_key
#             if not api_key:
#                 raise ValueError("OPENAI_API_KEY environment variable is not set")
#             _client = OpenAI(api_key=api_key)
#     return _client


# def get_model_name() -> str:
#     """
#     Get the appropriate model name based on configuration.

#     Returns:
#         str: Model name for chat completions
#     """
#     if settings.use_gemini:
#         # Gemini model via OpenAI-compatible API
#         # Using 1.5-flash for better free tier availability
#         return "gemini-1.5-flash"
#     elif settings.use_openrouter:
#         # OpenRouter model - use a model that supports function calling
#         return "openai/gpt-4o"
#     else:
#         # OpenAI model
#         return "gpt-4o"


# def create_openai_thread() -> str:
#     """
#     Create a placeholder thread ID for conversation tracking.

#     Note: With chat completions API, we don't need actual threads,
#     but we keep this for database compatibility.

#     Returns:
#         str: A unique thread identifier
#     """
#     return str(uuid.uuid4())


# def run_agent_with_message(
#     session: Session,
#     thread_id: str,
#     user_message: str,
#     user_id: str,
#     conversation_id: uuid.UUID,
#     message_id: uuid.UUID
# ) -> Dict[str, Any]:
#     """
#     Run agent with user message using chat completions API.

#     Uses OpenAI/OpenRouter chat completions with function calling
#     instead of the Assistants API for better compatibility.

#     Args:
#         session: Database session
#         thread_id: Thread ID (for compatibility, not used with chat completions)
#         user_message: User's message content
#         user_id: User ID from JWT (for tool execution)
#         conversation_id: Conversation ID for tool call recording
#         message_id: Message ID for tool call recording

#     Returns:
#         dict: Response containing:
#             - response (str): Agent's final response text
#             - tool_calls (List[Dict]): Tool calls executed
#     """
#     client = get_openai_client()
#     model = get_model_name()

#     # Get MCP tools in OpenAI function format
#     openai_tools = MCPToolRegistry.get_openai_tools()

#     # System prompt for the assistant
#     system_prompt = (
#         "You are a helpful task management assistant. "
#         "You can help users create, list, complete, update, and delete tasks. "
#         "When users ask for help with tasks, use the available tools to help them. "
#         "Always confirm actions before executing destructive operations (delete, complete). "
#         "Be concise and friendly in your responses. "
#         "After using tools, summarize the results for the user in a natural way."
#     )

#     # Build messages array
#     messages = [
#         {"role": "system", "content": system_prompt},
#         {"role": "user", "content": user_message}
#     ]

#     # Initial chat completion request
#     tool_calls_executed = []

#     while True:
#         response = client.chat.completions.create(
#             model=model,
#             messages=messages,
#             tools=openai_tools,
#             tool_choice="auto" if openai_tools else None,
#             max_tokens=4000  # Limit for OpenRouter free tier
#         )

#         assistant_message = response.choices[0].message

#         # Check if the model wants to call tools
#         if assistant_message.tool_calls:
#             # Execute tool calls
#             tool_results = []

#             for tool_call in assistant_message.tool_calls:
#                 tool_name = tool_call.function.name
#                 tool_call_id = tool_call.id

#                 # Parse arguments
#                 try:
#                     arguments = json.loads(tool_call.function.arguments)
#                 except json.JSONDecodeError:
#                     arguments = {}

#                 # Execute MCP tool via adapter
#                 start_time = time.time()
#                 try:
#                     result = MCPToolRegistry.execute(
#                         session=session,
#                         tool_name=tool_name,
#                         user_id=user_id,
#                         arguments=arguments
#                     )
#                     duration_ms = int((time.time() - start_time) * 1000)

#                     # Record tool call in database (FR-015)
#                     tool_call_record = ToolCall(
#                         id=uuid.uuid4(),
#                         message_id=message_id,
#                         tool_name=tool_name,
#                         parameters=arguments,
#                         result=result,
#                         execution_duration_ms=duration_ms,
#                         created_at=datetime.utcnow()
#                     )
#                     session.add(tool_call_record)
#                     session.commit()

#                     # Collect tool call info for response
#                     tool_calls_executed.append({
#                         "tool_call_id": tool_call_id,
#                         "tool_name": tool_name,
#                         "parameters": arguments,
#                         "result": result
#                     })

#                     # Format result for tool output
#                     tool_results.append({
#                         "tool_call_id": tool_call_id,
#                         "output": json.dumps(result)
#                     })
#                 except Exception as e:
#                     # Handle tool execution errors
#                     error_result = {"error": str(e)}
#                     tool_results.append({
#                         "tool_call_id": tool_call_id,
#                         "output": json.dumps(error_result)
#                     })

#             # Add assistant message with tool calls to conversation
#             messages.append({
#                 "role": "assistant",
#                 "content": None,
#                 "tool_calls": [
#                     {
#                         "id": tc.id,
#                         "type": tc.type,
#                         "function": {
#                             "name": tc.function.name,
#                             "arguments": tc.function.arguments
#                         }
#                     }
#                     for tc in assistant_message.tool_calls
#                 ]
#             })

#             # Add tool result messages
#             for tool_result in tool_results:
#                 messages.append({
#                     "role": "tool",
#                     "tool_call_id": tool_result["tool_call_id"],
#                     "content": tool_result["output"]
#                 })

#             # Continue the conversation to get final response
#             continue
#         else:
#             # No more tool calls, we have the final response
#             response_text = assistant_message.content or "I apologize, but I couldn't generate a response."

#             return {
#                 "response": response_text,
#                 "tool_calls": tool_calls_executed
#             }

# No need for handle_tool_calls function anymore - tool calls are handled inline
# in run_agent_with_message for better compatibility with chat completions API


"""
Task Agent

OpenRouter Chat Completions API integration for task management agent.
Handles user messages, tool calls, and stores results in the database.
"""

import uuid
import time
import json
from typing import Dict, Any, Optional, List
from datetime import datetime

from sqlmodel import Session
from openai import OpenAI

from src.agents.tools.mcp_adapter import MCPToolRegistry
from src.models.tool_call import ToolCall
from src.config.settings import settings

# Lazy OpenAI/OpenRouter client
_client: Optional[OpenAI] = None


def get_openai_client() -> OpenAI:
    global _client
    if _client is None:
        if settings.use_openrouter:
            api_key = settings.openrouter_api_key
            if not api_key:
                raise ValueError("OPENROUTER_API_KEY environment variable is not set")
            _client = OpenAI(api_key=api_key, base_url=settings.openrouter_base_url)
        else:
            api_key = settings.openai_api_key
            if not api_key:
                raise ValueError("OPENAI_API_KEY environment variable is not set")
            _client = OpenAI(api_key=api_key)
    return _client


def get_model_name() -> str:
    """Return model name for OpenRouter or OpenAI"""
    if settings.use_openrouter:
        return "gpt-4o-mini"  # ✅ OpenRouter compatible
    return "gpt-4o"  # fallback OpenAI


def create_openai_thread() -> str:
    """Generate unique thread ID (for DB tracking)"""
    return str(uuid.uuid4())


def run_agent_with_message(
    session: Session,
    thread_id: str,
    user_message: str,
    user_id: str,
    conversation_id: uuid.UUID,
    message_id: uuid.UUID
) -> Dict[str, Any]:
    """
    Run task agent with user message, call MCP tools if needed,
    and return final response and executed tool calls.
    """
    client = get_openai_client()
    model = get_model_name()
    openai_tools = MCPToolRegistry.get_openai_tools()

    system_prompt = (
        "You are a helpful task management assistant. "
        "Help users create, list, complete, update, and delete tasks. "
        "Always confirm destructive actions before executing. "
        "Be concise, friendly, and summarize tool results clearly."
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message}
    ]

    tool_calls_executed: List[Dict[str, Any]] = []

    while True:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=openai_tools,
            tool_choice="auto" if openai_tools else None,
            max_tokens=4000
        )

        assistant_message = response.choices[0].message

        if assistant_message.tool_calls:
            tool_results = []

            for tool_call in assistant_message.tool_calls:
                tool_name = tool_call.function.name
                tool_call_id = tool_call.id

                try:
                    arguments = json.loads(tool_call.function.arguments)
                except json.JSONDecodeError:
                    arguments = {}

                start_time = time.time()
                try:
                    result = MCPToolRegistry.execute(
                        session=session,
                        tool_name=tool_name,
                        user_id=user_id,
                        arguments=arguments
                    )
                    duration_ms = int((time.time() - start_time) * 1000)

                    # Record tool call in DB
                    tool_call_record = ToolCall(
                        id=uuid.uuid4(),
                        message_id=message_id,
                        tool_name=tool_name,
                        parameters=arguments,
                        result=result,
                        execution_duration_ms=duration_ms,
                        created_at=datetime.utcnow()
                    )
                    session.add(tool_call_record)
                    session.commit()

                    tool_calls_executed.append({
                        "tool_call_id": tool_call_id,
                        "tool_name": tool_name,
                        "parameters": arguments,
                        "result": result
                    })

                    tool_results.append({
                        "tool_call_id": tool_call_id,
                        "output": json.dumps(result)
                    })
                except Exception as e:
                    tool_results.append({
                        "tool_call_id": tool_call_id,
                        "output": json.dumps({"error": str(e)})
                    })

            # Append assistant + tool outputs to messages
            messages.append({
                "role": "assistant",
                "content": assistant_message.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": tc.type,
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    }
                    for tc in assistant_message.tool_calls
                ]
            })

            for tr in tool_results:
                messages.append({
                    "role": "tool",
                    "tool_call_id": tr["tool_call_id"],
                    "content": tr["output"] or ""
                })

            # Continue for final response
            continue
        else:
            # Final response text
            response_text = assistant_message.content or "I couldn't generate a response."
            return {"response": response_text, "tool_calls": tool_calls_executed}

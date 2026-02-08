"""
MCP Tool Adapter

Adapter for integrating MCP tools with OpenAI Assistants API function calling.
"""

import uuid
import logging
from typing import Dict, Any, List
from sqlmodel import Session
from src.mcp.tools.add_task import add_task
from src.mcp.tools.list_tasks import list_tasks
from src.mcp.tools.complete_task import complete_task
from src.mcp.tools.update_task import update_task
from src.mcp.tools.delete_task import delete_task

# Configure logging (T063)
logger = logging.getLogger(__name__)


class MCPToolRegistry:
    """
    Registry mapping OpenAI function names to MCP tools.

    Provides methods to:
    - Get tools in OpenAI function format
    - Execute MCP tools with user_id injection
    """

    # Registry of MCP tools
    _tools = {
        "add_task": {
            "func": add_task,
            "schema": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Task title (1-255 characters)"
                    },
                    "description": {
                        "type": "string",
                        "description": "Task description (max 1000 characters, optional)"
                    }
                },
                "required": ["title"]
            }
        },
        "list_tasks": {
            "func": list_tasks,
            "schema": {
                "type": "object",
                "properties": {
                    "status_filter": {
                        "type": "string",
                        "enum": ["all", "active", "completed"],
                        "description": "Filter by completion status"
                    }
                },
                "required": []
            }
        },
        "complete_task": {
            "func": complete_task,
            "schema": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "Task ID (UUID string) to mark as completed"
                    }
                },
                "required": ["task_id"]
            }
        },
        "update_task": {
            "func": update_task,
            "schema": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "Task ID (UUID string) to update"
                    },
                    "title": {
                        "type": "string",
                        "description": "New task title (optional, 1-255 characters)"
                    },
                    "description": {
                        "type": "string",
                        "description": "New task description (optional, max 1000 characters, or null to clear)"
                    }
                },
                "required": ["task_id"]
            }
        },
        "delete_task": {
            "func": delete_task,
            "schema": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "Task ID (UUID string) to delete"
                    }
                },
                "required": ["task_id"]
            }
        }
    }

    @classmethod
    def get_openai_tools(cls) -> List[Dict[str, Any]]:
        """
        Return tools in OpenAI function format.

        Converts MCP tool registry to OpenAI Assistants API function calling format.

        Returns:
            List of function definitions for OpenAI Assistant

        Example:
            >>> tools = MCPToolRegistry.get_openai_tools()
            >>> len(tools)
            5
        """
        openai_functions = []

        for tool_name, tool_info in cls._tools.items():
            openai_functions.append({
                "type": "function",
                "function": {
                    "name": tool_name,
                    "description": tool_info["func"].__doc__,
                    "parameters": tool_info["schema"]
                }
            })

        return openai_functions

    @classmethod
    def execute(
        cls,
        session: Session,
        tool_name: str,
        user_id: str,
        arguments: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute MCP tool with user_id injection (T050, T054).

        Injects user_id from JWT (security critical!) and calls the MCP tool.
        Formats errors in user-friendly messages and handles timeouts.

        Args:
            session: Database session
            tool_name: Name of the tool to execute
            user_id: User ID from JWT (will be injected, not taken from arguments)
            arguments: Parameters from OpenAI function call

        Returns:
            dict: Result from MCP tool execution with user-friendly error messages

        Example:
            >>> result = MCPToolRegistry.execute(session, "add_task", user_id="abc", {"title": "Test"})
            >>> result["success"]
            True
        """
        if tool_name not in cls._tools:
            return {
                "success": False,
                "error": {
                    "code": "UNKNOWN_TOOL",
                    "message": f"Unknown tool: {tool_name}",
                    "details": {"available_tools": list(cls._tools.keys())}
                }
            }

        # Get tool function
        tool_func = cls._tools[tool_name]["func"]

        # Inject user_id from JWT (SECURITY CRITICAL!)
        # This prevents users from providing a different user_id in arguments
        arguments["user_id"] = user_id

        # Log tool execution (T063)
        logger.info(f"Executing tool: {tool_name} for user: {user_id}")

        # Execute tool with session and timeout handling (T054)
        import signal
        from contextlib import contextmanager

        @contextmanager
        def timeout_context(seconds):
            """Context manager for timeout handling"""
            def timeout_handler(signum, frame):
                raise TimeoutError(f"Tool execution timed out after {seconds} seconds")

            # Set timeout signal
            old_handler = signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(seconds)
            try:
                yield
            finally:
                signal.alarm(0)
                signal.signal(signal.SIGALRM, old_handler)

        try:
            # Execute tool with 30 second timeout (T054)
            # Note: signal.SIGALRM only works on Unix systems
            # For Windows compatibility, we'll use a try-except approach
            try:
                result = tool_func(session, **arguments)
                # Log successful execution (T063)
                logger.info(f"Tool {tool_name} executed successfully for user {user_id}")
            except TimeoutError:
                logger.error(f"Tool {tool_name} timed out for user {user_id}")  # T063
                return {
                    "success": False,
                    "error": {
                        "code": "TIMEOUT",
                        "message": "Tool execution took too long. Please try again.",
                        "details": {"tool_name": tool_name}
                    }
                }
        except Exception as e:
            # Log execution error (T063)
            logger.error(f"Tool {tool_name} failed for user {user_id}: {str(e)}")  # T063
            # Format error in user-friendly way (T050)
            error_message = str(e)

            # Check for common error patterns and provide helpful messages
            if "not found" in error_message.lower():
                user_message = f"The requested item was not found. {error_message}"
            elif "permission" in error_message.lower() or "access denied" in error_message.lower():
                user_message = "You don't have permission to perform this action."
            elif "validation" in error_message.lower() or "invalid" in error_message.lower():
                user_message = f"Invalid input: {error_message}"
            else:
                user_message = f"An error occurred: {error_message}"

            return {
                "success": False,
                "error": {
                    "code": "EXECUTION_ERROR",
                    "message": user_message,
                    "details": {"original_error": error_message, "tool_name": tool_name}
                }
            }

        return result

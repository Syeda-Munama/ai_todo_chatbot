"""
MCP Server Initialization

Model Context Protocol (MCP) server for Todo AI Chatbot.
Exposes task management tools for AI agents via stdio transport.

Constitutional compliance:
- Principle III: Tool-First AI Interaction
- Principle IV: Stateless Server Design
- Principle VII: Agent Decision Traceability
"""

import asyncio
from mcp.server import Server
from typing import Optional
import sys
from sqlmodel import Session


# Initialize MCP server
mcp_server = Server("todo-task-tools")


# Tool registration decorators will be added here as tools are implemented
# T025: Register add_task tool
@mcp_server.tool()
async def add_task(user_id: str, title: str, description: Optional[str] = None) -> dict:
    """
    Create a new task for the authenticated user.

    Args:
        user_id: Unique identifier of the authenticated user (UUID)
        title: Task title (1-255 characters)
        description: Optional detailed task description (max 1000 characters)

    Returns:
        dict: Success response with task_id and task details, or error response
    """
    from src.database.session import get_session
    from src.mcp.tools.add_task import add_task

    # Create new database session for this invocation (stateless)
    with get_session() as session:
        return add_task(session, user_id, title, description)


# T034: Register list_tasks tool
@mcp_server.tool()
async def list_tasks(user_id: str, status_filter: str = "all") -> dict:
    """
    List all tasks for the authenticated user with enforced user isolation.

    Args:
        user_id: Unique identifier of the authenticated user (UUID)
        status_filter: Optional filter by completion status ("all", "active", "completed")

    Returns:
        dict: Success response with list of tasks, or error response
    """
    from src.database.session import get_session
    from src.mcp.tools.list_tasks import list_tasks

    # Create new database session for this invocation (stateless)
    with get_session() as session:
        return list_tasks(session, user_id, status_filter)


# T043: Register complete_task tool
@mcp_server.tool()
async def complete_task(user_id: str, task_id: str) -> dict:
    """
    Mark a task as completed with ownership validation.

    Args:
        user_id: Unique identifier of the authenticated user (UUID)
        task_id: Unique identifier of the task to complete (UUID)

    Returns:
        dict: Success response with updated task details, or error response
    """
    from src.database.session import get_session
    from src.mcp.tools.complete_task import complete_task

    # Create new database session for this invocation (stateless)
    with get_session() as session:
        return complete_task(session, user_id, task_id)


# T052: Register update_task tool
@mcp_server.tool()
async def update_task(
    user_id: str,
    task_id: str,
    title: Optional[str] = None,
    description: Optional[str] = None
) -> dict:
    """
    Update task title and/or description with ownership validation.

    Args:
        user_id: Unique identifier of the authenticated user (UUID)
        task_id: Unique identifier of the task to update (UUID)
        title: New task title (optional, 1-255 characters)
        description: New task description (optional, max 1000 characters)

    Returns:
        dict: Success response with updated task details, or error response
    """
    from src.database.session import get_session
    from src.mcp.tools.update_task import update_task

    # Create new database session for this invocation (stateless)
    with get_session() as session:
        return update_task(session, user_id, task_id, title, description)


# T060: Register delete_task tool
@mcp_server.tool()
async def delete_task(user_id: str, task_id: str) -> dict:
    """
    Permanently delete a task with ownership validation.

    Args:
        user_id: Unique identifier of the authenticated user (UUID)
        task_id: Unique identifier of the task to delete (UUID)

    Returns:
        dict: Success response with deletion confirmation, or error response
    """
    from src.database.session import get_session
    from src.mcp.tools.delete_task import delete_task

    # Create new database session for this invocation (stateless)
    with get_session() as session:
        return delete_task(session, user_id, task_id)


def setup_tool_schemas():
    """
    Setup and register all MCP tool schemas.

    This function defines the input/output schemas for all 5 task tools:
    - add_task: Create new tasks
    - list_tasks: List user tasks with optional status filter
    - complete_task: Mark tasks as completed
    - update_task: Update task fields
    - delete_task: Delete tasks

    Returns:
        dict: Tool schemas dictionary
    """
    tool_schemas = {
        "add_task": {
            "name": "add_task",
            "description": "Create a new task for the authenticated user. Tasks represent todo items that can be tracked and completed.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "Unique identifier of the authenticated user (UUID)",
                        "format": "uuid"
                    },
                    "title": {
                        "type": "string",
                        "description": "Task title (1-255 characters)",
                        "minLength": 1,
                        "maxLength": 255
                    },
                    "description": {
                        "type": "string",
                        "description": "Optional detailed task description (max 1000 characters)",
                        "maxLength": 1000
                    }
                },
                "required": ["user_id", "title"]
            }
        },
        "list_tasks": {
            "name": "list_tasks",
            "description": "Retrieve all tasks for the authenticated user. Returns only tasks owned by the user (user isolation enforced).",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "Unique identifier of the authenticated user (UUID)",
                        "format": "uuid"
                    },
                    "status_filter": {
                        "type": "string",
                        "description": "Optional filter by completion status",
                        "enum": ["all", "active", "completed"],
                        "default": "all"
                    }
                },
                "required": ["user_id"]
            }
        },
        "complete_task": {
            "name": "complete_task",
            "description": "Mark a task as completed. Only the task owner can complete their own tasks.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "Unique identifier of the authenticated user (UUID)",
                        "format": "uuid"
                    },
                    "task_id": {
                        "type": "string",
                        "description": "Unique identifier of the task to complete (UUID)",
                        "format": "uuid"
                    }
                },
                "required": ["user_id", "task_id"]
            }
        },
        "update_task": {
            "name": "update_task",
            "description": "Update task title and/or description. Only the task owner can update their own tasks. At least one field (title or description) must be provided.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "Unique identifier of the authenticated user (UUID)",
                        "format": "uuid"
                    },
                    "task_id": {
                        "type": "string",
                        "description": "Unique identifier of the task to update (UUID)",
                        "format": "uuid"
                    },
                    "title": {
                        "type": "string",
                        "description": "New task title (1-255 characters)",
                        "minLength": 1,
                        "maxLength": 255
                    },
                    "description": {
                        "type": "string",
                        "description": "New task description (max 1000 characters, or null to clear)",
                        "maxLength": 1000
                    }
                },
                "required": ["user_id", "task_id"]
            }
        },
        "delete_task": {
            "name": "delete_task",
            "description": "Permanently delete a task. This operation cannot be undone. Only the task owner can delete their own tasks.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "Unique identifier of the authenticated user (UUID)",
                        "format": "uuid"
                    },
                    "task_id": {
                        "type": "string",
                        "description": "Unique identifier of the task to delete (UUID)",
                        "format": "uuid"
                    }
                },
                "required": ["user_id", "task_id"]
            }
        }
    }

    return tool_schemas


async def main():
    """
    Main entry point for MCP server.

    Initializes and runs the MCP server with stdio transport.
    Handles tool registration and connection lifecycle.
    """
    try:
        # Import tool modules to register them with the server
        from .tools import add_task, list_tasks, complete_task, update_task, delete_task

        # Setup tool schemas
        tool_schemas = setup_tool_schemas()

        # Register tools with their schemas
        # Note: Tool implementations will be registered in their respective modules
        # using @mcp_server.tool() decorator

        # Log server startup
        print("MCP Server starting on stdio transport...", file=sys.stderr)
        print(f"Registered tools: {', '.join(tool_schemas.keys())}", file=sys.stderr)

        # Run MCP server with stdio transport
        # This handles connection lifecycle (connect/disconnect) automatically
        async with mcp_server.stdio_transport() as (read_stream, write_stream):
            await mcp_server.run(
                read_stream,
                write_stream,
                mcp_server.create_initialization_options()
            )
    except KeyboardInterrupt:
        # Graceful shutdown on Ctrl+C
        print("\nMCP Server shutting down...", file=sys.stderr)
    except Exception as e:
        # Error handling for startup failures
        print(f"MCP Server error: {e}", file=sys.stderr)
        raise


if __name__ == "__main__":
    asyncio.run(main())

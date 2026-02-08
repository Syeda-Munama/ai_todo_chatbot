"""Test script to debug chat API issue"""

import sys
import traceback
from src.agents.task_agent import get_openai_client, get_model_name
from src.agents.tools.mcp_adapter import MCPToolRegistry

def test_chat():
    """Test the chat completion with tools"""
    print("=" * 60)
    print("Testing OpenRouter Chat Completion")
    print("=" * 60)

    try:
        client = get_openai_client()
        model = get_model_name()

        print(f"\nClient Base URL: {client.base_url}")
        print(f"Model: {model}")

        # Get tools
        tools = MCPToolRegistry.get_openai_tools()
        print(f"\nAvailable Tools: {len(tools)}")
        for tool in tools:
            print(f"  - {tool['function']['name']}")

        # Simple test message
        messages = [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Hello! Can you hear me?"}
        ]

        print("\n" + "-" * 60)
        print("Sending test request...")
        print("-" * 60)

        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=tools,
            tool_choice="auto",
            max_tokens=100
        )

        print("\n" + "-" * 60)
        print("SUCCESS! Response received:")
        print("-" * 60)
        print(f"Content: {response.choices[0].message.content}")
        print(f"Finish Reason: {response.choices[0].finish_reason}")

        if response.choices[0].message.tool_calls:
            print(f"\nTool Calls: {len(response.choices[0].message.tool_calls)}")
            for tc in response.choices[0].message.tool_calls:
                print(f"  - {tc.function.name}")

        return True

    except Exception as e:
        print("\n" + "=" * 60)
        print("ERROR! Exception details:")
        print("=" * 60)
        print(f"Type: {type(e).__name__}")
        print(f"Message: {str(e)}")
        print("\nFull Traceback:")
        print("-" * 60)
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_chat()
    sys.exit(0 if success else 1)

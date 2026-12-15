
import asyncio
import sys

from mcp import Client, StdioServerParameters

from app.agent.agent import MyAgent
from app.services.conversation import ConversationManager
from app.core.database import initialize_database


async def main():

    initialize_database()

    agent = MyAgent()
    manager = ConversationManager()

    session_id = "agentwick_mcp_test"

    server = StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.mcp.server"],
    )

    async with Client(server) as mcp_client:

        print("Connected to AgentWick MCP server!")

        messages = manager.get_or_create(session_id)

        previous_count = len(messages)

        response = await agent.run(
            user_message=(
                "multiply 4 billion times 3 billion and use it to write a poectic note. "
                
            ),
            messages=messages,
            mcp_client=mcp_client,
        )

        # Persist the new conversation messages.
        new_messages = messages[previous_count:]

        for message in new_messages:
            manager.save_message(session_id, message)

        print("\nAgentWick:", response)


if __name__ == "__main__":
    asyncio.run(main())

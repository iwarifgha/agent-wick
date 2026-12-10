
import asyncio
import sys

from mcp import Client, StdioServerParameters


async def main():
    # Tell the client how to launch our MCP server.
    server = StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.mcp.server"],
    )

    # Connect to the MCP server.
    async with Client(server) as client:

        print("\nConnected to AgentWick MCP server!")

        # Discover available tools.
        tools = await client.list_tools()

        print("\nAvailable tools:")

        for tool in tools.tools:
            print(f"- {tool.name}: {tool.description}")

        # Test the calculator tool.
        print("\nTesting calculator...")

        result = await client.call_tool(
            "calculator",
            {
                "operation": "multiply",
                "a": 25000,
                "b": 12,
            },
        )

        print("Calculator result:", result.content)

        # Test the datetime tool.
        print("\nTesting datetime...")

        result = await client.call_tool(
            "current_datetime",
            {},
        )

        print("Datetime result:", result.content)

        # Test the note tool.
        print("\nTesting note creation...")

        result = await client.call_tool(
            "create_note",
            {
                "title": "My first AgentWick note",
                "content": "AgentWick successfully connected to its MCP server.",
            },
        )

        print("Note result:", result.content)


if __name__ == "__main__":
    asyncio.run(main())

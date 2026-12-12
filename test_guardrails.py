import asyncio
import sys

from mcp import Client, StdioServerParameters

from app.agent.agent import MyAgent


async def main():

    agent = MyAgent()

    server = StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.mcp.server"],
    )

    async with Client(server) as mcp_client:

        result = await mcp_client.list_tools()

        schemas = {tool.name: tool.input_schema for tool in result.tools}

        print("\nTEST 1: Valid calculator arguments")

        result = await agent.execute_tool(
            tool_call=type(
                "ToolCall",
                (),
                {
                    "function": type(
                        "Function",
                        (),
                        {
                            "name": "calculator",
                            "arguments": ('{"operation":"multiply",' '"a":10,"b":5}'),
                        },
                    )()
                },
            )(),
            mcp_client=mcp_client,
            available_tool_schemas=schemas,
        )

        print(result)

        print("\nTEST 2: Invalid calculator arguments")

        result = await agent.execute_tool(
            tool_call=type(
                "ToolCall",
                (),
                {
                    "function": type(
                        "Function",
                        (),
                        {
                            "name": "calculator",
                            "arguments": (
                                '{"operation":"multiply",' '"a":"hello","b":5}'
                            ),
                        },
                    )()
                },
            )(),
            mcp_client=mcp_client,
            available_tool_schemas=schemas,
        )

        print(result)

        print("\nTEST 3: Unavailable tool")

        result = await agent.execute_tool(
            tool_call=type(
                "ToolCall",
                (),
                {
                    "function": type(
                        "Function",
                        (),
                        {
                            "name": "delete_everything",
                            "arguments": "{}",
                        },
                    )()
                },
            )(),
            mcp_client=mcp_client,
            available_tool_schemas=schemas,
        )

        print(result)


if __name__ == "__main__":
    asyncio.run(main())

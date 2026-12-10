import json
import os

from dotenv import load_dotenv
from openai import AsyncOpenAI

from app.agent.tool_registry import (
    AVAILABLE_FUNCTIONS,
    TOOL_DEFINITIONS,
)

load_dotenv()


class MyAgent:
    def __init__(self, max_iterations: int = 5):
        self.client = AsyncOpenAI(
            api_key=os.getenv("OPENROUTER_KEY"),
            base_url="https://openrouter.ai/api/v1",
        )

        self.model = os.getenv("OPENROUTER_MODEL")

        if not self.client.api_key:
            raise ValueError("OPENROUTER_API_KEY is missing!")

        if not self.model:
            raise ValueError("OPENROUTER_MODEL is missing!")

        self.max_iterations = max_iterations

    def convert_mcp_tools(self, mcp_tools: list) -> list:
        """
        Convert MCP tool definitions into OpenAI function-calling format.
        """
        openai_tools = []

        for tool in mcp_tools:
            openai_tools.append(
                {
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description or "",
                        "parameters": tool.input_schema,
                    },
                }
            )

        return openai_tools

    async def execute_tool(self, tool_call, mcp_client) -> str:
        """
        Find and execute a requested tool.
        Return its result as a string.
        """

        tool_name = tool_call.function.name

        try:
            arguments = json.loads(tool_call.function.arguments)

            if not isinstance(arguments, dict):
                raise ValueError("Tool arguments must be a JSON object.")

            result = await mcp_client.call_tool(tool_name, arguments)

            if result.is_error:
                raise RuntimeError(f"MCP tool error: {result.content}")

            if result.structured_content is not None:
                tool_output = result.structured_content
            else:
                tool_output = [
                    getattr(item, "text", str(item)) for item in result.content
                ]

            return json.dumps(
                {
                    "success": True,
                    "result": tool_output,
                },
                default=str,
            )

        except Exception as error:
            return json.dumps(
                {
                    "success": False,
                    "error": str(error),
                }
            )
            # # function = AVAILABLE_FUNCTIONS.get(tool_name)

            # if function is None:
            #     raise ValueError(f"Tool '{tool_name}' is not available.")

            # result = function(**arguments)

            # return json.dumps(
            #     {
            #         "success": True,
            #         "result": result,
            #     }
            # )

    async def run(
        self, user_message: str, messages: list = None, mcp_client=None
    ) -> str:
        """
        Run the agent until it produces a final response
        or reaches its execution limit.
        """

        if mcp_client is None:
            raise ValueError("An MCP client is required.")

        if messages is None:
            messages = [
                {
                    "role": "system",
                    "content": (
                        "You are AgentWick, a helpful AI agent. "
                        "Use available tools whenever necessary. "
                        "Never claim that a tool was executed unless "
                        "you received its result. If a tool fails, "
                        "explain the error honestly."
                    ),
                },
            ]
        messages.append(
            {
                "role": "user",
                "content": user_message,
            }
        )

        # Discover tools from the MCP server.
        mcp_result = await mcp_client.list_tools()

        available_tools = self.convert_mcp_tools(mcp_result.tools)

        tool_rounds = 0

        while True:

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=available_tools,
                tool_choice="auto",
            )

            assistant_message = response.choices[0].message

            # No tool call means the agent has finished.
            if not assistant_message.tool_calls:

                final_response = assistant_message.content or (
                    "The agent did not produce a response."
                )

                messages.append(
                    {
                        "role": "assistant",
                        "content": final_response,
                    }
                )

                return final_response

            # Preserve the assistant's tool-call request.
            messages.append(assistant_message.model_dump(exclude_none=True))

            # Enforce the maximum number of tool rounds.
            if tool_rounds >= self.max_iterations:

                for tool_call in assistant_message.tool_calls:
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": json.dumps(
                                {
                                    "success": False,
                                    "error": "Maximum tool execution limit reached.",
                                }
                            ),
                        }
                    )

                # Ask the LLM for a final response without more tools.
                final_response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                )

                final_content = (
                    final_response.choices[0].message.content
                    or "The agent reached its execution limit."
                )

                messages.append(
                    {
                        "role": "assistant",
                        "content": final_content,
                    }
                )

                return final_content

            # Execute every requested tool.
            for tool_call in assistant_message.tool_calls:

                result = await self.execute_tool(tool_call, mcp_client)

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result,
                    }
                )

            tool_rounds += 1

import asyncio
import json
import os
import time

from dotenv import load_dotenv
import jsonschema
from openai import AsyncOpenAI

from app.agent.tool_registry import (
    AVAILABLE_FUNCTIONS,
    TOOL_DEFINITIONS,
)
from mcp import Client
from openai.types.chat import ChatCompletionMessageToolCallUnion

from app.core.logger import logger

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

    async def execute_tool(
        self,
        tool_call: ChatCompletionMessageToolCallUnion,
        mcp_client: Client,
        available_tool_schemas: dict,
    ) -> str:
        """
        Validate and execute an MCP tool safely.
        """

        tool_name = tool_call.function.name
        start_time = time.perf_counter()

        logger.info(
            "Executing MCP tool: %s",
            tool_name,
        )

        try:

            # 1. Check whether the requested tool exists.
            tool_schema = available_tool_schemas.get(tool_name)

            if tool_schema is None:
                raise ValueError(f"Tool '{tool_name}' is not available.")

            arguments = json.loads(tool_call.function.arguments)

            if not isinstance(arguments, dict):
                raise ValueError("Tool arguments must be a JSON object.")

            if len(json.dumps(arguments)) > 10_000:
                raise ValueError("Tool arguments are too large.")

            jsonschema.validate(
                instance=arguments,
                schema=tool_schema,
            )

            result = await asyncio.wait_for(
                mcp_client.call_tool(
                    tool_name,
                    arguments,
                ),
                timeout=15,
            )
            # result = await mcp_client.call_tool(tool_name, arguments)

            if result.is_error:
                raise RuntimeError(f"MCP tool error: {result.content}")

            if result.structured_content is not None:
                tool_output = result.structured_content
            else:
                tool_output = [
                    getattr(item, "text", str(item)) for item in result.content
                ]

            duration = time.perf_counter() - start_time

            logger.info(
                "Tool '%s' completed in %.3f seconds.",
                tool_name,
                duration,
            )    

            return json.dumps(
                {
                    "success": True,
                    "result": tool_output,
                },
                default=str,
            )

        except jsonschema.ValidationError as error:
            return json.dumps(
                {
                    "success": False,
                    "error": f"Invalid tool arguments: {error.message}",
                }
            )

        except asyncio.TimeoutError:
            return json.dumps(
                {
                    "success": False,
                    "error": "Tool execution timed out.",
                }
            )

        except Exception as error:

            logger.exception(
                "Tool '%s' failed.",
                tool_name,
            )
            return json.dumps(
                {
                    "success": False,
                    "error": str(error),
                }
            )

    async def run(
        self, user_message: str, messages: list = None, mcp_client: Client = None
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

        logger.info("New user request received.")
        messages.append(
            {
                "role": "user",
                "content": user_message,
            }
        )

        # Discover tools from the MCP server.

        mcp_result = await mcp_client.list_tools()
        logger.info(
            "Discovered %s MCP tools: %s",
            len(mcp_result.tools),
            [tool.name for tool in mcp_result.tools],
        )

        available_tools = self.convert_mcp_tools(mcp_result.tools)

        available_tool_schemas = {
            tool.name: tool.input_schema for tool in mcp_result.tools
        }
        # mcp_result = await mcp_client.list_tools()

        # available_tools = self.convert_mcp_tools(mcp_result.tools)

        tool_rounds = 0

        while True:

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=available_tools,
                tool_choice="auto",
            )

            assistant_message = response.choices[0].message

            logger.info(
                "LLM response received. Tool calls: %s",
                len(assistant_message.tool_calls or []),
            )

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

            if assistant_message.tool_calls and len(assistant_message.tool_calls) > 3:
                raise ValueError("The agent requested too many tools in one round.")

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

                logger.info("Agent response completed successfully.")

                return final_content

            # Execute every requested tool.
            for tool_call in assistant_message.tool_calls:

                result = await self.execute_tool(
                    tool_call,
                    mcp_client,
                    available_tool_schemas,
                )

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result,
                    }
                )

            tool_rounds += 1

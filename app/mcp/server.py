
from mcp.server.mcpserver import MCPServer

from app.core.logger import logger
from app.tools.text_tools import count_words

mcp = MCPServer("AgentWick Tools")
# from mcp.server.fastmcp import FastMCP

from app.tools.calculator import calculate
from app.tools.datetime_tool import get_current_datetime
from app.services.notes import fetch_all_notes, save_note

# Create our MCP server.
# mcp = FastMCP("AgentWick Tools")


@mcp.tool()
def calculator(operation: str, a: float, b: float) -> float:
    """
    Perform mathematical calculations.

    Supported operations: add, subtract, multiply, divide.
    """
    logger.info("MCP calculator tool invoked.")

    return calculate(operation, a, b)


@mcp.tool()
def current_datetime() -> str:
    """
    Get the current date and time in UTC.
    """
    logger.info("MCP current date tool invoked.")
    return get_current_datetime()


@mcp.tool()
def create_note(title: str, content: str) -> str:
    """
    Save a note permanently in the AgentWick database.
    """
    logger.info("MCP create note tool invoked.")

    return save_note(title, content)


@mcp.tool()
def word_counter(text: str) -> int:
    """Count the words in a piece of text."""
    logger.info("MCP word counter tool invoked.")
    return count_words(text)


@mcp.tool()
def fetch_notes() -> list[dict]:
    """
    Fetch all notes from the AgentWick database.
    """
    logger.info("MCP fetch notes tool invoked.")
    return fetch_all_notes()


if __name__ == "__main__":
    mcp.run(transport="stdio")

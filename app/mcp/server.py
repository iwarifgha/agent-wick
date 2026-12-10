from mcp.server.mcpserver import MCPServer

from app.tools.text_tools import count_words
mcp = MCPServer("AgentWick Tools")
# from mcp.server.fastmcp import FastMCP

from app.tools.calculator import calculate
from app.tools.datetime_tool import get_current_datetime
from app.tools.notes import save_note




# Create our MCP server.
# mcp = FastMCP("AgentWick Tools")


@mcp.tool()
def calculator(
    operation: str,
    a: float,
    b: float
) -> float:
    """
    Perform mathematical calculations.

    Supported operations: add, subtract, multiply, divide.
    """

    return calculate(operation, a, b)


@mcp.tool()
def current_datetime() -> str:
    """
    Get the current date and time in UTC.
    """

    return get_current_datetime()


@mcp.tool()
def create_note(title: str, content: str) -> str:
    """
    Save a note permanently in the AgentWick database.
    """

    return save_note(title, content)

@mcp.tool()
def word_counter(text: str) -> int:
    """Count the words in a piece of text."""
    return count_words(text)


if __name__ == "__main__":
    mcp.run(transport="stdio")

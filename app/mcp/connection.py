import sys

from mcp import Client, StdioServerParameters


class MCPConnectionManager:

    def __init__(self):
        self.client = None

    async def connect(self):
        server = StdioServerParameters(
            command=sys.executable,
            args=["-m", "app.mcp.server"],
        )

        self.client = Client(server)
        await self.client.__aenter__()

    async def disconnect(self):
        if self.client is not None:
            await self.client.__aexit__(None, None, None)
            self.client = None

    def get_client(self) -> Client:
        if self.client is None:
            raise RuntimeError("MCP client is not connected.")

        return self.client


mcp_manager = MCPConnectionManager()

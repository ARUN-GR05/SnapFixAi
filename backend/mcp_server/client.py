from fastmcp import Client
from mcp_server.server import mcp


async def call_tool(name: str, args: dict) -> dict:
    # In-process transport: real MCP protocol, no subprocess to manage on Windows
    async with Client(mcp) as client:
        result = await client.call_tool(name, args)
        return result.data

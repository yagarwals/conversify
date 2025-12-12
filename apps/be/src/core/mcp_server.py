"""MCP Server implementation using FastMCP."""
from fastmcp import FastMCP


# Initialize FastMCP server
mcp = FastMCP("conversify-mcp-server")


@mcp.tool()
async def echo_message(message: str) -> str:
    return f"Echo: {message}"

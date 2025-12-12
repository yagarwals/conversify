"""
MCP stdio server entry point for Claude Desktop.

This is a separate entry point that runs ONLY the MCP server in stdio mode.
Do NOT run this alongside the FastAPI server - they conflict over stdin/stdout.

Usage in Claude Desktop config:
{
  "mcpServers": {
    "conversify": {
      "command": "uv",
      "args": ["run", "python", "-m", "src.mcp_stdio_server"]
    }
  }
}
"""
import asyncio
import sys

from src.core.mcp_server import mcp


async def main():
    """Run the MCP server in stdio mode."""
    try:
        print("Starting MCP stdio server for Claude Desktop...", file=sys.stderr)
        await mcp.run_async()  # Runs in stdio mode by default
    except KeyboardInterrupt:
        print("\nMCP server stopped by user", file=sys.stderr)
    except Exception as e:
        print(f"MCP server error: {e}", file=sys.stderr)
        raise


if __name__ == "__main__":
    asyncio.run(main())


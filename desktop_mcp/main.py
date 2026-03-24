"""Standalone entry point for desktop-mcp-server."""

from fastmcp import FastMCP

from desktop_mcp.tools import register_all_tools

mcp = FastMCP("desktop-mcp-server")
register_all_tools(mcp)


def main():
    """Run the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()

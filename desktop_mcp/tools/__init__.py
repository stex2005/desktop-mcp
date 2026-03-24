"""Desktop MCP tools."""

from fastmcp import FastMCP


def register_all_tools(mcp: FastMCP) -> None:
    """Register all desktop MCP tools."""
    from desktop_mcp.tools.screenshot import register_screenshot_tools

    register_screenshot_tools(mcp)

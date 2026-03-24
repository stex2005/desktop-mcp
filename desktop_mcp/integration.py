"""Entry point for robotmcp_server submodule discovery."""

from fastmcp import FastMCP

from desktop_mcp.tools import register_all_tools


def register(mcp: FastMCP, **kwargs) -> None:
    """Register all desktop MCP tools with the parent server."""
    register_all_tools(mcp)

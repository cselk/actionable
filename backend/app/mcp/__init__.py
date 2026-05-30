"""The actionable-mcp MCP server package.

Exposes Actionable's knowledge and project/action storage to Claude over
the Model Context Protocol. Run with ``python -m app.mcp`` (stdio).
"""

from app.mcp.server import mcp

__all__ = ["mcp"]

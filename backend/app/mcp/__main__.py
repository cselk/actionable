"""Entrypoint: ``python -m app.mcp`` starts the MCP server over stdio."""

from app.mcp.server import mcp

if __name__ == "__main__":
    mcp.run()

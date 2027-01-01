"""MCP server that exposes the hospital tools to any MCP client.

Run over stdio:  python -m carecompanion.mcp_server
"""

from __future__ import annotations

from mcp.server.mcpserver import MCPServer

from .tools import SCHEDULING_TOOLS

server = MCPServer("happiest-hospital")
for function in SCHEDULING_TOOLS:
    server.add_tool(function)


def main() -> None:
    server.run("stdio")


if __name__ == "__main__":
    main()

# Lab 8: Model Context Protocol (MCP)

**Time:** 25 minutes

## Objective
Use tools that the agent discovers at run time, from a remote server and from your own.

## Concepts
- **MCP** is an open standard for connecting agents to tools. Write a tool server once, use it from any MCP client.
- **Microsoft Learn MCP server** (`https://learn.microsoft.com/api/mcp`) is public and searches official documentation.
- **Your server:** [mcp_server.py](../../src/carecompanion/mcp_server.py) publishes the hospital tools over stdio.

## Steps
1. Run:
   ```powershell
   python labs/lab08_mcp.py
   ```

## Expected output
- A list of Microsoft Learn tools, then an explanation of the project endpoint with documentation links.
- The list of hospital tools, then James Whitfield's upcoming appointment.

## Use your server from VS Code (optional)
Create `.vscode/mcp.json`, with the path to your virtual environment's Python:
```json
{
  "servers": {
    "happiest-hospital": {
      "type": "stdio",
      "command": "${workspaceFolder}/.venv/Scripts/python.exe",
      "args": ["-m", "carecompanion.mcp_server"]
    }
  }
}
```
On macOS or Linux use `.venv/bin/python`.

## Security note
Only connect to MCP servers you trust. Their tool descriptions and results reach your model. The stdio server here has no authentication; a remote server must have it.

Next: [Lab 9](09-safety-tracing.md)

"""Lab 8: use tools discovered at run time from two MCP servers."""

import asyncio
import sys

from agent_framework import Agent, MCPStdioTool, MCPStreamableHTTPTool

from carecompanion.orchestration import chat_client
from carecompanion.prompts import SCHEDULING

LEARN_MCP_URL = "https://learn.microsoft.com/api/mcp"


async def main() -> None:
    client = chat_client()

    print("--- Remote MCP server: Microsoft Learn ---")
    async with MCPStreamableHTTPTool(name="microsoft_learn", url=LEARN_MCP_URL) as learn:
        print("Discovered tools:", ", ".join(f.name for f in learn.functions))
        agent = Agent(
            client=client,
            name="docs_agent",
            instructions="Answer from Microsoft Learn search results only and include the source links.",
            tools=[learn],
        )
        print((await agent.run("What is a Microsoft Foundry project endpoint and where do I find it?")).text)

    print("\n--- Local MCP server: hospital tools ---")
    async with MCPStdioTool(
        name="hospital", command=sys.executable, args=["-m", "carecompanion.mcp_server"]
    ) as hospital:
        print("Discovered tools:", ", ".join(f.name for f in hospital.functions))
        agent = Agent(client=client, name="mcp_scheduler", instructions=SCHEDULING, tools=[hospital])
        print((await agent.run("What appointments does James Whitfield have coming up?")).text)


asyncio.run(main())

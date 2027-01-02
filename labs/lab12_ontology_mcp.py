"""Lab 12 (optional): a Foundry-model agent that queries the Fabric ontology over MCP.

Set FABRIC_WORKSPACE_ID and FABRIC_ONTOLOGY_ID first (both are in the ontology's URL).
Sign in with `az login` as a user: service principals are not supported by this MCP server.
"""

import asyncio
import os

from agent_framework import Agent, MCPStreamableHTTPTool

from carecompanion.config import credential
from carecompanion.orchestration import chat_client
from carecompanion.prompts import SAFETY_RULES

ENDPOINT = "https://api.fabric.microsoft.com/v1/mcp/dataPlane/workspaces/{}/items/{}/ontologyEndpoint"
INSTRUCTIONS = SAFETY_RULES + """
You answer hospital operations questions for staff, using only the ontology tools.
Look at the ontology's entity types and relationships before querying. If the tools cannot
answer, say so; never estimate a number or a name.
"""


async def main() -> None:
    workspace, ontology = os.getenv("FABRIC_WORKSPACE_ID"), os.getenv("FABRIC_ONTOLOGY_ID")
    if not workspace or not ontology:
        raise SystemExit("Set FABRIC_WORKSPACE_ID and FABRIC_ONTOLOGY_ID. See docs/labs/12-fabric-ontology.md.")
    token = credential().get_token("https://api.fabric.microsoft.com/.default").token

    async with MCPStreamableHTTPTool(
        name="hospital_ontology",
        url=ENDPOINT.format(workspace, ontology),
        static_headers={"Authorization": f"Bearer {token}"},
        load_prompts=False,
    ) as tools:
        print("Discovered tools:", ", ".join(f.name for f in tools.functions))
        agent = Agent(client=chat_client(), name="operations_agent", instructions=INSTRUCTIONS, tools=[tools])
        session = agent.create_session()
        for question in (
            "Which discharged patients still need a follow-up booked?",
            "Which patients were prescribed Apixaban?",
        ):
            print(f"\n> {question}\n{(await agent.run(question, session=session)).text}")


asyncio.run(main())

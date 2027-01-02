"""Lab 11 (optional): work with a partner's agent over the Agent2Agent (A2A) protocol.

Start the partner first, in a second terminal:
    python partner/diagnostics_center/server.py
Add --partner-only to run parts 1 and 2 without any Azure resources.
"""

import asyncio
import os
import sys

import httpx
from a2a.client.errors import A2AClientError

os.environ.setdefault("DIAGNOSTICS_A2A_URL", "http://127.0.0.1:9000/")
URL = os.environ["DIAGNOSTICS_A2A_URL"]


async def main() -> None:
    from carecompanion.a2a_client import partner_agent

    print("--- 1. Discover the partner through its Agent Card ---")
    async with partner_agent(URL) as (card, agent):
        print(f"{card.name} v{card.version}: {card.description}")
        print("Skills:", ", ".join(skill.name for skill in card.skills))
        print("Authentication:", ", ".join(card.security_schemes))
        async with httpx.AsyncClient() as anonymous:
            print("Call without a token: HTTP", (await anonymous.post(URL, json={})).status_code)

        print("\n--- 2. Call it directly over A2A ---")
        for message in (
            "Report status for patient P1001",
            "Report status for patient P1001, date of birth 2000-01-01",
            "Report status for patient P1001, date of birth 1961-03-14",
        ):
            print(f"> {message}\n{(await agent.run(message)).text}\n")

    if "--partner-only" in sys.argv:
        return

    print("--- 3. The care team uses the partner as one more specialist ---")
    from carecompanion.orchestration import CareTeam

    team = CareTeam()
    request = (
        "Maria Rivera's discharge note asks for a blood test before the cardiology visit. "
        "Check the diagnostic center, and book a Laboratory appointment only if the test has not been done."
    )
    print(f"Request: {request}\n")
    answer = await team.ask(request)
    for name, task in team.trace:
        print(f"  [{name}] {task}")
    print(f"\nCareCompanion: {answer}")


try:
    asyncio.run(main())
except (httpx.ConnectError, A2AClientError):
    raise SystemExit(f"Cannot reach the partner at {URL}. Start the partner server first.") from None

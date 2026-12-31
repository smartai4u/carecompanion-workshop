"""Lab 7: a coordinator with specialist agents, and a sequential pipeline."""

import asyncio

from carecompanion.documents import NOTES_DIR, note_markdown
from carecompanion.orchestration import CareTeam, after_visit_summary


async def main() -> None:
    team = CareTeam()
    request = (
        "Maria Rivera was just discharged. Check her discharge note for the cardiology follow-up "
        "requirement, and book one only if she does not already have a suitable appointment."
    )
    print(f"Request: {request}\n")
    answer = await team.ask(request)
    for name, task in team.trace:
        print(f"  [{name}] {task}")
    print(f"\nCareCompanion: {answer}\n")
    if team.sources:
        print(f"  [sources] {', '.join(team.sources)}\n")

    print("--- After-visit summary (sequential pipeline) ---")
    print(await after_visit_summary(note_markdown(NOTES_DIR / "discharge_maria_rivera.pdf")))


asyncio.run(main())

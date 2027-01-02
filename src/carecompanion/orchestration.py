"""Multi-agent workflows built with Microsoft Agent Framework."""

from __future__ import annotations

from typing import Annotated

from agent_framework import Agent, WorkflowBuilder, WorkflowContext, executor
from agent_framework.foundry import FoundryChatClient
from typing_extensions import Never

from . import prompts
from .config import credential, settings
from .documents import read_discharge_note
from .tools import book_appointment, get_appointments, get_today, lookup_patient


def chat_client() -> FoundryChatClient:
    return FoundryChatClient(
        project_endpoint=settings().project_endpoint,
        model=settings().chat_model,
        credential=credential(),
    )


def policy_tool(client: FoundryChatClient):
    """Hosted File Search over the policy vector store."""
    from .knowledge import ensure_vector_store

    return client.get_file_search_tool(vector_store_ids=[ensure_vector_store()])


def cited_files(response) -> list[str]:
    """File names that File Search cited in an agent response."""
    names = []
    for message in response.messages:
        for content in message.contents:
            for note in getattr(content, "annotations", None) or []:
                if note.get("type") == "citation" and note.get("url"):
                    names.append(note["url"])
    return list(dict.fromkeys(names))


class CareTeam:
    """A coordinator that calls specialist agents as tools and remembers the conversation."""

    def __init__(self, client: FoundryChatClient | None = None, policy=None):
        client = client or chat_client()
        self.trace: list[tuple[str, str]] = []
        self.sources: list[str] = []
        specialists = {
            "records_specialist": (
                "Looks up patients and their appointments.",
                prompts.RECORDS,
                [get_today, lookup_patient, get_appointments],
            ),
            "scheduling_specialist": (
                "Books appointments.",
                prompts.SCHEDULING,
                [get_today, lookup_patient, get_appointments, book_appointment],
            ),
            "policy_specialist": (
                "Answers hospital policy questions with citations.",
                prompts.POLICY,
                [policy or policy_tool(client)],
            ),
            "documents_specialist": (
                "Reads patient discharge notes.",
                prompts.DOCUMENTS,
                [read_discharge_note],
            ),
        }
        coordinator_instructions = prompts.COORDINATOR
        if settings().diagnostics_url:  # Lab 11: add the partner, reached over A2A
            from .a2a_client import get_diagnostic_reports

            specialists["diagnostics_specialist"] = (
                "Checks test report status at the external diagnostic center.",
                prompts.DIAGNOSTICS,
                [lookup_patient, get_diagnostic_reports],
            )
            coordinator_instructions += prompts.COORDINATOR_DIAGNOSTICS
        self.coordinator = Agent(
            client=client,
            name="coordinator",
            instructions=coordinator_instructions,
            tools=[
                self._delegate(name, Agent(client=client, name=name, instructions=instructions, tools=tools), description)
                for name, (description, instructions, tools) in specialists.items()
            ],
        )
        self.session = self.coordinator.create_session()

    def _delegate(self, name: str, agent: Agent, description: str):
        """Wrap a specialist as a tool and record each hand-off for the demo UI."""

        async def call(task: Annotated[str, "A complete, self-contained task for the specialist"]) -> str:
            self.trace.append((name, task))
            response = await agent.run(task)
            self.sources.extend(n for n in cited_files(response) if n not in self.sources)
            return response.text

        call.__name__ = name
        call.__doc__ = description
        return call

    async def ask(self, message: str) -> str:
        from .safety import screen

        self.trace, self.sources = [], []
        escalation = screen(message)
        if escalation:
            return escalation
        return (await self.coordinator.run(message, session=self.session)).text


async def after_visit_summary(discharge_markdown: str, client: FoundryChatClient | None = None) -> str:
    """Sequential workflow: extract key facts, then rewrite them in plain language.

    Each step passes its result on as the next agent's *input*. Handing over the whole
    conversation instead can make the second agent think the work is already done.
    """
    client = client or chat_client()
    extractor = Agent(client=client, name="fact_extractor", instructions=prompts.KEY_FACTS)
    writer = Agent(client=client, name="plain_language_writer", instructions=prompts.PLAIN_LANGUAGE)

    @executor(id="extract_facts")
    async def extract(markdown: str, ctx: WorkflowContext[str]) -> None:
        await ctx.send_message((await extractor.run(markdown)).text)

    @executor(id="write_summary")
    async def rewrite(facts: str, ctx: WorkflowContext[Never, str]) -> None:
        response = await writer.run(f"Rewrite these key facts for the patient:\n\n{facts}")
        await ctx.yield_output(response.text)

    workflow = WorkflowBuilder(start_executor=extract, output_from=[rewrite]).add_edge(extract, rewrite).build()
    outputs = (await workflow.run(discharge_markdown)).get_outputs()
    if not outputs:
        raise RuntimeError("The pipeline produced no output.")
    return outputs[-1]

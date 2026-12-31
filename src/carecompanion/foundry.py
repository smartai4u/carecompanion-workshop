"""Helpers for Foundry Agent Service (prompt agents) used by the single-agent labs."""

from __future__ import annotations

import json
from collections.abc import Callable
from functools import lru_cache
from typing import get_args, get_type_hints

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import FunctionTool, PromptAgentDefinition

from .config import credential, settings

MAX_TOOL_ROUNDS = 8


@lru_cache
def project_client() -> AIProjectClient:
    return AIProjectClient(endpoint=settings().project_endpoint, credential=credential())


@lru_cache
def openai_client():
    return project_client().get_openai_client()


def to_function_tool(function: Callable) -> FunctionTool:
    """Build a tool schema from a function whose parameters are all annotated strings."""
    hints = get_type_hints(function, include_extras=True)
    hints.pop("return", None)
    properties = {
        name: {"type": "string", "description": get_args(hint)[1] if get_args(hint) else name}
        for name, hint in hints.items()
    }
    return FunctionTool(
        name=function.__name__,
        description=(function.__doc__ or "").strip(),
        parameters={
            "type": "object",
            "properties": properties,
            "required": list(properties),
            "additionalProperties": False,
        },
        strict=True,
    )


def create_agent(name: str, instructions: str, tools: list | None = None):
    """Create a new version of a prompt agent."""
    return project_client().agents.create_version(
        agent_name=name,
        definition=PromptAgentDefinition(
            model=settings().chat_model, instructions=instructions, tools=tools or []
        ),
    )


class Chat:
    """A multi-turn conversation with a prompt agent. Foundry stores the history."""

    def __init__(self, agent_name: str, functions: list[Callable] | None = None):
        self._client = openai_client()
        self._reference = {"agent_reference": {"name": agent_name, "type": "agent_reference"}}
        self._functions = {f.__name__: f for f in functions or []}
        self.conversation_id = self._client.conversations.create().id
        self.tool_calls: list[tuple[str, str]] = []
        self.last_response = None

    def _create(self, payload):
        return self._client.responses.create(
            conversation=self.conversation_id, input=payload, extra_body=self._reference
        )

    def send(self, message: str) -> str:
        self.tool_calls = []
        response = self._create(message)
        for _ in range(MAX_TOOL_ROUNDS):
            calls = [item for item in response.output if item.type == "function_call"]
            if not calls:
                break
            results = []
            for call in calls:
                self.tool_calls.append((call.name, call.arguments))
                results.append(
                    {"type": "function_call_output", "call_id": call.call_id, "output": self._run(call)}
                )
            response = self._create(results)
        self.last_response = response
        return response.output_text

    def _run(self, call) -> str:
        function = self._functions.get(call.name)
        if function is None:
            return json.dumps({"error": f"Unknown tool {call.name}"})
        try:
            return function(**json.loads(call.arguments or "{}"))
        except (TypeError, json.JSONDecodeError) as error:
            return json.dumps({"error": str(error)})

    def citations(self) -> list[str]:
        """File names cited by the last answer (from the file search tool)."""
        names = []
        for item in getattr(self.last_response, "output", []):
            for part in getattr(item, "content", None) or []:
                for note in getattr(part, "annotations", None) or []:
                    name = getattr(note, "filename", None)
                    if name and name not in names:
                        names.append(name)
        return names


def console_chat(chat: Chat, intro: str) -> None:
    """Small REPL used by the labs. Applies the emergency screen before the model."""
    from .safety import screen

    print(f"{intro}\nType 'exit' to quit.\n")
    while True:
        try:
            message = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if message.lower() in {"exit", "quit"}:
            break
        if not message:
            continue
        escalation = screen(message)
        if escalation:
            print(f"CareCompanion: {escalation}\n")
            continue
        answer = chat.send(message)
        for name, arguments in chat.tool_calls:
            print(f"  [tool] {name}({arguments})")
        print(f"CareCompanion: {answer}")
        if chat.citations():
            print(f"  [sources] {', '.join(chat.citations())}")
        print()

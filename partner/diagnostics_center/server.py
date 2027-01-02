"""Publish the BrightLab agent over A2A.

Run:  python partner/diagnostics_center/server.py
Agent Card:  http://127.0.0.1:9000/.well-known/agent-card.json
"""

from __future__ import annotations

import os

import uvicorn
from a2a.helpers import new_task_from_user_message, new_text_part
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore, TaskUpdater
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentInterface,
    AgentSkill,
    HTTPAuthSecurityScheme,
    SecurityRequirement,
    SecurityScheme,
)
from starlette.applications import Starlette
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from agent import build_graph

HOST = "127.0.0.1"  # local demo only
PORT = int(os.getenv("DIAGNOSTICS_PORT", "9000"))
# A placeholder for a local demo, not a secret. A real partner would use OAuth 2.0.
TOKEN = os.getenv("DIAGNOSTICS_A2A_TOKEN", "demo-token-not-a-secret")


def agent_card(url: str) -> AgentCard:
    card = AgentCard(
        name="BrightLab Diagnostics Agent",
        description="Reports whether a patient's diagnostic tests are complete.",
        version="1.0.0",
        supported_interfaces=[AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")],
        capabilities=AgentCapabilities(streaming=False),
        default_input_modes=["text/plain"],
        default_output_modes=["text/plain"],
        skills=[
            AgentSkill(
                id="report_status",
                name="Diagnostic report status",
                description="Test names, status and result dates. Needs patient ID and date of birth.",
                tags=["diagnostics", "laboratory", "radiology"],
                examples=["Report status for patient P1001, date of birth 1961-03-14"],
            )
        ],
    )
    card.security_schemes["bearer"].CopyFrom(
        SecurityScheme(http_auth_security_scheme=HTTPAuthSecurityScheme(scheme="bearer"))
    )
    requirement = SecurityRequirement()
    requirement.schemes["bearer"].SetInParent()
    card.security_requirements.append(requirement)
    return card


class LangGraphExecutor(AgentExecutor):
    """The only A2A-specific code: turn a message into a graph run and a task result."""

    def __init__(self):
        self.graph = build_graph()

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        task = context.current_task
        if task is None:
            task = new_task_from_user_message(context.message)
            await event_queue.enqueue_event(task)
        updater = TaskUpdater(event_queue, task.id, task.context_id)
        await updater.start_work()

        result = await self.graph.ainvoke({"request": context.get_user_input()})
        parts = [new_text_part(result["reply"])]
        if result["outcome"] == "completed":
            await updater.add_artifact(parts, name="report_status")
            await updater.complete()
        elif result["outcome"] == "input_required":
            await updater.requires_input(updater.new_agent_message(parts))
        else:
            # Also sent as an artifact: some clients read only artifacts from a finished task.
            await updater.add_artifact(parts, name="refusal")
            await updater.reject(updater.new_agent_message(parts))

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        await TaskUpdater(event_queue, context.task_id, context.context_id).cancel()


def build_app(url: str = f"http://{HOST}:{PORT}/", token: str = TOKEN) -> Starlette:
    card = agent_card(url)
    handler = DefaultRequestHandler(
        agent_executor=LangGraphExecutor(), task_store=InMemoryTaskStore(), agent_card=card
    )
    async def require_token(request, call_next):
        # The Agent Card is public so that callers can discover how to authenticate.
        if not request.url.path.startswith("/.well-known/"):
            if request.headers.get("authorization") != f"Bearer {token}":
                return JSONResponse({"error": "unauthorized"}, status_code=401)
        return await call_next(request)

    app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
    app.add_middleware(BaseHTTPMiddleware, dispatch=require_token)
    return app


if __name__ == "__main__":
    uvicorn.run(build_app(), host=HOST, port=PORT)

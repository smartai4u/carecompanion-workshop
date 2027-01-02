"""BrightLab Diagnostics: a stand-in for a partner's agent on a non-Microsoft platform.

It is built with LangGraph and knows nothing about CareCompanion. The hospital can only reach
it through the A2A protocol. The steps are rule-based, so it needs no model or API key.
A real partner agent would use its own models behind the same A2A interface.
"""

from __future__ import annotations

import json
import re
from datetime import date, timedelta
from pathlib import Path
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

REPORTS = Path(__file__).with_name("reports.json")


class State(TypedDict, total=False):
    request: str
    patient_id: str
    date_of_birth: str
    outcome: str  # "completed", "input_required" or "rejected"
    reply: str


def parse(state: State) -> State:
    patient = re.search(r"\bP\d{4}\b", state["request"], re.IGNORECASE)
    born = re.search(r"\b\d{4}-\d{2}-\d{2}\b", state["request"])
    return {
        "patient_id": patient.group(0).upper() if patient else "",
        "date_of_birth": born.group(0) if born else "",
    }


def verify(state: State) -> State:
    if not state["patient_id"] or not state["date_of_birth"]:
        return {
            "outcome": "input_required",
            "reply": "Send the patient ID (for example P1001) and date of birth (YYYY-MM-DD).",
        }
    record = json.loads(REPORTS.read_text(encoding="utf-8")).get(state["patient_id"])
    if record is None or record["date_of_birth"] != state["date_of_birth"]:
        # One message for both cases, so callers cannot probe which patient IDs exist.
        return {"outcome": "rejected", "reply": "No records match that patient ID and date of birth."}
    return {"outcome": "completed"}


def report_status(state: State) -> State:
    record = json.loads(REPORTS.read_text(encoding="utf-8"))[state["patient_id"]]
    lines = [f"BrightLab Diagnostics report status for {state['patient_id']}:"]
    for item in record["reports"]:
        when = ""
        if item["days_ago"] is not None:
            when = f", resulted {(date.today() - timedelta(days=item['days_ago'])).isoformat()}"
        lines.append(f"- {item['report_id']} {item['test']}: {item['status']}{when}")
    lines.append("Result values are released only to the treating clinician.")
    return {"reply": "\n".join(lines)}


def build_graph():
    graph = StateGraph(State)
    graph.add_node("parse", parse)
    graph.add_node("verify", verify)
    graph.add_node("report_status", report_status)
    graph.add_edge(START, "parse")
    graph.add_edge("parse", "verify")
    graph.add_conditional_edges(
        "verify", lambda s: "report_status" if s["outcome"] == "completed" else END, ["report_status", END]
    )
    graph.add_edge("report_status", END)
    return graph.compile()

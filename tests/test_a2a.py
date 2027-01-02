"""Offline tests for Lab 11. Skipped unless requirements-a2a.txt is installed."""

import asyncio
import sys
from pathlib import Path

import pytest

pytest.importorskip("a2a")
pytest.importorskip("langgraph")

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "partner" / "diagnostics_center"))

import httpx  # noqa: E402
from a2a.client import A2ACardResolver  # noqa: E402
from agent import build_graph  # noqa: E402
from agent_framework.a2a import A2AAgent  # noqa: E402
from server import build_app  # noqa: E402

from carecompanion.a2a_client import minimal_request  # noqa: E402


@pytest.mark.parametrize(
    ("request_text", "outcome"),
    [
        ("Report status for patient P1001", "input_required"),
        ("patient P1001, date of birth 2000-01-01", "rejected"),
        ("patient P9999, date of birth 1961-03-14", "rejected"),
        ("patient P1001, date of birth 1961-03-14", "completed"),
    ],
)
def test_partner_verifies_identity(request_text, outcome):
    assert build_graph().invoke({"request": request_text})["outcome"] == outcome


def test_partner_releases_status_but_no_values():
    reply = build_graph().invoke({"request": "P1001 1961-03-14"})["reply"]
    assert "Kidney function panel: final" in reply
    assert "only to the treating clinician" in reply


def test_only_id_and_date_of_birth_leave_the_hospital():
    assert minimal_request("P1001") == "Report status for patient P1001, date of birth 1961-03-14"
    assert minimal_request("P9999") is None


def test_agent_card_is_public_but_calls_need_the_token():
    async def check():
        transport = httpx.ASGITransport(app=build_app(token="t"))
        async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:9000") as client:
            card = await client.get("/.well-known/agent-card.json")
            assert card.status_code == 200 and card.json()["name"] == "BrightLab Diagnostics Agent"
            assert (await client.post("/", json={})).status_code == 401

    asyncio.run(check())


@pytest.mark.parametrize(
    ("request_text", "expected"),
    [
        ("Report status for patient P1001", "date of birth"),
        ("patient P1001, date of birth 2000-01-01", "No records match"),
        ("patient P1001, date of birth 1961-03-14", "Complete blood count: final"),
    ],
)
def test_reply_reaches_the_client_over_a2a(request_text, expected):
    """A real client and server exchange, in memory."""

    async def ask() -> str:
        url = "http://127.0.0.1:9000"
        transport = httpx.ASGITransport(app=build_app(url=url + "/", token="t"))
        headers = {"Authorization": "Bearer t"}
        async with httpx.AsyncClient(transport=transport, base_url=url, headers=headers) as client:
            card = await A2ACardResolver(client, url).get_agent_card()
            return (await A2AAgent(agent_card=card, http_client=client).run(request_text)).text

    assert expected in asyncio.run(ask())

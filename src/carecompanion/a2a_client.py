"""Hospital side of Lab 11: talk to a partner agent over the A2A protocol."""

from __future__ import annotations

import os
from contextlib import asynccontextmanager
from typing import Annotated

import httpx
from a2a.client import A2ACardResolver
from a2a.client.errors import A2AClientError
from agent_framework.a2a import A2AAgent

from .config import settings
from .tools import store

DEFAULT_TOKEN = "demo-token-not-a-secret"  # matches the local demo partner


@asynccontextmanager
async def partner_agent(url: str | None = None, token: str | None = None):
    """Discover the partner through its Agent Card, then yield (card, agent)."""
    url = url or settings().diagnostics_url
    token = token or os.getenv("DIAGNOSTICS_A2A_TOKEN", DEFAULT_TOKEN)
    async with httpx.AsyncClient(headers={"Authorization": f"Bearer {token}"}, timeout=30) as http:
        card = await A2ACardResolver(http, url).get_agent_card()
        # Send the token only to the host we were configured with, whatever the card says.
        for interface in card.supported_interfaces:
            if httpx.URL(interface.url).netloc != httpx.URL(url).netloc:
                raise ValueError(f"Agent Card points to another host: {interface.url}")
        yield card, A2AAgent(name="brightlab_diagnostics", agent_card=card, http_client=http)


def minimal_request(patient_id: str) -> str | None:
    """The only data that leaves the hospital: patient ID and date of birth."""
    patient = next((p for p in store.patients() if p["patient_id"] == patient_id), None)
    if patient is None:
        return None
    return f"Report status for patient {patient_id}, date of birth {patient['date_of_birth']}"


async def get_diagnostic_reports(
    patient_id: Annotated[str, "Patient ID returned by lookup_patient"],
) -> str:
    """Ask the external diagnostic center which of a patient's test reports are ready."""
    request = minimal_request(patient_id)
    if request is None:
        return f"No patient with ID {patient_id}. Look the patient up first."
    try:
        async with partner_agent() as (_, agent):
            return (await agent.run(request)).text
    except (httpx.HTTPError, A2AClientError, ValueError) as error:
        return f"The diagnostic center could not be reached ({type(error).__name__}). Do not guess results."

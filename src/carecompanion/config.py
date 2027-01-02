"""Settings loaded from .env and the Azure credential shared by all modules."""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "output"


@dataclass(frozen=True)
class Settings:
    project_endpoint: str
    resource_endpoint: str
    chat_model: str
    embedding_model: str
    search_endpoint: str
    app_insights_connection_string: str
    diagnostics_url: str = ""  # Lab 11: A2A address of the partner agent


@lru_cache
def settings() -> Settings:
    load_dotenv(ROOT / ".env", encoding="utf-8-sig")
    endpoint = os.getenv("FOUNDRY_PROJECT_ENDPOINT", "")
    if not endpoint:
        raise SystemExit("FOUNDRY_PROJECT_ENDPOINT is not set. Run scripts/setup.ps1 (or setup.sh) first.")
    return Settings(
        project_endpoint=endpoint,
        resource_endpoint=os.getenv("FOUNDRY_RESOURCE_ENDPOINT") or endpoint.split("/api/projects/")[0] + "/",
        chat_model=os.getenv("CHAT_MODEL", "gpt-5.4-mini"),
        embedding_model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-large"),
        search_endpoint=os.getenv("SEARCH_ENDPOINT", ""),
        app_insights_connection_string=os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING", ""),
        diagnostics_url=os.getenv("DIAGNOSTICS_A2A_URL", ""),
    )


@lru_cache
def credential():
    """Keyless authentication: uses your `az login` or a managed identity."""
    from azure.identity import DefaultAzureCredential

    return DefaultAzureCredential()

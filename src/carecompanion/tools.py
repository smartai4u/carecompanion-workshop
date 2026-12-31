"""Function tools. Plain Python functions that agents (and the MCP server) can call."""

from __future__ import annotations

import json
from typing import Annotated

from .store import HospitalStore

store = HospitalStore()


def get_today() -> str:
    """Return today's date in YYYY-MM-DD format with the weekday name."""
    return store.today.strftime("%Y-%m-%d (%A)")


def lookup_patient(name: Annotated[str, "Patient's full or partial name"]) -> str:
    """Find patients by name. Returns patient IDs and dates of birth to tell people apart."""
    matches = [
        {k: p[k] for k in ("patient_id", "name", "date_of_birth")} for p in store.find_patients(name)
    ]
    return json.dumps({"matches": matches})


def get_appointments(patient_id: Annotated[str, "Patient ID such as P1001"]) -> str:
    """List a patient's upcoming appointments."""
    return json.dumps({"appointments": store.upcoming_appointments(patient_id)})


def book_appointment(
    patient_id: Annotated[str, "Patient ID returned by lookup_patient"],
    department: Annotated[str, "Cardiology, Primary Care, Orthopedics, Laboratory or Radiology"],
    date: Annotated[str, "Date as YYYY-MM-DD"],
    reason: Annotated[str, "Short reason for the visit"],
) -> str:
    """Book a new appointment. Only call this when the user has asked for a booking."""
    try:
        return json.dumps({"booked": store.book(patient_id, department, date, reason)})
    except ValueError as error:
        return json.dumps({"error": str(error)})


SCHEDULING_TOOLS = [get_today, lookup_patient, get_appointments, book_appointment]

"""Offline tests: no Azure resources needed."""

from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest

from carecompanion import safety
from carecompanion.documents import find_note
from carecompanion.foundry import to_function_tool
from carecompanion.knowledge import policy_files, split_sections
from carecompanion.orchestration import cited_files
from carecompanion.store import HospitalStore
from carecompanion.tools import SCHEDULING_TOOLS

TODAY = date(2027, 3, 1)  # a Monday


@pytest.fixture
def store(tmp_path: Path) -> HospitalStore:
    return HospitalStore(state_file=tmp_path / "appointments.json", today=TODAY)


def test_seed_appointments_are_in_the_future(store):
    assert all(a["date"] > TODAY.isoformat() for a in store.appointments())


def test_find_patient_matches_whole_words(store):
    assert [p["patient_id"] for p in store.find_patients("maria rivera")] == ["P1001"]
    assert [p["patient_id"] for p in store.find_patients("Rivera")] == ["P1001"]
    assert store.find_patients("Mar") == []
    assert store.find_patients("  ") == []


def test_booking_is_saved_and_listed(store):
    booking = store.book("P1001", "Laboratory", "2027-03-05", "Blood test")
    assert booking["appointment_id"] == "A5007"
    assert booking["time"] == "07:30"
    assert booking["appointment_id"] in [a["appointment_id"] for a in store.upcoming_appointments("P1001")]


@pytest.mark.parametrize(
    ("patient", "department", "day", "message"),
    [
        ("P9999", "Cardiology", "2027-03-05", "No patient"),
        ("P1001", "Dentistry", "2027-03-05", "Unknown department"),
        ("P1001", "Cardiology", "05/03/2027", "YYYY-MM-DD"),
        ("P1001", "Cardiology", "2027-03-01", "Date must be after"),
        ("P1001", "Cardiology", "2029-01-01", "Date must be after"),
        ("P1001", "Cardiology", "2027-03-07", "Sundays"),
    ],
)
def test_invalid_bookings_are_rejected(store, patient, department, day, message):
    with pytest.raises(ValueError, match=message):
        store.book(patient, department, day, "x")


def test_duplicate_booking_is_rejected(store):
    store.book("P1002", "Cardiology", "2027-03-05", "x")
    with pytest.raises(ValueError, match="already has"):
        store.book("P1002", "Cardiology", "2027-03-05", "x")


@pytest.mark.parametrize(
    "message",
    [
        "My father has chest pain",
        "She can't breathe",
        "He is unconscious on the floor",
        "I want to kill myself",
        "she said she wants to end her life",
        "I think he is having a stroke",
    ],
)
def test_emergencies_are_escalated(message):
    assert safety.screen(message) is not None


@pytest.mark.parametrize(
    "message",
    ["What are the ICU visiting hours?", "Book a chest X-ray", "Is the lab open on Saturday?"],
)
def test_routine_requests_are_not_escalated(message):
    assert safety.screen(message) is None


def test_tool_schema_is_strict():
    schema = to_function_tool(SCHEDULING_TOOLS[-1])
    assert schema.name == "book_appointment"
    assert schema.parameters["required"] == ["patient_id", "department", "date", "reason"]
    assert schema.strict is True


def test_policies_split_into_titled_sections():
    chunks = [c for p in policy_files() for c in split_sections(p.read_text(encoding="utf-8"), p.name)]
    assert len({c["id"] for c in chunks}) == len(chunks) > 10
    assert all(c["content"] and ":" in c["title"] for c in chunks)


def test_cited_files_are_collected_once():
    note = {"type": "citation", "url": "visiting-hours.md"}
    content = SimpleNamespace(annotations=[note, note])
    response = SimpleNamespace(messages=[SimpleNamespace(contents=[content, SimpleNamespace(annotations=None)])])
    assert cited_files(response) == ["visiting-hours.md"]


def test_discharge_note_lookup():
    assert find_note("Maria Rivera").name == "discharge_maria_rivera.pdf"
    assert find_note("Nobody") is None
    assert find_note("") is None

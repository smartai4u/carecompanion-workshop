"""A tiny JSON-backed hospital system. Stands in for a real scheduling database."""

from __future__ import annotations

import json
import threading
from datetime import date, datetime, timedelta
from pathlib import Path

from .config import DATA_DIR, OUTPUT_DIR

SLOT_TIMES = ["07:30", "08:45", "09:30", "10:00", "11:15", "14:00", "15:30"]
MAX_DAYS_AHEAD = 365


class HospitalStore:
    """Reads seed data and keeps bookings in a runtime file, so the seed stays clean."""

    def __init__(self, data_dir: Path = DATA_DIR, state_file: Path | None = None, today: date | None = None):
        self._data_dir = data_dir
        self._state_file = state_file or OUTPUT_DIR / "appointments.json"
        self._today = today
        self._lock = threading.Lock()

    @property
    def today(self) -> date:
        return self._today or date.today()

    def _load(self, name: str) -> list[dict]:
        return json.loads((self._data_dir / name).read_text(encoding="utf-8"))

    def patients(self) -> list[dict]:
        return self._load("patients.json")

    def doctors(self) -> list[dict]:
        return self._load("doctors.json")

    def appointments(self) -> list[dict]:
        if self._state_file.exists():
            return json.loads(self._state_file.read_text(encoding="utf-8"))
        seeded = []
        for item in self._load("appointments.json"):
            item = dict(item)
            item["date"] = (self.today + timedelta(days=item.pop("days_from_today"))).isoformat()
            seeded.append(item)
        self._save(seeded)
        return seeded

    def _save(self, appointments: list[dict]) -> None:
        self._state_file.parent.mkdir(parents=True, exist_ok=True)
        self._state_file.write_text(json.dumps(appointments, indent=2), encoding="utf-8")

    def reset(self) -> None:
        self._state_file.unlink(missing_ok=True)

    def find_patients(self, name: str) -> list[dict]:
        words = name.lower().split()
        if not words:
            return []
        return [p for p in self.patients() if all(w in p["name"].lower().split() for w in words)]

    def upcoming_appointments(self, patient_id: str) -> list[dict]:
        doctors = {d["doctor_id"]: d for d in self.doctors()}
        found = [
            {**a, "doctor": doctors[a["doctor_id"]]["name"], "department": doctors[a["doctor_id"]]["department"]}
            for a in self.appointments()
            if a["patient_id"] == patient_id and a["date"] >= self.today.isoformat()
        ]
        return sorted(found, key=lambda a: (a["date"], a["time"]))

    def book(self, patient_id: str, department: str, on: str, reason: str) -> dict:
        """Validate and create a booking. Raises ValueError with a message the model can relay."""
        if not any(p["patient_id"] == patient_id for p in self.patients()):
            raise ValueError(f"No patient with ID {patient_id}. Look the patient up first.")
        doctors = {d["department"].lower(): d for d in self.doctors()}
        doctor = doctors.get(department.strip().lower())
        if doctor is None:
            names = ", ".join(d["department"] for d in self.doctors())
            raise ValueError(f"Unknown department '{department}'. Choose one of: {names}.")
        try:
            day = datetime.strptime(on, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError("Date must be in YYYY-MM-DD format.") from None
        if not self.today < day <= self.today + timedelta(days=MAX_DAYS_AHEAD):
            raise ValueError(f"Date must be after {self.today.isoformat()} and within one year.")
        if day.weekday() == 6:
            raise ValueError("Clinics are closed on Sundays. Choose another day.")

        with self._lock:
            appointments = self.appointments()
            if any(a["patient_id"] == patient_id and a["date"] == on and a["doctor_id"] == doctor["doctor_id"] for a in appointments):
                raise ValueError("The patient already has an appointment with this department on that date.")
            taken = {a["time"] for a in appointments if a["date"] == on and a["doctor_id"] == doctor["doctor_id"]}
            free = next((t for t in SLOT_TIMES if t not in taken), None)
            if free is None:
                raise ValueError("No free slots on that date. Choose another day.")
            next_id = max((int(a["appointment_id"][1:]) for a in appointments), default=5000) + 1
            booking = {
                "appointment_id": f"A{next_id}",
                "patient_id": patient_id,
                "doctor_id": doctor["doctor_id"],
                "date": on,
                "time": free,
                "reason": reason.strip() or "Follow-up",
            }
            self._save([*appointments, booking])
        return {**booking, "doctor": doctor["name"], "department": doctor["department"]}

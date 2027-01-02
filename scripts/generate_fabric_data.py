"""Generate the Lab 12 tables and the expected answers. All data is synthetic.

Run:  python scripts/generate_fabric_data.py
Writes CSV files and answers.md to output/fabric. Dates are relative to the day you run it,
so the "next 14 days" questions keep working.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "output" / "fabric"
LOW_OXYGEN = 92

EXTRA_PATIENTS = [
    "Lena Fischer", "Diego Alvarez", "Yuki Sato", "Fatima Zahra", "Noah Bennett", "Priya Nair",
    "Tomas Novak", "Amara Okoye", "Elif Demir", "Marco Conti", "Hannah Cohen", "Kwame Mensah",
    "Ingrid Solberg", "Ravi Shankar", "Zoe Laurent", "Samuel Adeyemi",
]
MEDICATIONS = [
    ("M01", "Metoprolol succinate", "Beta blocker"),
    ("M02", "Apixaban", "Anticoagulant"),
    ("M03", "Atorvastatin", "Statin"),
    ("M04", "Amoxicillin-clavulanate", "Antibiotic"),
    ("M05", "Acetaminophen", "Analgesic"),
    ("M06", "Lisinopril", "ACE inhibitor"),
]
WARDS = [("W1", "Cardiac Care", "DEP1"), ("W2", "General Medicine", "DEP6"),
         ("W3", "Intensive Care", "DEP7"), ("W4", "Orthopaedic", "DEP3")]
DEPARTMENTS = ["Cardiology", "Primary Care", "Orthopedics", "Laboratory", "Radiology",
               "General Medicine", "Intensive Care"]


def build(today: date) -> dict[str, list[dict]]:
    rng = random.Random(2027)  # same data on every run for the same date
    day = lambda offset: (today + timedelta(days=offset)).isoformat()
    read = lambda name: json.loads((DATA / name).read_text(encoding="utf-8"))

    departments = [{"department_id": f"DEP{i}", "department_name": n} for i, n in enumerate(DEPARTMENTS, 1)]
    department_id = {d["department_name"]: d["department_id"] for d in departments}
    clinicians = [
        {"clinician_id": d["doctor_id"], "clinician_name": d["name"], "department_id": department_id[d["department"]]}
        for d in read("doctors.json")
    ] + [
        {"clinician_id": "D06", "clinician_name": "Dr. Nadia Petrova", "department_id": "DEP6"},
        {"clinician_id": "D07", "clinician_name": "Dr. Kofi Asante", "department_id": "DEP7"},
    ]
    clinician_department = {c["clinician_id"]: c["department_id"] for c in clinicians}

    patients = read("patients.json")
    for number, name in enumerate(EXTRA_PATIENTS, start=1009):
        born = date(1940, 1, 1) + timedelta(days=rng.randrange(25000))
        patients.append({"patient_id": f"P{number}", "name": name, "date_of_birth": born.isoformat(),
                         "phone": f"555-{number - 860:04d}"})
    patients = [{"patient_id": p["patient_id"], "patient_name": p["name"],
                 "date_of_birth": p["date_of_birth"], "phone": p["phone"]} for p in patients]

    wards = [{"ward_id": w, "ward_name": n, "department_id": d} for w, n, d in WARDS]
    beds = [{"bed_id": f"{w}-B{i}", "bed_label": f"{name} bed {i}", "ward_id": w, "bed_status": "free"}
            for w, name, _ in WARDS for i in range(1, 7)]

    admissions, follow_ups, prescriptions = [], [], []

    def admit(patient, bed, clinician, start, end, diagnosis, medicines=(), follow=()):
        admission_id = f"ADM{len(admissions) + 1:03d}"
        admissions.append({
            "admission_id": admission_id, "patient_id": patient, "bed_id": bed, "clinician_id": clinician,
            "admitted_date": day(start), "discharged_date": "" if end is None else day(end),
            "admission_status": "inpatient" if end is None else "discharged", "diagnosis": diagnosis,
        })
        if end is None:
            next(b for b in beds if b["bed_id"] == bed)["bed_status"] = "occupied"
        for medication, dose, schedule in medicines:
            prescriptions.append({"prescription_id": f"RX{len(prescriptions) + 1:03d}", "admission_id": admission_id,
                                  "patient_id": patient, "medication_id": medication, "dose": dose, "schedule": schedule})
        for department, within in follow:
            follow_ups.append({"follow_up_id": f"FU{len(follow_ups) + 1:03d}", "admission_id": admission_id,
                               "patient_id": patient, "department_id": department_id[department],
                               "due_date": day(end + within), "booking_status": "not booked"})

    # Discharged. Maria and Chen match the discharge notes used in the other labs.
    admit("P1001", "W1-B1", "D01", -12, -8, "Atrial fibrillation",
          [("M01", "50 mg", "Once daily"), ("M02", "5 mg", "Twice daily"), ("M03", "20 mg", "Bedtime")],
          [("Cardiology", 21)])
    admit("P1004", "W2-B1", "D02", -9, -4, "Community-acquired pneumonia",
          [("M04", "875/125 mg", "Twice daily"), ("M05", "500 mg", "If needed")],
          [("Primary Care", 7), ("Radiology", 42)])
    admit("P1007", "W4-B1", "D03", -10, -6, "Wrist fracture", [("M05", "500 mg", "If needed")], [("Orthopedics", 14)])
    admit("P1009", "W1-B2", "D01", -15, -11, "Heart failure review", [("M06", "10 mg", "Once daily")], [("Cardiology", 20)])

    # Still in hospital.
    current = [
        ("P1008", "W1-B3", "D01", "Hypertensive urgency", [("M06", "20 mg", "Once daily")]),
        ("P1010", "W1-B4", "D01", "Atrial flutter", [("M02", "5 mg", "Twice daily")]),
        ("P1011", "W2-B2", "D06", "Cellulitis", [("M04", "875/125 mg", "Twice daily")]),
        ("P1012", "W2-B3", "D06", "Pneumonia", [("M04", "875/125 mg", "Twice daily")]),
        ("P1013", "W2-B4", "D06", "Dehydration", []),
        ("P1014", "W3-B1", "D07", "Sepsis", [("M04", "875/125 mg", "Twice daily")]),
        ("P1015", "W3-B2", "D07", "Post-operative monitoring", [("M02", "2.5 mg", "Twice daily")]),
        ("P1016", "W4-B2", "D03", "Hip replacement", [("M05", "1 g", "Every 8 hours")]),
    ]
    for offset, (patient, bed, clinician, diagnosis, medicines) in enumerate(current):
        admit(patient, bed, clinician, -1 - offset % 4, None, diagnosis, medicines)

    appointments = []

    def appoint(patient, clinician, offset, reason):
        appointments.append({
            "appointment_id": f"A{5001 + len(appointments)}", "patient_id": patient, "clinician_id": clinician,
            "department_id": clinician_department[clinician], "appointment_date": day(offset),
            "appointment_status": "booked" if offset >= 0 else "completed", "reason": reason,
        })

    for a in read("appointments.json"):
        appoint(a["patient_id"], a["doctor_id"], a["days_from_today"], a["reason"])
    appoint("P1009", "D01", 6, "Heart failure follow-up")
    for number in range(1017, 1025):
        appoint(f"P{number}", rng.choice(["D01", "D02", "D03", "D05"]), rng.randrange(1, 25), "Routine review")

    for item in follow_ups:
        if any(a["patient_id"] == item["patient_id"] and a["department_id"] == item["department_id"]
               and day(0) <= a["appointment_date"] <= item["due_date"] for a in appointments):
            item["booking_status"] = "booked"

    centres = [{"centre_id": "DC1", "centre_name": "Happiest Hospital Laboratory", "centre_type": "internal"},
               {"centre_id": "DC2", "centre_name": "BrightLab Diagnostics", "centre_type": "partner"}]
    tests = []
    for patient, centre, name, status, offset in [
        ("P1001", "DC2", "Kidney function panel", "final", -2),
        ("P1001", "DC2", "Complete blood count", "final", -2),
        ("P1004", "DC2", "Repeat chest X-ray", "not yet performed", None),
        ("P1006", "DC1", "Fasting blood glucose", "not yet performed", None),
        ("P1008", "DC1", "Kidney function panel", "pending", None),
        ("P1009", "DC1", "BNP blood test", "not yet performed", None),
        ("P1014", "DC1", "Blood culture", "pending", None),
        ("P1016", "DC2", "Hip X-ray", "final", -1),
    ]:
        tests.append({"test_id": f"T{len(tests) + 1:03d}", "patient_id": patient, "centre_id": centre,
                      "test_name": name, "test_status": status, "result_date": "" if offset is None else day(offset)})

    # Six hours of bedside monitor readings, every 15 minutes, for current inpatients.
    start = datetime.combine(today, datetime.min.time()) + timedelta(hours=2)
    readings = []
    for admission in (a for a in admissions if a["admission_status"] == "inpatient"):
        for step in range(24):
            deteriorating = admission["patient_id"] == "P1014" and step >= 16
            readings.append({
                "admission_id": admission["admission_id"],
                "recorded_at": (start + timedelta(minutes=15 * step)).isoformat() + "Z",
                "heart_rate": rng.randrange(112, 126) if deteriorating else rng.randrange(64, 92),
                "oxygen_saturation": rng.randrange(86, 91) if deteriorating else rng.randrange(95, 100),
            })

    return {
        "departments": departments, "clinicians": clinicians, "patients": patients, "wards": wards, "beds": beds,
        "admissions": admissions, "appointments": appointments, "follow_ups": follow_ups,
        "medications": [{"medication_id": i, "medication_name": n, "drug_class": c} for i, n, c in MEDICATIONS],
        "prescriptions": prescriptions, "diagnostic_centres": centres, "diagnostic_tests": tests,
        "vital_readings": readings,
    }


def answers(tables: dict[str, list[dict]], today: date) -> dict[str, list[str]]:
    """The correct answer to each business question, computed straight from the tables."""
    patient = {p["patient_id"]: p["patient_name"] for p in tables["patients"]}
    department = {d["department_id"]: d["department_name"] for d in tables["departments"]}
    ward_of_bed = {b["bed_id"]: b["ward_id"] for b in tables["beds"]}
    ward = {w["ward_id"]: w["ward_name"] for w in tables["wards"]}
    inpatients = [a for a in tables["admissions"] if a["admission_status"] == "inpatient"]
    horizon = (today + timedelta(days=14)).isoformat()
    by_admission = {a["admission_id"]: a["patient_id"] for a in tables["admissions"]}

    return {
        "1. Which discharged patients still need a follow-up booked?": [
            f"{patient[f['patient_id']]}: {department[f['department_id']]}, due {f['due_date']}"
            for f in tables["follow_ups"] if f["booking_status"] == "not booked"
        ],
        "2. How many beds are occupied in each ward?": [
            f"{ward[w]}: {sum(ward_of_bed[a['bed_id']] == w for a in inpatients)} of "
            f"{sum(b == w for b in ward_of_bed.values())}" for w in ward
        ],
        "3. Which patients were prescribed Apixaban?": sorted(
            {patient[r["patient_id"]] for r in tables["prescriptions"] if r["medication_id"] == "M02"}
        ),
        "4. Dr. Priya Raman is away for 14 days. Which appointments are affected?": [
            f"{a['appointment_id']} {patient[a['patient_id']]} on {a['appointment_date']}"
            for a in tables["appointments"]
            if a["clinician_id"] == "D01" and today.isoformat() <= a["appointment_date"] <= horizon
        ],
        "5. Which test results are still outstanding?": [
            f"{patient[t['patient_id']]}: {t['test_name']} ({t['test_status']})"
            for t in tables["diagnostic_tests"] if t["test_status"] != "final"
        ],
        "6. Which inpatients had oxygen saturation below 92?": sorted(
            {patient[by_admission[r["admission_id"]]] for r in tables["vital_readings"]
             if r["oxygen_saturation"] < LOW_OXYGEN}
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--today", type=date.fromisoformat, default=date.today(), help="YYYY-MM-DD")
    today = parser.parse_args().today
    tables = build(today)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        with (OUT / f"{name}.csv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    lines = [f"# Expected answers for data generated on {today.isoformat()}", ""]
    for question, rows in answers(tables, today).items():
        lines += [f"## {question}", *[f"- {row}" for row in rows], ""]
    (OUT / "answers.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"{len(tables)} tables and answers.md written to {OUT}")


if __name__ == "__main__":
    main()

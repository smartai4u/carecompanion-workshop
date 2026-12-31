"""Generate all synthetic workshop data. Everything here is fictional.

Run: python scripts/generate_data.py
"""

from __future__ import annotations

import json
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

DATA = Path(__file__).resolve().parents[1] / "data"
HOSPITAL = "Contoso Community Hospital"
MAIN_PHONE = "(425) 555-0100"

DEPARTMENTS = ["Cardiology", "Primary Care", "Orthopedics", "Laboratory", "Radiology"]

DOCTORS = [
    {"doctor_id": "D01", "name": "Dr. Priya Raman", "department": "Cardiology"},
    {"doctor_id": "D02", "name": "Dr. Daniel Okafor", "department": "Primary Care"},
    {"doctor_id": "D03", "name": "Dr. Mei Tanaka", "department": "Orthopedics"},
    {"doctor_id": "D04", "name": "Lab Services Team", "department": "Laboratory"},
    {"doctor_id": "D05", "name": "Dr. Lucas Moreau", "department": "Radiology"},
]

PATIENTS = [
    ("P1001", "Maria Rivera", "1961-03-14", "555-0141"),
    ("P1002", "James Whitfield", "1975-11-02", "555-0142"),
    ("P1003", "Aisha Bello", "1990-07-21", "555-0143"),
    ("P1004", "Chen Wei", "1948-01-30", "555-0144"),
    ("P1005", "Sofia Lindqvist", "2001-09-09", "555-0145"),
    ("P1006", "Arjun Mehta", "1983-05-17", "555-0146"),
    ("P1007", "Grace Kim", "1968-12-05", "555-0147"),
    ("P1008", "Omar Haddad", "1955-08-26", "555-0148"),
]

# days_from_today keeps appointments in the future no matter when the workshop runs.
APPOINTMENTS = [
    ("A5001", "P1001", "D01", 12, "09:30", "Follow-up after hospital stay"),
    ("A5002", "P1002", "D02", 3, "14:00", "Annual physical"),
    ("A5003", "P1003", "D03", 9, "11:15", "Knee pain review"),
    ("A5004", "P1004", "D05", 5, "08:45", "Chest X-ray"),
    ("A5005", "P1006", "D04", 2, "07:30", "Fasting blood work"),
    ("A5006", "P1008", "D01", 20, "10:00", "Blood pressure review"),
]

POLICIES = {
    "visiting-hours.md": f"""# Visiting Hours Policy

## General wards
Visitors are welcome every day from 10:00 to 20:00. No more than two visitors per patient at a time.

## Intensive Care Unit (ICU)
ICU visiting is from 11:00 to 13:00 and from 17:00 to 19:00. One visitor at a time, immediate family only. Visitors must be 16 or older.

## Maternity
A nominated birth partner may stay at any time. Other visitors: 14:00 to 19:00.

## Health and safety
Do not visit if you have a fever, cough, vomiting or diarrhoea. Clean your hands on entry and exit.

Questions: call {MAIN_PHONE}.
""",
    "billing-and-insurance.md": f"""# Billing and Insurance Policy

## Statements
Statements are sent within 30 days of a visit or discharge. Payment is due 30 days after the statement date.

## Payment plans
Interest-free payment plans of 3 to 12 months are available for balances over USD 200.

## Financial assistance
Patients may apply for financial assistance within 180 days of the first statement. Applications are reviewed within 15 business days.

## Insurance
Bring your insurance card to every visit. Pre-authorisation is required for MRI, CT and planned surgery.

## Disputes
Raise a billing question by calling the Billing Office at (425) 555-0120, Monday to Friday, 08:00 to 17:00.
""",
    "discharge-process.md": f"""# Discharge Process

## When discharge happens
Planned discharges take place before 11:00. The care team confirms the date at least one day ahead.

## What you receive
- A discharge summary with diagnosis and treatment
- A medication list
- Follow-up appointment details
- Warning signs that need urgent care

## Transport
Arrange a ride home in advance. Patients who had sedation or general anaesthetic must not drive for 24 hours.

## Follow-up
Unless your discharge summary says otherwise, book your follow-up within 14 days. Call {MAIN_PHONE}.
""",
    "appointments-policy.md": f"""# Appointments Policy

## Booking
Appointments can be booked by phone on {MAIN_PHONE}, Monday to Friday, 08:00 to 18:00, or at the front desk.

## Cancellation
Please cancel or reschedule at least 24 hours ahead. After three missed appointments in 12 months, a new booking needs a call with the department.

## Arrival
Arrive 15 minutes early with photo identification, your insurance card and a list of medicines.

## Laboratory
Fasting tests require no food or drink other than water for 8 hours beforehand. Laboratory hours are 07:00 to 16:00, Monday to Saturday.
""",
    "patient-rights-and-privacy.md": """# Patient Rights and Privacy

## Your rights
You have the right to respectful care, a clear explanation of your treatment, an interpreter at no cost, and to refuse treatment.

## Privacy
Staff share health information only with people involved in your care or people you have named.

## Records
Request a copy of your medical record from the Records Office at (425) 555-0130. Requests are completed within 30 days.

## Complaints
Contact Patient Experience at (425) 555-0140. You will receive an acknowledgement within 3 business days.
""",
}

DISCHARGE_NOTES = {
    "discharge_maria_rivera": {
        "patient": "Maria Rivera",
        "dob": "1961-03-14",
        "mrn": "P1001",
        "length_of_stay": "4 days",
        "physician": "Dr. Priya Raman",
        "diagnosis": "Atrial fibrillation with rapid ventricular response, now rate controlled.",
        "course": "Admitted with palpitations and shortness of breath. Heart rate controlled with "
        "medication. Echocardiogram showed preserved ejection fraction.",
        "medications": [
            ("Metoprolol succinate", "50 mg", "Once daily in the morning"),
            ("Apixaban", "5 mg", "Twice daily"),
            ("Atorvastatin", "20 mg", "Once daily at bedtime"),
        ],
        "follow_up": [
            "Cardiology clinic review within 3 weeks. Keep an appointment already booked in that period.",
            "Blood test (kidney function and blood count) before the cardiology visit.",
        ],
        "warnings": [
            "Chest pain or pressure",
            "Fainting or severe dizziness",
            "Black stools or unusual bleeding",
            "Sudden weakness on one side or difficulty speaking",
        ],
        "instructions": "Light walking is encouraged. Limit caffeine and avoid alcohol until the follow-up.",
    },
    "discharge_chen_wei": {
        "patient": "Chen Wei",
        "dob": "1948-01-30",
        "mrn": "P1004",
        "length_of_stay": "4 days",
        "physician": "Dr. Daniel Okafor",
        "diagnosis": "Community-acquired pneumonia, right lower lobe.",
        "course": "Treated with intravenous antibiotics, switched to oral on day three. Oxygen "
        "saturation normal on room air at discharge.",
        "medications": [
            ("Amoxicillin-clavulanate", "875/125 mg", "Twice daily for 5 more days"),
            ("Acetaminophen", "500 mg", "Every 6 hours if needed, maximum 3 g a day"),
        ],
        "follow_up": [
            "Primary Care visit within 7 days.",
            "Repeat chest X-ray in 6 weeks.",
        ],
        "warnings": [
            "Difficulty breathing",
            "Fever above 38.5 C",
            "Coughing up blood",
            "New confusion",
        ],
        "instructions": "Rest, drink fluids and finish the full antibiotic course.",
    },
}

EVAL_QUESTIONS = [
    ("What are the ICU visiting hours?", "11:00 to 13:00 and 17:00 to 19:00, one immediate family member at a time, age 16 or older."),
    ("Can children visit someone in the ICU?", "Visitors to the ICU must be 16 or older."),
    ("How long do I have to apply for financial assistance?", "Within 180 days of the first statement."),
    ("Which scans need pre-authorisation?", "MRI and CT, as well as planned surgery."),
    ("How far ahead should I cancel an appointment?", "At least 24 hours ahead."),
    ("Do I need to fast before a blood test?", "Fasting tests require water only for 8 hours beforehand."),
    ("Can I drive home after sedation?", "No. You must not drive for 24 hours."),
    ("How do I get a copy of my medical record?", "Request it from the Records Office at (425) 555-0130; it takes up to 30 days."),
]


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8", newline="\n")


def write_pdf(path: Path, note: dict) -> None:
    styles = getSampleStyleSheet()
    h1, h2, body = styles["Title"], styles["Heading2"], styles["BodyText"]
    grid = TableStyle([("GRID", (0, 0), (-1, -1), 0.5, "grey"), ("VALIGN", (0, 0), (-1, -1), "TOP")])

    def table(rows: list[list[str]], widths: list[int]) -> Table:
        cells = [[Paragraph(cell, body) for cell in row] for row in rows]
        return Table(cells, colWidths=widths, style=grid)

    story = [
        Paragraph(f"{HOSPITAL} - Discharge Summary", h1),
        Paragraph("SYNTHETIC DOCUMENT FOR TRAINING. NOT A REAL PATIENT.", body),
        Spacer(1, 12),
        table(
            [
                ["Patient", note["patient"]],
                ["Date of birth", note["dob"]],
                ["Patient ID", note["mrn"]],
                ["Length of stay", note["length_of_stay"]],
                ["Attending physician", note["physician"]],
            ],
            [150, 300],
        ),
        Paragraph("Diagnosis", h2),
        Paragraph(note["diagnosis"], body),
        Paragraph("Hospital course", h2),
        Paragraph(note["course"], body),
        Paragraph("Medications at discharge", h2),
        table([["Medication", "Dose", "How to take"], *map(list, note["medications"])], [170, 90, 190]),
        Paragraph("Follow-up plan", h2),
        *[Paragraph(f"- {item}", body) for item in note["follow_up"]],
        Paragraph("Warning signs: seek urgent care", h2),
        *[Paragraph(f"- {item}", body) for item in note["warnings"]],
        Paragraph("Instructions", h2),
        Paragraph(note["instructions"], body),
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    SimpleDocTemplate(str(path), pagesize=A4, invariant=1).build(story)


def main() -> None:
    write_json(DATA / "doctors.json", DOCTORS)
    write_json(
        DATA / "patients.json",
        [dict(zip(("patient_id", "name", "date_of_birth", "phone"), p)) for p in PATIENTS],
    )
    keys = ("appointment_id", "patient_id", "doctor_id", "days_from_today", "time", "reason")
    write_json(DATA / "appointments.json", [dict(zip(keys, a)) for a in APPOINTMENTS])
    (DATA / "policies").mkdir(parents=True, exist_ok=True)
    for name, text in POLICIES.items():
        (DATA / "policies" / name).write_text(text, encoding="utf-8", newline="\n")
    for name, note in DISCHARGE_NOTES.items():
        write_pdf(DATA / "discharge_notes" / f"{name}.pdf", note)
    path = DATA / "eval" / "questions.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "".join(json.dumps({"query": q, "ground_truth": a}) + "\n" for q, a in EVAL_QUESTIONS),
        encoding="utf-8",
        newline="\n",
    )
    print(f"Synthetic data written to {DATA}")


if __name__ == "__main__":
    main()

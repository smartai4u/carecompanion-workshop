# Lab 6: Understand discharge notes

**Time:** 25 minutes

## Objective
Turn a discharge note PDF into Markdown, then into validated JSON.

## Concepts
- **Azure Content Understanding:** analyzes documents. The `prebuilt-layout` analyzer keeps headings and tables, and needs no extra model deployment.
- **Structured output:** the model must return data matching a schema (`DischargeSummary` in [documents.py](../../src/carecompanion/documents.py)).

## Steps
1. Open [discharge_maria_rivera.pdf](../../data/discharge_notes/discharge_maria_rivera.pdf). It is synthetic.
2. Run:
   ```powershell
   python labs/lab06_documents.py
   ```
3. Compare `output/discharge_maria_rivera.md` and `.json` with the PDF, field by field.

## Expected output
JSON with the patient name, ID `P1001`, three medicines with dose and schedule, two follow-up items and four warning signs.

## Checkpoint
Every value in the JSON appears in the PDF. Structured output guarantees the **shape**, not the truth, so clinical content always needs human review.

## Try it
Point the script at `discharge_chen_wei.pdf`, or add an `activity_instructions` field to the schema.

## Troubleshooting
- `403`: your user needs **Cognitive Services User** on the Foundry resource.
- Region or analyzer errors: check [Content Understanding region support](https://learn.microsoft.com/azure/ai-services/content-understanding/language-region-support).

Next: [Lab 7](07-multi-agent.md)

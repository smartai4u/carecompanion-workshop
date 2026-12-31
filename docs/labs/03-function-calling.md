# Lab 3: Function calling over hospital data

**Time:** 30 minutes

## Objective
Let the agent look up patients and book appointments through your own Python functions.

## Concepts
- **Function calling:** the model asks for a tool with JSON arguments. **Your code** runs it and returns the result. The model never touches the data directly.
- **Tool chaining:** one request can need several calls (find patient, list appointments, book).
- **Validate in code:** [store.py](../../src/carecompanion/store.py) rejects unknown patients, past dates, Sundays and duplicates, whatever the model asks for.

## Steps
1. Read [tools.py](../../src/carecompanion/tools.py) and `Chat.send` in [foundry.py](../../src/carecompanion/foundry.py), which runs the tool loop.
2. Run:
   ```powershell
   python labs/lab03_tools.py
   ```
3. Ask:
   - `Does Maria Rivera have any appointments coming up?`
   - `She also needs a lab draw before that visit. Please book one.` Answer any question it asks, for example the date.
   - `Book Cardiology for Maria Rivera last Monday.`

## Expected behaviour
- Lines starting with `[tool]` show each call and its arguments.
- Appointment dates are relative to today, so your dates differ from a friend's.
- The booking is confirmed with an appointment ID and saved to `output/appointments.json`.
- The past date is refused.

## Checkpoint
`output/appointments.json` contains your new booking. To start over, delete that file.

## Try it
Add a `cancel_appointment` function: put the rule in `store.py`, the tool in `tools.py`, add it to `SCHEDULING_TOOLS` and write a test.

Next: [Lab 4](04-rag-file-search.md)

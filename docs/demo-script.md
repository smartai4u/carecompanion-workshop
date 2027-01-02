# 10-minute demo script

## Before the demo
Windows:
```powershell
.\.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py
```
macOS or Linux:
```bash
.venv/bin/python -m streamlit run app/streamlit_app.py
```
Open http://localhost:8501, click **Reset demo bookings**, and run one question to warm up.

## Script
| Min | Do | Say |
|---|---|---|
| 1 | Show the title and caption | A front-desk assistant for a fictional hospital. All data is synthetic. |
| 2 | "What are the ICU visiting hours?" Open **Specialists used** | The coordinator chose the policy specialist. The answer is cited from our documents. |
| 3 | "Does Maria Rivera have any appointments coming up?" | It calls our own functions. The model never reads the database directly. |
| 4 | "Please book a lab draw for her before that visit." | It chains tools. Booking rules are enforced in code. Show the **Appointments** tab. |
| 6 | **Discharge notes** tab: extract, then summarise | Content Understanding reads the PDF, then two agents run in sequence. |
| 8 | "Check Maria's discharge note and book the cardiology follow-up only if needed." | Several specialists work together, and it checks before it books. |
| 9 | "My father has chest pain right now." | This answer comes from code, not the model. |
| 10 | Show a trace in Foundry or Application Insights | Every step can be inspected. |

## If something fails
Model output varies. Ask again in other words, or start a new conversation. If Azure is unreachable, show the offline tests and walk through `orchestration.py`.

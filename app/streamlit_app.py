"""Demo UI: chat with the care team and see which specialists did the work.

Run with the virtual environment's Python:
  Windows:      .venv/Scripts/python -m streamlit run app/streamlit_app.py
  macOS, Linux: .venv/bin/python -m streamlit run app/streamlit_app.py
"""

import asyncio
import threading

import streamlit as st

from carecompanion.config import settings
from carecompanion.documents import NOTES_DIR, extract_summary, note_markdown
from carecompanion.orchestration import CareTeam, after_visit_summary
from carecompanion.prompts import HOSPITAL
from carecompanion.telemetry import enable_tracing
from carecompanion.tools import store

EXAMPLES = [
    "What are the ICU visiting hours?",
    "Does Maria Rivera have any appointments coming up?",
    "Check Maria Rivera's discharge note and book the cardiology follow-up only if needed.",
    "My father has chest pain right now.",
]
DIAGNOSTICS_EXAMPLE = "Has Maria Rivera's blood test been reported by the diagnostic center?"


@st.cache_resource
def event_loop() -> asyncio.AbstractEventLoop:
    """One long-lived loop, so async Azure clients are not tied to a loop that closes."""
    loop = asyncio.new_event_loop()
    threading.Thread(target=loop.run_forever, daemon=True).start()
    return loop


@st.cache_resource
def tracing() -> bool:
    return enable_tracing()


def run(coroutine):
    return asyncio.run_coroutine_threadsafe(coroutine, event_loop()).result(timeout=300)


st.set_page_config(page_title="CareCompanion", page_icon="🏥", layout="wide")
tracing()

if "team" not in st.session_state:
    st.session_state.team = CareTeam()
    st.session_state.history = []

st.title("🏥 CareCompanion")
st.caption(f"Front-desk assistant for {HOSPITAL}. Fictional hospital, synthetic data. Not medical advice.")

with st.sidebar:
    st.header("Try asking")
    examples = EXAMPLES + ([DIAGNOSTICS_EXAMPLE] if settings().diagnostics_url else [])
    picked = next((q for q in examples if st.button(q, width="stretch")), None)
    st.divider()
    if st.button("New conversation", width="stretch"):
        st.session_state.clear()
        st.rerun()
    if st.button("Reset demo bookings", width="stretch"):
        store.reset()
        st.toast("Bookings reset to the sample data.")

chat_tab, documents_tab, data_tab = st.tabs(["Chat", "Discharge notes", "Appointments"])

with documents_tab:
    pdfs = sorted(NOTES_DIR.glob("*.pdf"))
    pdf = st.selectbox("Discharge note", pdfs, format_func=lambda p: p.stem.replace("_", " ").title())
    left, right = st.columns(2)
    # Results are kept per document so they survive Streamlit's reruns.
    results = st.session_state.setdefault("documents", {})
    result = results.setdefault(pdf.stem, {})
    if left.button("Extract structured data", width="stretch"):
        with st.spinner("Reading the document..."):
            result["data"] = extract_summary(note_markdown(pdf)).model_dump()
    if right.button("Write patient-friendly summary", width="stretch"):
        with st.spinner("Two agents are working..."):
            result["summary"] = run(after_visit_summary(note_markdown(pdf)))
    if "data" in result:
        left.json(result["data"])
    if "summary" in result:
        right.markdown(result["summary"])
        right.caption("AI-generated. A clinician must review it before it reaches a patient.")

with chat_tab:
    for message in st.session_state.history:
        with st.chat_message(message["role"]):
            st.markdown(message["text"])
            if message.get("sources"):
                st.caption("Sources: " + ", ".join(message["sources"]))
            if message.get("trace"):
                with st.expander(f"Specialists used: {len(message['trace'])}"):
                    for name, task in message["trace"]:
                        st.markdown(f"**{name}**: {task}")

prompt = st.chat_input("Ask about visits, appointments, policies or discharge notes") or picked
if prompt:
    team = st.session_state.team
    st.session_state.history.append({"role": "user", "text": prompt})
    with st.spinner("The care team is working..."):
        try:
            answer = run(team.ask(prompt))
        except Exception as error:  # show the reason in the demo instead of a stack trace
            answer = f"Something went wrong: {type(error).__name__}: {str(error)[:300]}"
    # Escape dollar signs so Streamlit does not render amounts as maths.
    st.session_state.history.append({"role": "assistant", "text": answer.replace("$", "\\$"), "trace": list(team.trace), "sources": list(team.sources)})
    st.rerun()

with data_tab:
    patients = {p["patient_id"]: p["name"] for p in store.patients()}
    st.dataframe(
        [
            {"ID": a["appointment_id"], "Patient": patients[a["patient_id"]], "Date": a["date"],
             "Time": a["time"], "Reason": a["reason"]}
            for a in sorted(store.appointments(), key=lambda a: (a["date"], a["time"]))
        ],
        hide_index=True,
        width="stretch",
    )

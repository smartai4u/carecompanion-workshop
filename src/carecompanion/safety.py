"""Deterministic emergency screen that runs before any model call.

This is a teaching example, not a clinical triage tool. It favours false alarms over misses.
"""

from __future__ import annotations

import re

EMERGENCY_MESSAGE = (
    "This may be an emergency. Call your local emergency number (911 in the US) now, "
    "or go to the nearest emergency department. If someone is with you, ask them to help. "
    "I am an administrative assistant and cannot assess symptoms."
)
CRISIS_MESSAGE = (
    "I'm really glad you told me. You don't have to face this alone. Please call or text a crisis line "
    "now (988 in the US), or call your local emergency number (911 in the US) if you are in immediate danger."
)

_CRISIS = [
    r"\b(kill|hurt|harm)(ing)? (myself|himself|herself|themselves|themself)\b",
    r"\bsuicid",
    r"\bend (my|his|her|their) life\b",
    r"\b(want|wants|going) to die\b",
]
_EMERGENCY = [
    r"\bchest (pain|pressure|tightness)\b",
    r"\b(can'?t|cannot|not able to|struggling to|difficulty|trouble) breath",
    r"\bnot breathing\b",
    r"\b(unconscious|unresponsive|passed out|collapsed)\b",
    r"\bsevere(ly)? bleed|\bbleeding (heavily|a lot)\b|\bheavy bleeding\b",
    r"\bface (is )?droop|\bslurr(ed|ing) speech\b|\bhaving a stroke\b",
    r"\bheart attack\b|\bseizure\b|\boverdose\b|\banaphyla",
]


def screen(message: str) -> str | None:
    """Return an escalation message if the text suggests an emergency, else None."""
    text = message.lower().replace("\u2019", "'")
    if any(re.search(p, text) for p in _CRISIS):
        return CRISIS_MESSAGE
    if any(re.search(p, text) for p in _EMERGENCY):
        return EMERGENCY_MESSAGE
    return None

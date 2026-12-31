"""Lab 3: function calling over synthetic patient and appointment data."""

from carecompanion.foundry import Chat, console_chat, create_agent, to_function_tool
from carecompanion.prompts import SCHEDULING
from carecompanion.tools import SCHEDULING_TOOLS

agent = create_agent("carecompanion-scheduler", SCHEDULING, [to_function_tool(f) for f in SCHEDULING_TOOLS])
console_chat(
    Chat(agent.name, SCHEDULING_TOOLS),
    "Try: 'Does Maria Rivera have any appointments coming up?' then\n"
    "     'She also needs a lab draw before that visit. Please book one.'",
)

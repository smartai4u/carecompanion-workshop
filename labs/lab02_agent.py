"""Lab 2: a versioned, safety-guided agent with conversation memory."""

from carecompanion.foundry import Chat, console_chat, create_agent
from carecompanion.prompts import ASSISTANT

agent = create_agent("carecompanion-agent", ASSISTANT)
print(f"Created {agent.name} version {agent.version}")
console_chat(Chat(agent.name), "Try: 'My mother is a patient and I want to see her tomorrow.'")

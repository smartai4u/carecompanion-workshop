"""Lab 4: retrieval-augmented generation with Foundry File Search."""

from azure.ai.projects.models import FileSearchTool

from carecompanion.foundry import Chat, console_chat, create_agent
from carecompanion.knowledge import ensure_vector_store
from carecompanion.prompts import POLICY

store_id = ensure_vector_store()
print(f"Vector store ready: {store_id}")
agent = create_agent("carecompanion-policy", POLICY, [FileSearchTool(vector_store_ids=[store_id])])
console_chat(Chat(agent.name), "Try: 'What are the ICU visiting hours?'")

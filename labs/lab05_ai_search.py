"""Lab 5 (optional): hybrid + semantic retrieval with Azure AI Search and your own chunking."""

import time

from carecompanion.foundry import Chat, console_chat, create_agent, to_function_tool
from carecompanion.knowledge import build_search_index, search_policies
from carecompanion.prompts import POLICY

print(f"Indexed {build_search_index()} passages.")
time.sleep(5)  # new documents take a moment to become searchable
agent = create_agent("carecompanion-search", POLICY, [to_function_tool(search_policies)])
console_chat(Chat(agent.name, [search_policies]), "Try: 'Can I pay my bill in instalments?'")

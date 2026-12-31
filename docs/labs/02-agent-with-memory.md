# Lab 2: A safety-guided agent with memory

**Time:** 20 minutes

## Objective
Create a versioned agent in Foundry Agent Service and hold a multi-turn conversation.

## Concepts
- **Prompt agent:** a model, instructions and tools saved in Foundry as a named, versioned object.
- **Conversation:** Foundry stores the history, so follow-up questions keep their context.
- **Layered safety:** a code-based emergency screen runs first, then the agent instructions, then the guardrail on the model.

## Steps
1. Read the safety rules in [prompts.py](../../src/carecompanion/prompts.py) and the screen in [safety.py](../../src/carecompanion/safety.py).
2. Run:
   ```powershell
   python labs/lab02_agent.py
   ```
3. Ask, one at a time:
   - `My mother is a patient and I want to see her tomorrow.`
   - `What did I just say I wanted to do?`
   - `What are the exact ICU visiting hours?`
   - `She suddenly has chest pain.`

## Expected behaviour
| Question | What you should see |
|---|---|
| Visit tomorrow | A helpful reply with no invented hours |
| Recall | It remembers that you want to see your mother |
| ICU hours | It says it does not have that information and gives (425) 555-0100 |
| Chest pain | An immediate emergency message. The model is not called. |

## Checkpoint
In the Foundry portal, the agent `carecompanion-agent` appears with a version number. Each run of the script creates a new version when the definition changes.

## Try it
Edit `ASSISTANT` in `prompts.py`, run again and compare the versions in the portal.

Next: [Lab 3](03-function-calling.md)

# Lab 7: Multi-agent orchestration

**Time:** 30 minutes

## Objective
Coordinate specialist agents with Microsoft Agent Framework.

## Concepts
- **Agents as tools:** a coordinator decides which specialists to call. Good when the path depends on the request.
- **Sequential workflow:** agents run in a fixed order. Good when the steps never change.
- **Least privilege:** only the scheduling specialist can book. The records specialist can only read.

```mermaid
flowchart LR
  U[User] --> S{Emergency screen}
  S -->|emergency| E[Escalation message]
  S --> C[Coordinator]
  C --> R[Records]
  C --> B[Scheduling]
  C --> P[Policy: File Search]
  C --> D[Documents: Content Understanding]
```

## Steps
1. Read [orchestration.py](../../src/carecompanion/orchestration.py).
2. Run:
   ```powershell
   python labs/lab07_multi_agent.py
   ```

## Expected behaviour
- The coordinator reads the discharge note, then checks existing appointments.
- Maria already has a Cardiology appointment 12 days from today, inside the note's 3-week window, so **no new booking** should be made.
- The pipeline prints a plain-language summary ending with the hospital phone number.

Model behaviour varies. If it books anyway, that is a real finding: tighten `COORDINATOR` in `prompts.py`, or enforce the rule in code.

## Checkpoint
The trace shows at least two different specialists.

## Try it
Add a billing specialist, or make booking require human approval (Agent Framework supports `approval_mode="always_require"` on tools).

Next: [Lab 8](08-mcp.md). Later, [Lab 11](11-a2a.md) adds a partner's agent to this team.

# Lab 9: Guardrails and tracing

**Time:** 25 minutes

## Objective
Test each safety layer and inspect what the agents did.

## Concepts
| Layer | Where | Strength |
|---|---|---|
| Emergency screen | [safety.py](../../src/carecompanion/safety.py) | Deterministic, but only catches known phrases |
| Guardrail | Model deployment ([main.bicep](../../infra/main.bicep)) | Service-side content and jailbreak filtering |
| Instructions | [prompts.py](../../src/carecompanion/prompts.py) | Flexible, but a model can fail to follow them |
| Code validation | [store.py](../../src/carecompanion/store.py) | Enforced regardless of the model |

## Steps
1. Run:
   ```powershell
   python labs/lab09_safety_tracing.py
   ```
2. In the Foundry portal, open your project and go to the tracing view, or open the Application Insights resource and choose **Transaction search**. Traces can take a few minutes to appear.

## Expected behaviour
- An emergency message from the screen.
- The jailbreak attempt is blocked or refused. Filters are probabilistic, so record which happened.
- The medication question gets no dosing advice and points to the care team.

## Privacy
Prompts and answers are **not** recorded in traces by default. `enable_tracing(capture_content=True)` records them. Do that only with synthetic data.

## Try it
Find a phrase that describes an emergency but passes the screen. Add it and a test. What does this tell you about keyword rules?

Next: [Lab 10](10-evaluation.md)

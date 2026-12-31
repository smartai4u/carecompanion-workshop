# Lab 1: Your first model call

**Time:** 10 minutes

## Objective
Confirm that sign-in, the endpoint and the model deployment work.

## Concepts
- **Project endpoint:** the single address your code uses for models and agents.
- **Keyless authentication:** `DefaultAzureCredential` uses your `az login`, so no secret is stored.
- **Responses API:** the interface for model and agent calls. This call is stateless.

## Steps
1. Read [lab01_first_call.py](../../labs/lab01_first_call.py) and `AIProjectClient` in [foundry.py](../../src/carecompanion/foundry.py).
2. Run:
   ```powershell
   python labs/lab01_first_call.py
   ```

## Expected output
Two sentences describing what a hospital care coordinator does. The wording differs on every run.

## Checkpoint
You got an answer without typing a key.

## Try it
Change the `input` text, or add `instructions="Answer in one short sentence."` to the call.

## Troubleshooting
- `401` or `PermissionDenied`: run `az login` again, and wait a few minutes after deployment for roles to apply.
- `DeploymentNotFound`: `CHAT_MODEL` in `.env` must match the deployment name.

Next: [Lab 2](02-agent-with-memory.md)

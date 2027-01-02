# Troubleshooting

## Deployment
| Symptom | Fix |
|---|---|
| Deployment runs for 20 minutes or more | This happens. Creating the Foundry resource or Search service can be slow in a busy region. Let it finish, or delete and try another region. |
| `RequestConflict: Another operation is in progress` | Wait until the resource shows `Succeeded` in the portal, then run the setup script again. It is safe to repeat. |
| `InsufficientQuota` | Lower `chatCapacity` or `embeddingCapacity` in `infra/main.bicep`, choose another region, or request quota. |
| Model or SKU not available | Check the region with `az cognitiveservices model list -l <region>`. |
| `AuthorizationFailed` on role assignments | You need Owner, or Contributor plus User Access Administrator. |
| `FlagMustBeSetForRestore` | A deleted resource with the same name is still soft-deleted. Purge it: `az cognitiveservices account purge -n <name> -g <group> -l <region>`. |
| Cannot create a free Search service | A subscription allows one. Delete the unused one, or use the default `basic` SKU. |

## Running the labs
| Symptom | Fix |
|---|---|
| `FOUNDRY_PROJECT_ENDPOINT is not set` | Run the setup script, or copy `.env.example` to `.env`. |
| `401` / `403` / `PermissionDenied` | Run `az login`; check `az account show`; wait 5-10 minutes after deployment for roles. |
| `DefaultAzureCredential failed` | Sign in with `az login --use-device-code`, and `--tenant <id>` if you have several tenants. |
| `429` rate limit | Wait a minute, or raise the deployment capacity. |
| `content_filter` error | The guardrail blocked the request. Expected in Lab 9. |
| `ModuleNotFoundError: carecompanion` | Activate the virtual environment and run `pip install -r requirements.txt` from the repository root. |
| `No module named 'mcp.server.fastmcp'` | You are reading an older MCP sample. This repository uses `mcp` 2.x (`MCPServer`). |
| `UnicodeEncodeError` when redirecting output on Windows | Set `$env:PYTHONIOENCODING = 'utf-8'`. |
| `Could not set secure permissions on storage folder` | A harmless warning from the Azure Monitor exporter on some machines. Traces are still sent. |
| Traces do not appear | Wait a few minutes. Check `APPLICATIONINSIGHTS_CONNECTION_STRING` in `.env`. |
| Policy changes are ignored | Recreate the vector store: `ensure_vector_store(recreate=True)`. |
| An answer differs from the lab's "expected behaviour" | Model output varies. Ask again. If it keeps failing, tighten the instructions in `prompts.py` or enforce the rule in code. |

## Lab 11 (A2A)
| Symptom | Fix |
|---|---|
| `Cannot reach the partner` | Start `python partner/diagnostics_center/server.py` in a second terminal. |
| Port 9000 in use | Set `DIAGNOSTICS_PORT` for the partner, and `DIAGNOSTICS_A2A_URL` to match for the hospital. |
| `HTTP 401` from your own calls | Both terminals need the same `DIAGNOSTICS_A2A_TOKEN`, or neither should set it. |
| `No module named 'a2a'` or `'langgraph'` | `pip install -r requirements-a2a.txt` |

## Demo UI
| Symptom | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'carecompanion'` in the browser | `streamlit run` picked up a Streamlit outside the virtual environment. Stop it with Ctrl+C and run `.\.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py` (macOS or Linux: `.venv/bin/python -m streamlit run app/streamlit_app.py`). |
| Blank page for a while on first load | The app is signing in and finding the vector store. Wait up to 30 seconds. |
| Port 8501 in use | `.\.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py --server.port 8502` |

# CareCompanion: build a healthcare AI assistant with Microsoft Foundry

A hands-on workshop and demo. You build a front-desk assistant for **Happiest Hospital**, a fictional hospital, that answers policy questions with citations, manages appointments, reads discharge notes and coordinates several agents.

> **Training sample only.** All data is synthetic. It is not a medical device, gives no medical advice and is not ready for real patient data. See [SECURITY.md](SECURITY.md).

## What you will build
| Lab | Topic | Technology |
|---|---|---|
| [0](docs/labs/00-setup.md) | Setup | Bicep, Azure CLI |
| [1](docs/labs/01-first-call.md) | First model call | Microsoft Foundry, Responses API |
| [2](docs/labs/02-agent-with-memory.md) | Agent with memory and safety rules | Foundry Agent Service |
| [3](docs/labs/03-function-calling.md) | Patients and appointments | Function calling |
| [4](docs/labs/04-rag-file-search.md) | Grounded answers with citations | File Search |
| [5](docs/labs/05-ai-search.md) | Hybrid retrieval (optional) | Azure AI Search, `text-embedding-3-large` |
| [6](docs/labs/06-content-understanding.md) | Discharge notes to JSON | Azure Content Understanding |
| [7](docs/labs/07-multi-agent.md) | Coordinator and pipeline | Microsoft Agent Framework |
| [8](docs/labs/08-mcp.md) | Remote and local tool servers | Model Context Protocol |
| [9](docs/labs/09-safety-tracing.md) | Guardrails and tracing | Guardrails, Application Insights |
| [10](docs/labs/10-evaluation.md) | Quality evaluation | Azure AI Evaluation SDK |
| [11](docs/labs/11-a2a.md) | A partner's agent (optional) | Agent2Agent (A2A), Microsoft Agent Framework |
| [12](docs/labs/12-fabric-ontology.md) | Hospital ontology (optional, needs Fabric) | Microsoft Fabric ontology (preview), data agent, Power BI |

## Quick start
You need Python 3.10+, Azure CLI, and a subscription where you can create resources and role assignments.

Create a virtual environment using **one** of these.

Option A, with `python`:
```powershell
python -m venv .venv
```
Option B, with the Windows `py` launcher and Python 3.13:
```powershell
py -3.13 -m venv .venv
```
Check that it works:
```powershell
.\.venv\Scripts\python.exe -m pip --version
```
```powershell
.venv\Scripts\Activate.ps1
```
```powershell
pip install -r requirements.txt
```
```powershell
az login
```
```powershell
./scripts/setup.ps1 -ResourceGroup rg-carecompanion -Location swedencentral
```
Start the demo app with the virtual environment's Python:
```powershell
.\.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py
```

macOS and Linux commands are in [Lab 0](docs/labs/00-setup.md). **When you finish, [delete your resources](docs/cost-and-cleanup.md).**

## Repository layout
```text
app/       Streamlit demo UI
data/      Synthetic patients, appointments, policies, discharge notes, evaluation set
fabric/    Ontology specification for Lab 12
docs/      Labs, architecture, facilitator guide, demo script
infra/     Bicep template
labs/      One short script per lab
partner/   Dummy third-party diagnostics agent for Lab 11
scripts/   Setup, teardown, data generator
src/       The carecompanion package shared by labs, demo and tests
tests/     Offline tests (no Azure needed)
```

## More
- [Architecture](docs/architecture.md)
- [Facilitator guide](docs/facilitator-guide.md)
- [Demo script](docs/demo-script.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Cost and cleanup](docs/cost-and-cleanup.md)

## Microsoft documentation
- [What is Microsoft Foundry?](https://learn.microsoft.com/azure/foundry/what-is-foundry)
- [Foundry SDK quickstart](https://learn.microsoft.com/azure/foundry/quickstarts/get-started-code)
- [File Search tool](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/file-search)
- [Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/)
- [Azure Content Understanding](https://learn.microsoft.com/azure/ai-services/content-understanding/)
- [RAG in Azure AI Search](https://learn.microsoft.com/azure/search/retrieval-augmented-generation-overview)
- [Model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## License
[MIT](LICENSE)

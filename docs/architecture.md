# Architecture

```mermaid
flowchart TB
  UI["Streamlit demo UI"] --> Screen["Emergency screen (plain code)"]
  Labs["Lab scripts"] --> Screen

  Screen --> Coord["Agent: coordinator"]

  Coord --> Records["Agent: records_specialist"]
  Coord --> Sched["Agent: scheduling_specialist"]
  Coord --> Policy["Agent: policy_specialist"]
  Coord --> Docs["Agent: documents_specialist"]

  Records --> Read(["Tools: get_today, lookup_patient, get_appointments"])
  Sched --> Read
  Sched --> Book(["Tool: book_appointment"])
  Policy --> FS(["Tool: File Search"])
  Docs --> Note(["Tool: read_discharge_note"])

  Read --> Data[("Synthetic patient and appointment data")]
  Book --> Data
  FS --> Vector[("Policy vector store")]
  Note --> CU["Azure Content Understanding"]
  CU --> PDF[("Discharge note PDFs")]

  classDef agent fill:#1f6feb,stroke:#0b3d91,color:#ffffff
  classDef tool fill:#ffd866,stroke:#8a6d00,color:#1b1b1b
  class Coord,Records,Sched,Policy,Docs agent
  class Read,Book,FS,Note tool
```

**Blue boxes are agents** (a model with instructions that decides what to do). **Yellow rounded boxes are tools** (what an agent calls to get data or act). Each specialist is also offered to the coordinator as a tool. Microsoft Foundry hosts the models and the guardrail, and Application Insights records traces.

### Other agents and tools
| Where | Agents | Tools |
|---|---|---|
| Patient summary (sequential workflow) | `fact_extractor`, then `plain_language_writer` | None |
| Labs 2-4 | `carecompanion-agent`, `carecompanion-scheduler`, `carecompanion-policy` | None, the function tools, File Search |
| Lab 5 | `carecompanion-search` | `search_policies` (Azure AI Search) |
| Lab 8 | `docs_agent`, `mcp_scheduler` | Microsoft Learn MCP server, the hospital MCP server |
| [Lab 11](labs/11-a2a.md) | `diagnostics_specialist`, and a partner's agent reached over A2A | `lookup_patient`, `get_diagnostic_reports` |

## A request, step by step
1. The emergency screen checks the message. An emergency is answered at once, without a model call.
2. The coordinator picks specialists and writes each a self-contained task.
3. Specialists call tools. Booking rules are enforced in code.
4. The coordinator combines the results.

## Technology choices
| Need | Microsoft technology |
|---|---|
| Models, agents, guardrails | Microsoft Foundry |
| Agent code and orchestration | Microsoft Agent Framework (open source, by Microsoft) |
| Retrieval | Foundry File Search, Azure AI Search |
| Documents | Azure Content Understanding |
| Identity | Microsoft Entra ID |
| Observability and evaluation | Application Insights, Azure AI Evaluation SDK |
| Infrastructure | Bicep |

### Non-Microsoft components, and why
| Component | Reason |
|---|---|
| Streamlit | Microsoft offers no Python library for a quick custom chat UI |
| Model Context Protocol SDK | MCP is an open standard with its own SDK |
| ReportLab | Creates the sample PDFs; only needed to regenerate data |
| python-dotenv, pytest | Loading settings and running tests |
| A2A SDK | An open protocol for agent-to-agent calls (Lab 11) |
| LangGraph, Starlette, Uvicorn | The dummy partner must not be built on a Microsoft platform (Lab 11) |

## From workshop to production
Add user sign-in and per-patient authorisation, a real scheduling system behind an API, private networking, audit logging, human approval for changes, continuous evaluation and a clinical safety review. Hosting options include [Foundry hosted agents](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent) and Azure Container Apps. Neither is included here.

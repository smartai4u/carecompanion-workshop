# Architecture

```mermaid
flowchart TB
  subgraph Client
    UI[Streamlit demo UI]
    Labs[Lab scripts]
  end
  subgraph Package[carecompanion package]
    Screen[Emergency screen]
    Coord[Coordinator agent]
    Spec[Specialist agents]
    Tools[Function tools]
    MCP[MCP server]
  end
  subgraph Azure
    Foundry[Microsoft Foundry: models, agents, guardrail]
    Files[File Search vector store]
    Search[Azure AI Search, optional]
    CU[Content Understanding]
    AI[Application Insights]
  end
  Data[(Synthetic JSON, policies, PDFs)]
  Learn[Microsoft Learn MCP server]
  UI --> Screen
  Labs --> Screen
  Screen --> Coord --> Spec --> Tools --> Data
  Coord --> Foundry
  Spec --> Foundry
  Spec --> Files
  Spec --> CU
  Labs --> Search
  Labs --> Learn
  MCP --> Tools
  Package --> AI
```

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

## From workshop to production
Add user sign-in and per-patient authorisation, a real scheduling system behind an API, private networking, audit logging, human approval for changes, continuous evaluation and a clinical safety review. Hosting options include [Foundry hosted agents](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent) and Azure Container Apps. Neither is included here.

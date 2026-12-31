# Design: CareCompanion workshop

## Intent
An original, runnable Microsoft Foundry workshop and demo: an AI assistant for the front desk
of a fictional hospital (Contoso Community Hospital). Audience: AI engineers, data engineers
and cloud professionals. Success: a learner goes from an empty subscription to a working
multi-agent assistant by following Markdown labs, and a presenter can demo it from one UI.

## Goals
- Progressive labs: model call, agent with memory, function calling, RAG with citations,
  Azure AI Search, document extraction, multi-agent, MCP, safety, tracing and evaluation.
- One shared package (`src/carecompanion`) used by labs, tests and the demo UI.
- Multi-agent: a coordinator with agents as tools, plus a two-step sequential workflow.
- One-command provisioning and teardown. Keyless authentication.

## Non-goals
- A production clinical system, real patient data, user authentication, or EHR integration.
- Medical advice of any kind.

## Approaches considered
1. Standalone script per lab: easy to read, but duplicates code and drifts.
2. **Progressive labs on a shared package (chosen):** short lab scripts, one tested core.
3. Full production application: realistic, but too heavy to teach.

## Choices
| Area | Choice |
|---|---|
| Chat model | `gpt-5.4-mini` (configurable) |
| Embeddings | `text-embedding-3-large` |
| Single agent | Foundry Agent Service prompt agents (`azure-ai-projects` 2.x) |
| Multi-agent | Microsoft Agent Framework |
| Retrieval | Foundry File Search (core), Azure AI Search and Foundry IQ (optional) |
| Documents | Azure Content Understanding `prebuilt-layout`, then structured output |
| Infrastructure | Bicep, deployed with Azure CLI |
| Open source | Streamlit (demo UI), pytest (tests), ReportLab (sample PDFs) |

## Safety design
- A deterministic emergency screen runs before any model call, so escalation does not depend
  on the model.
- Agent instructions forbid diagnosis and treatment advice.
- A custom guardrail policy blocks harmful content, jailbreaks and indirect attacks.
- Write actions (booking) are validated in code, not trusted from the model.

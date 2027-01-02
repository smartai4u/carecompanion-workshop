# Lab 5 (optional): Azure AI Search and Foundry IQ

**Time:** 30 minutes. **Cost:** free on the Free tier. The default Basic tier is billed for every hour the service exists.

## Objective
Control chunking, embeddings and ranking yourself, the way most enterprise RAG systems do.

## Concepts
- **Hybrid search:** keyword and vector search combined.
- **Semantic ranker:** re-orders the top results by meaning.
- **Chunking:** each `##` section of a policy becomes one passage, with its title kept for context.
- **Foundry IQ:** the managed knowledge layer on Azure AI Search, where a knowledge base can plan queries over several sources.

## Steps
1. Deploy with search, if you have not already:
   ```powershell
   ./scripts/setup.ps1 -ResourceGroup rg-carecompanion -Location <your-region> -WithSearch -SearchSku free
   ```
   macOS or Linux:
   ```bash
   ./scripts/setup.sh rg-carecompanion <your-region> --free
   ```
   A subscription allows one Free service (50 MB, 3 indexes), which is enough for this lab. An inactive one might be deleted. For Basic, leave out `-SearchSku free`, or use `--with-search` instead of `--free`.
2. Read `split_sections`, `build_search_index` and `search_policies` in [knowledge.py](../../src/carecompanion/knowledge.py).
3. Run:
   ```powershell
   python labs/lab05_ai_search.py
   ```
4. Ask:
   - `Can I pay my bill in instalments?`
   - `I might not be able to make my visit, what should I do?`

## Expected behaviour
Answers cite the source file, although the wording of your question differs from the policy. The index `carecompanion-policies` appears in the search service.

## Compare
| | File Search (Lab 4) | Azure AI Search (Lab 5) |
|---|---|---|
| Setup | A few lines | Index schema and ingestion code |
| Chunking and ranking | Managed | Yours to tune |
| Filters and security trimming | Limited | Rich |
| Cost | Usage based | Service billed hourly |

## Go further with Foundry IQ
In the Foundry portal, create a knowledge base over the `carecompanion-policies` index and attach it to an agent. See [What is Foundry IQ?](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-foundry-iq). This step is an exercise: the repository has no script for it.

Next: [Lab 6](06-content-understanding.md)

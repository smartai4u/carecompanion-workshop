# Cost and cleanup

## What costs money
| Resource | Billing |
|---|---|
| `gpt-5.4-mini`, `text-embedding-3-large` | Per token. Multi-agent and evaluation labs use the most. |
| File Search | Vector storage and tool calls |
| Content Understanding | Per page analyzed |
| Application Insights / Log Analytics | Per GB ingested |
| Fabric capacity (Lab 12 only) | **Hourly while running.** Pause it when idle. |
| Azure AI Search (optional) | Free on the Free tier (one per subscription). On Basic, **hourly while the service exists**, even when idle |

Prices vary by region and change over time, so check the [Azure pricing calculator](https://azure.microsoft.com/pricing/calculator/). Without Azure AI Search, a single run of the labs uses little. Set a [budget alert](https://learn.microsoft.com/azure/cost-management-billing/costs/tutorial-acm-create-budgets).

## Delete everything
> The teardown script deletes **everything** in the resource group, including a Fabric capacity you put there. Keep the capacity in its own group, and pause or delete it separately.

Windows:
```powershell
./scripts/teardown.ps1 -ResourceGroup rg-carecompanion
```
macOS or Linux:
```bash
./scripts/teardown.sh rg-carecompanion
```
The script only deletes a resource group that the setup script tagged, asks you to type its name, and purges the soft-deleted Foundry resource so its quota is freed.

Check afterwards:
```powershell
az group exists -n rg-carecompanion
```
Expected: `false`.

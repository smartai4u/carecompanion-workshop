# Lab 0: Set up your environment and Azure resources

**Time:** 20-40 minutes (Azure deployment can take from 5 to over 20 of them)

## Objective
Install the tools, deploy the Azure resources and confirm that the offline tests pass.

## You need
- An Azure subscription where you can create resources **and assign roles** (Owner, or Contributor plus User Access Administrator).
- Quota for `gpt-5.4-mini` (Global Standard) and `text-embedding-3-large` in your region.
- [Python 3.10+](https://www.python.org/downloads/), [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli), [Git](https://git-scm.com/downloads) and [VS Code](https://code.visualstudio.com/).

No virtual machine is needed. You can also open the repository in GitHub Codespaces; the dev container installs everything.

## Steps

### 1. Get the code
```powershell
git clone https://github.com/smartai4u/carecompanion.git
```
```powershell
cd carecompanion
```

### 2. Create a virtual environment
Windows PowerShell:
```powershell
python -m venv .venv
```
```powershell
.venv\Scripts\Activate.ps1
```
If activation is blocked, run `Set-ExecutionPolicy -Scope Process RemoteSigned` and try again.

macOS or Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install the packages
```powershell
pip install -r requirements.txt pytest==9.2.0
```

### 4. Run the offline tests
```powershell
pytest -q
```
Expected: all tests pass. They need no Azure resources.

### 5. Sign in to Azure
```powershell
az login
```
If you have several subscriptions, pick one:
```powershell
az account set --subscription "<name or id>"
```

### 6. Deploy the resources
Windows:
```powershell
./scripts/setup.ps1 -ResourceGroup rg-carecompanion -Location eastus2
```
Add `-WithSearch` if you will do Lab 5. It creates a Basic Azure AI Search service, billed for every hour it exists. Add `-SearchSku free` as well to use the Free tier (one per subscription).

macOS or Linux:
```bash
./scripts/setup.sh rg-carecompanion eastus2 --free
```
Use `--with-search` instead of `--free` for the Basic tier.

This deploys [infra/main.bicep](../../infra/main.bicep):

| Resource | Purpose |
|---|---|
| Microsoft Foundry resource and project | Models, agents, vector stores, Content Understanding |
| `gpt-5.4-mini` and `text-embedding-3-large` deployments | Reasoning and embeddings |
| Guardrail `carecompanion-guardrail` | Content filters, jailbreak and indirect-attack blocking |
| Log Analytics and Application Insights | Tracing |
| Azure AI Search (optional) | Lab 5 |
| Role assignments | Keyless access for your user |

The script writes `.env` for you. There are no API keys.

## Checkpoint
`.env` exists and `FOUNDRY_PROJECT_ENDPOINT` ends in `/api/projects/carecompanion`.

## Prefer the portal?
You can create the same things by hand in the [Microsoft Foundry portal](https://ai.azure.com): create a project, deploy the two models from the model catalog, assign yourself **Foundry User** and **Cognitive Services User** on the Foundry resource, then copy `.env.example` to `.env` and fill in the endpoints. Portal labels change often.

## Troubleshooting
See [troubleshooting](../troubleshooting.md). New role assignments can take several minutes to work.

Next: [Lab 1](01-first-call.md)

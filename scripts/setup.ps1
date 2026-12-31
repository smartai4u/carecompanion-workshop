<#
.SYNOPSIS
  Provisions the workshop resources and writes .env.
.EXAMPLE
  ./scripts/setup.ps1 -ResourceGroup rg-carecompanion -Location eastus2 -WithSearch
#>
param(
    [string]$ResourceGroup = 'rg-carecompanion',
    [string]$Location = 'eastus2',
    [switch]$WithSearch,
    [ValidateSet('free', 'basic')][string]$SearchSku = 'basic'
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot

$principalId = az ad signed-in-user show --query id -o tsv
if ($LASTEXITCODE -ne 0 -or -not $principalId) { throw "Run 'az login' first." }

Write-Host "Creating resource group $ResourceGroup in $Location..."
az group create -n $ResourceGroup -l $Location --tags workload=carecompanion-workshop -o none
if ($LASTEXITCODE -ne 0) { throw 'Could not create the resource group.' }

Write-Host 'Deploying infrastructure (5 to 25 minutes)...'
$deploySearch = if ($WithSearch) { 'true' } else { 'false' }
$json = az deployment group create -g $ResourceGroup -n carecompanion `
    -f "$root/infra/main.bicep" `
    -p principalId=$principalId deploySearch=$deploySearch searchSku=$SearchSku `
    --query properties.outputs -o json
if ($LASTEXITCODE -ne 0) { throw 'Deployment failed. See docs/troubleshooting.md.' }
$out = ($json -join "`n") | ConvertFrom-Json

$lines = @(
    "FOUNDRY_PROJECT_ENDPOINT=$($out.projectEndpoint.value)"
    "FOUNDRY_RESOURCE_ENDPOINT=$($out.resourceEndpoint.value)"
    "CHAT_MODEL=$($out.chatDeployment.value)"
    "EMBEDDING_MODEL=$($out.embeddingDeployment.value)"
    "SEARCH_ENDPOINT=$($out.searchEndpoint.value)"
    "APPLICATIONINSIGHTS_CONNECTION_STRING=$($out.appInsightsConnectionString.value)"
)
# Write UTF-8 without BOM so every tool can read the file.
[IO.File]::WriteAllLines("$root/.env", $lines)
Write-Host "Done. Settings written to .env. Role assignments can take a few minutes to apply."

<#
.SYNOPSIS
  Deletes the workshop resource group and purges the soft-deleted Foundry resource.
#>
param(
    [string]$ResourceGroup = 'rg-carecompanion',
    [switch]$Yes
)
$ErrorActionPreference = 'Stop'

$tag = az group show -n $ResourceGroup --query tags.workload -o tsv
if ($LASTEXITCODE -ne 0) { throw "Resource group $ResourceGroup was not found." }
if ($tag -ne 'carecompanion-workshop') {
    throw "Refusing to delete ${ResourceGroup}: it was not created by this workshop."
}
if (-not $Yes) {
    $answer = Read-Host "Delete $ResourceGroup and everything in it? Type the group name to confirm"
    if ($answer -ne $ResourceGroup) { Write-Host 'Cancelled.'; return }
}

$accounts = az cognitiveservices account list -g $ResourceGroup --query "[].{name:name, location:location}" -o json | ConvertFrom-Json
az group delete -n $ResourceGroup --yes
if ($LASTEXITCODE -ne 0) { throw 'Delete failed.' }
foreach ($account in $accounts) {
    az cognitiveservices account purge -n $account.name -g $ResourceGroup -l $account.location
}
Write-Host 'Resources deleted.'

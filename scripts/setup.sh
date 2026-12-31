#!/usr/bin/env bash
# Usage: ./scripts/setup.sh [resource-group] [location] [--with-search]
set -euo pipefail
RG="${1:-rg-carecompanion}"
LOCATION="${2:-eastus2}"
DEPLOY_SEARCH=false
[[ "${3:-}" == "--with-search" ]] && DEPLOY_SEARCH=true
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

PRINCIPAL_ID="$(az ad signed-in-user show --query id -o tsv)"
az group create -n "$RG" -l "$LOCATION" --tags workload=carecompanion-workshop -o none
echo "Deploying infrastructure (5 to 25 minutes)..."
az deployment group create -g "$RG" -n carecompanion -f "$ROOT/infra/main.bicep" \
  -p principalId="$PRINCIPAL_ID" deploySearch="$DEPLOY_SEARCH" -o none

out() { az deployment group show -g "$RG" -n carecompanion --query "properties.outputs.$1.value" -o tsv | tr -d '\r'; }
cat > "$ROOT/.env" <<EOF
FOUNDRY_PROJECT_ENDPOINT=$(out projectEndpoint)
FOUNDRY_RESOURCE_ENDPOINT=$(out resourceEndpoint)
CHAT_MODEL=$(out chatDeployment)
EMBEDDING_MODEL=$(out embeddingDeployment)
SEARCH_ENDPOINT=$(out searchEndpoint)
APPLICATIONINSIGHTS_CONNECTION_STRING=$(out appInsightsConnectionString)
EOF
echo "Done. Settings written to .env. Role assignments can take a few minutes to apply."

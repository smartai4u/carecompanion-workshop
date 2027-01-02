#!/usr/bin/env bash
# Usage: ./scripts/setup.sh [resource-group] [location] [--with-search] [--free]
#   --with-search  add Azure AI Search (Basic, billed hourly) for Lab 5
#   --free         add it on the Free tier instead (one per subscription)
set -euo pipefail
RG="${1:-rg-carecompanion}"
LOCATION="${2:-eastus2}"
DEPLOY_SEARCH=false
SEARCH_SKU=basic
for ARG in "${@:3}"; do
  case "$ARG" in
    --with-search) DEPLOY_SEARCH=true ;;
    --free) DEPLOY_SEARCH=true; SEARCH_SKU=free ;;
    *) echo "Unknown option: $ARG" >&2; exit 1 ;;
  esac
done
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

PRINCIPAL_ID="$(az ad signed-in-user show --query id -o tsv | tr -d '\r')"
az group create -n "$RG" -l "$LOCATION" --tags workload=carecompanion-workshop -o none
echo "Deploying infrastructure (5 to 25 minutes)..."
az deployment group create -g "$RG" -n carecompanion -f "$ROOT/infra/main.bicep" \
  -p principalId="$PRINCIPAL_ID" deploySearch="$DEPLOY_SEARCH" searchSku="$SEARCH_SKU" -o none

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

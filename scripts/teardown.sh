#!/usr/bin/env bash
# Usage: ./scripts/teardown.sh [resource-group]
set -euo pipefail
RG="${1:-rg-carecompanion}"
TAG="$(az group show -n "$RG" --query tags.workload -o tsv | tr -d '\r')"
if [[ "$TAG" != "carecompanion-workshop" ]]; then
  echo "Refusing to delete $RG: it was not created by this workshop." >&2
  exit 1
fi
read -r -p "Delete $RG and everything in it? Type the group name to confirm: " ANSWER
[[ "$ANSWER" == "$RG" ]] || { echo "Cancelled."; exit 0; }

ACCOUNTS="$(az cognitiveservices account list -g "$RG" --query "[].[name,location]" -o tsv | tr -d '\r')"
az group delete -n "$RG" --yes
while read -r NAME LOCATION; do
  [[ -n "$NAME" ]] && az cognitiveservices account purge -n "$NAME" -g "$RG" -l "$LOCATION"
done <<< "$ACCOUNTS"
echo "Resources deleted."

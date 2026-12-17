#!/bin/bash
# Current price + the next 12 hours (48 × 15 min)
set -euo pipefail
cd "$(dirname "$0")"
source .env

curl -s "https://data-api.tibber.com/v1/homes/$HOME_ID/prices?since=$(date -u +%FT%TZ)" \
  -H "Accept: application/json" \
  -H "Authorization: Bearer $(./tibber_token.sh)" | jq '.items[:48]'

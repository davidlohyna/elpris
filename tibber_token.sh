#!/bin/bash
# Print a valid Tibber access token on stdout.
# Refreshes it first if it has expired (or expires within 5 minutes) and
# saves the new tokens back into .env. Pass --refresh to force a refresh.
# Usage: ACCESS_TOKEN=$(./tibber_token.sh)
set -euo pipefail
cd "$(dirname "$0")"
source .env

# Replace KEY=... in .env with a new value
set_env() {
  sed -i '' "s|^$1=.*|$1=$2|" .env
}

# Seconds until the access token's "exp" claim (negative if expired)
token_seconds_left() {
  local payload exp
  payload=$(cut -d. -f2 <<<"$ACCESS_TOKEN" | tr '_-' '/+')
  while (( ${#payload} % 4 )); do payload+="="; done
  exp=$(base64 -d <<<"$payload" 2>/dev/null | jq -r '.exp // 0') || exp=0
  echo $(( exp - $(date +%s) ))
}

refresh_token() {
  local resp new_refresh
  resp=$(curl -s -X POST https://thewall.tibber.com/connect/token \
    --data-urlencode grant_type=refresh_token \
    --data-urlencode refresh_token="$REFRESH_TOKEN" \
    --data-urlencode client_id="$CLIENT_ID" \
    --data-urlencode client_secret="$CLIENT_SECRET")

  if ! jq -e '.access_token' >/dev/null <<<"$resp"; then
    echo "Token refresh failed: $resp" >&2
    echo "Run python3 tibber_auth.py to log in again." >&2
    exit 1
  fi

  ACCESS_TOKEN=$(jq -r '.access_token' <<<"$resp")
  set_env ACCESS_TOKEN "$ACCESS_TOKEN"
  # Tibber rotates the refresh token on every refresh; keep the new one
  new_refresh=$(jq -r '.refresh_token // empty' <<<"$resp")
  if [[ -n "$new_refresh" ]]; then
    set_env REFRESH_TOKEN "$new_refresh"
  fi
  echo "Access token refreshed." >&2
}

if [[ "${1:-}" == "--refresh" ]] || (( $(token_seconds_left) < 300 )); then
  refresh_token
fi

echo "$ACCESS_TOKEN"

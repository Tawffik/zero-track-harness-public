#!/usr/bin/env bash
# record-api-evidence.sh - record one API request as evidence, with sectool.
#
# Why sectool for this and not capture.py: on the same request (GET /login, 2,795 bytes)
# capture.py keeps a 400-character body preview, 14% of the response; sectool keeps the
# whole body, lists the flow with its id and size, and can replay it. Measured 2026-12-12.
# capture.py is NOT replaced: it is the only one that returns a rendered screenshot.
#
# The MCP proxy defaults to 8080, which is already taken on the room host, so the port
# is always set here and can be overridden with SECTOL_PROXY_PORT / SECTOL_MCP_PORT.
#
#   ./scripts/record-api-evidence.sh https://example.com/api/thing
#   ./scripts/record-api-evidence.sh https://example.com/login POST 'a=1&b=2'
#
# Requires: sectool on PATH (go install github.com/go-appsec/toolbox/sectool@latest), curl.
set -euo pipefail

URL="${1:?usage: record-api-evidence.sh <url> [method] [body]}"
METHOD="${2:-GET}"
BODY="${3:-}"
PROXY_PORT="${SECTOL_PROXY_PORT:-18080}"
MCP_PORT="${SECTOL_MCP_PORT:-19119}"
CA="${SECTOL_CA:-$HOME/.sectool/ca.pem}"
MCP_URL="http://127.0.0.1:${MCP_PORT}/mcp"

command -v sectool >/dev/null || { echo "sectool not on PATH: go install github.com/go-appsec/toolbox/sectool@latest" >&2; exit 2; }

sectool mcp --proxy-port "$PROXY_PORT" --port "$MCP_PORT" >/tmp/sectool-$$.log 2>&1 &
SPID=$!
trap 'kill "$SPID" 2>/dev/null || true' EXIT

for _ in $(seq 1 40); do
  [ -f "$CA" ] && (exec 3<>"/dev/tcp/127.0.0.1/${PROXY_PORT}") 2>/dev/null && break
  sleep 0.5
done
[ -f "$CA" ] || { echo "no CA at $CA - the proxy did not start; see /tmp/sectool-$$.log" >&2; exit 3; }

if [ -n "$BODY" ]; then
  curl -sS -m 60 --cacert "$CA" -o /dev/null -w 'recorded: %{http_code} %{size_download} bytes\n' \
    -x "http://127.0.0.1:${PROXY_PORT}" -X "$METHOD" --data "$BODY" "$URL"
else
  curl -sS -m 60 --cacert "$CA" -o /dev/null -w 'recorded: %{http_code} %{size_download} bytes\n' \
    -x "http://127.0.0.1:${PROXY_PORT}" -X "$METHOD" "$URL"
fi

sectool --mcp-url "$MCP_URL" proxy list
echo "--- full body and headers of the newest flow:"
sectool --mcp-url "$MCP_URL" proxy list --since 0 >/dev/null 2>&1 || true
sectool --mcp-url "$MCP_URL" proxy summary

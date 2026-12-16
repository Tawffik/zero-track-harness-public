#!/usr/bin/env bash
# Run every confirmed-bug PoC, print PASS/FAIL/SKIP and business impact.
# Usage: ./run_all_pocs.sh [--light] [--only oauth|superdrug|mcp|bitcoin|ssv]
set -uo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
OUT="${POC_RESULTS_DIR:-/tmp/bughunter-poc-results}"
mkdir -p "$OUT"
MODE="all"; ONLY=""
while [ $# -gt 0 ]; do
  case "$1" in
    --light|--no-heavy) MODE="light"; shift ;;
    --only) ONLY="$2"; shift 2 ;;
    -h|--help) sed -n '2,5p' "$0"; exit 0 ;;
    *) echo "unknown: $1" >&2; exit 2 ;;
  esac
done
has(){ command -v "$1" >/dev/null 2>&1; }
declare -a NAMES STATUS IMPACT
record(){ NAMES+=("$1"); STATUS+=("$2"); IMPACT+=("$3"); }
section(){ printf '\n===== %s =====\n' "$1"; }

should_run(){ [ -z "$ONLY" ] && return 0; [ "$ONLY" = "$1" ]; }

run_oauth(){
  should_run oauth || return 0
  section "Aiven OAuth code interception (High 8.1)"
  if ! has curl || ! has python3; then record oauth SKIP "needs curl+python3"; return; fi
  local f="$OUT/oauth.txt"
  if timeout 90 bash "$ROOT/aiven.io/poc/oauth_chain_poc.sh" --token-check >"$f" 2>&1 \
     && grep -q 'CONFIRMED: attacker redirect_uri' "$f"; then
    record oauth PASS "admin-api code interception primitive; victim Okta hop NOT executed"
  else
    record oauth FAIL "see $f"
  fi
  tail -3 "$f"
}

run_superdrug(){
  should_run superdrug || return 0
  section "Superdrug Video GP multi-tenant exposure (Medium 5.3)"
  if ! has curl || ! has python3; then record superdrug SKIP "needs curl+python3"; return; fi
  local f="$OUT/superdrug.txt"
  if timeout 90 bash "$ROOT/superdrug.com/poc/videogp_poc.sh" >"$f" 2>&1 \
     && grep -q 'CONFIRMED: unauthenticated tenant' "$f"; then
    record superdrug PASS "unauthenticated tenant registry + live GP schedule; no PII"
  else
    record superdrug FAIL "see $f"
  fi
  tail -3 "$f"
}

run_mcp(){
  should_run mcp || return 0
  [ "$MODE" = light ] && { record mcp SKIP "--light"; return; }
  section "Aiven MCP write-guard -> PostgreSQL RCE primitive (High/Critical conditional)"
  if ! has git || ! has npm || ! has docker; then record mcp SKIP "needs git+npm+docker"; return; fi
  local f="$OUT/mcp.txt"
  if timeout 600 bash "$ROOT/aiven.io/poc/mcp_rce_poc.sh" >"$f" 2>&1 \
     && grep -q 'CONFIRMED: COPY ... TO PROGRAM executed' "$f"; then
    record mcp PASS "guard bypass + local command execution; production role NOT executed"
  else
    record mcp FAIL "see $f"
  fi
  tail -4 "$f"
}

run_bitcoin(){
  should_run bitcoin || return 0
  [ "$MODE" = light ] && { record bitcoin SKIP "--light"; return; }
  section "OKX Bitcoin BIP-322 Taproot bypass (Critical 9.1)"
  if ! has git || ! has go; then record bitcoin SKIP "needs git+go"; return; fi
  local f="$OUT/bitcoin.txt" d="$OUT/okx-sdk"
  rm -rf "$d"
  {
    git clone --depth 1 https://github.com/okx/go-wallet-sdk "$d" &&
    cd "$d/coins/bitcoin" &&
    go mod tidy >/dev/null 2>&1 &&
    cp "$ROOT/okx.com/poc/bitcoin_bip322_p2tr_bypass_test.go" . &&
    go test -run TestBIP322_P2TR_IgnoresClaimedAddress -v
  } >"$f" 2>&1
  if grep -q 'CONFIRMED: attacker key verified for victim P2TR address' "$f"; then
    record bitcoin PASS "attacker key authenticates as victim Taproot address"
  else
    record bitcoin FAIL "see $f"
  fi
  tail -4 "$f"
}

run_ssv(){
  should_run ssv || return 0
  [ "$MODE" = light ] && { record ssv SKIP "--light"; return; }
  section "SSV partial-removal vUnits (Critical accounting, KNOWN ISSUE)"
  if ! has git || ! has forge; then record ssv SKIP "needs git+forge"; return; fi
  local f="$OUT/ssv.txt" d="$OUT/ssv-network"
  if ! has npm; then record ssv SKIP "needs npm for OpenZeppelin"; return; fi
  rm -rf "$d"
  {
    git clone --depth 1 https://github.com/ssvlabs/ssv-network "$d" &&
    (cd "$d" && npm install --no-save --no-audit --no-fund @openzeppelin/contracts@4.9.6 >/dev/null 2>&1) &&
    cp "$ROOT/ssv.network/POC/PoC_SSVPartialRemoval.t.sol" "$d/test/" &&
    cd "$d" && forge test --match-contract SSVPartialRemovalPoC -vv
  } >"$f" 2>&1
  if grep -q '4 passed' "$f"; then
    record ssv PASS "phantom vUnits confirmed; Known Issues 6a/6e — DO NOT SUBMIT"
  else
    record ssv FAIL "see $f"
  fi
  tail -4 "$f"
}

run_oauth; run_superdrug; run_mcp; run_bitcoin; run_ssv

printf '\n===== SUMMARY =====\n'
printf '%-12s %-6s %s\n' 'PoC' 'Result' 'Business impact / note'
for i in "${!NAMES[@]}"; do
  printf '%-12s %-6s %s\n' "${NAMES[$i]}" "${STATUS[$i]}" "${IMPACT[$i]}"
done
printf '\nArtifacts: %s\n' "$OUT"
[ "${#STATUS[@]}" -gt 0 ] || exit 1
for s in "${STATUS[@]}"; do [ "$s" = FAIL ] && exit 1; done
exit 0

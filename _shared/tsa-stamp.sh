#!/usr/bin/env bash
# tsa-stamp.sh - RFC 3161 trusted timestamp over any file, free and account-less.
#
#   tsa-stamp.sh stamp  <file>            -> <file>.tsq  <file>.tsr  (+ .sha256)
#   tsa-stamp.sh verify <file>            -> checks the token against the TSA chain
#
# Why: an RFC 3161 token is signed by a public Time-Stamp Authority over the
# SHA-512 digest of your file. Anyone can verify, offline, that the file existed
# at that time and has not changed since, without trusting you or our box.
# Complements OpenTimestamps (Bitcoin-anchored, takes ~1h to confirm); this one
# is instant and is the one to run the moment a capture is finished.
set -euo pipefail

TSA_URL="${TSA_URL:-https://freetsa.org/tsr}"
CA_URL="${CA_URL:-https://freetsa.org/files/cacert.pem}"
CRT_URL="${CRT_URL:-https://freetsa.org/files/tsa.crt}"
CACHE="${CACHE:-$HOME/.local/share/tsa}"
mkdir -p "$CACHE"
CA="$CACHE/freetsa-cacert.pem"
CRT="$CACHE/freetsa-tsa.crt"

fetch_chain() {
  [ -s "$CA" ] || curl -fsSL -o "$CA" "$CA_URL"
  [ -s "$CRT" ] || curl -fsSL -o "$CRT" "$CRT_URL"
}

case "${1:-}" in
  stamp)
    f="${2:?usage: tsa-stamp.sh stamp <file>}"
    fetch_chain
    openssl ts -query -data "$f" -no_nonce -sha512 -cert -out "$f.tsq"
    curl -fsSL -H "Content-Type: application/timestamp-query" \
         --data-binary "@$f.tsq" "$TSA_URL" -o "$f.tsr"
    sha256sum "$f" | tee "$f.sha256"
    openssl ts -reply -in "$f.tsr" -text | sed -n '1,12p'
    ;;
  verify)
    f="${2:?usage: tsa-stamp.sh verify <file>}"
    fetch_chain
    openssl ts -verify -in "$f.tsr" -queryfile "$f.tsq" \
      -CAfile "$CA" -untrusted "$CRT"
    ;;
  *)
    sed -n '2,10p' "$0"; exit 2 ;;
esac

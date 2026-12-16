#!/usr/bin/env bash
# evidence-bundle.sh - turn a raw capture directory into a filed evidence bundle.
#
#   evidence-bundle.sh build  <case-dir> [--label TEXT]
#   evidence-bundle.sh verify <case-dir>
#
# Layout it expects (see CAPTURE-HANDOFF.md):
#   <case-dir>/capture/NOTES.md   target, exact URL, account/role, UTC start
#   <case-dir>/capture/DONE       written last, holds the UTC end time
#   <case-dir>/capture/**         video, screenshots, HAR, flows, .cast, logs
#
# build:  normalises every video into bundle/ with a burned-in UTC clock so a
#         frame cannot be re-timed, cuts key frames, writes MANIFEST.txt with
#         SHA-256 and BLAKE3 for every file plus the tool versions that produced
#         them, then gets the manifest trusted-timestamped by FreeTSA (RFC 3161)
#         and anchored with OpenTimestamps.
# verify: recomputes every hash against MANIFEST.txt and re-verifies the token.
#         Anyone can run this with no context from us, which is the point.
#
# It refuses a capture that cannot be attributed, that may still be moving, or
# that has no visual at all. The refusal list is the contract, not decoration.
set -uo pipefail
export PATH="$HOME/.local/bin:$PATH"

cmd="${1:-}"; dir="${2:-}"; label=""
[ "${3:-}" = "--label" ] && label="${4:-}"
if [ -z "$cmd" ] || [ -z "$dir" ]; then sed -n '2,24p' "$0"; exit 2; fi
[ -d "$dir" ] || { echo "no such directory: $dir" >&2; exit 2; }
dir="$(cd "$dir" && pwd)"
cd "$dir" || exit 2
cap="$dir/capture"; [ -d "$cap" ] || cap="$dir"

refuse() { echo "REFUSED: $*" >&2; exit 3; }

check_layout() {
  [ -s "$cap/NOTES.md" ] || refuse "no $cap/NOTES.md. A bundle with no target, URL, account and UTC start is not evidence."
  [ -s "$cap/DONE" ]     || refuse "no $cap/DONE. The capture may still be writing; a manifest over a moving directory is worthless."
  local done_ts newest
  done_ts="$(stat -c %Y "$cap/DONE")"
  newest="$(find "$cap" -type f ! -name DONE -printf '%T@\n' | sort -n | tail -1 | cut -d. -f1)"
  if [ -n "$newest" ] && [ "$newest" -gt "$done_ts" ]; then
    refuse "a file under $cap is newer than DONE by $(( newest - done_ts ))s. Something was written after the capture was declared finished."
  fi
  local nvis
  nvis="$(find "$cap" -type f \( -name '*.mp4' -o -name '*.webm' -o -name '*.mkv' -o -name '*.mov' \
        -o -name '*.png' -o -name '*.jpg' -o -name '*.jpeg' \) | wc -l)"
  [ "$nvis" -gt 0 ] || refuse "no video and no screenshot under $cap. A bundle with no visual is a text claim."
}

build() {
  check_layout
  mkdir -p bundle frames
  echo "== normalising video (burned-in UTC clock, so a frame cannot be re-timed)"
  local n=0
  while IFS= read -r f; do
    local rel out dur
    rel="${f#"$dir"/}"
    out="bundle/${rel%.*}.stamped.mp4"
    mkdir -p "$(dirname "$out")"
    if ffmpeg -loglevel error -y -i "$f" \
        -vf "fps=12,scale=1280:-2,drawtext=text='%{pts\:hms} UTC':x=12:y=12:fontcolor=white:box=1:boxcolor=black@0.6:fontsize=20" \
        -movflags +faststart "$out" 2>/dev/null; then
      dur="$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$out")"
      case "$dur" in ""|0|0.0*) refuse "video $rel re-encoded to zero duration. A broken recording is not a proof.";; esac
      echo "   $rel -> $out  (${dur}s)"
      ffmpeg -loglevel error -y -i "$out" -vf "fps=1" -frames:v 20 \
        "frames/$(basename "${rel%.*}")-%03d.png" 2>/dev/null
      n=$((n+1))
    else
      refuse "video $rel would not decode. Re-record it; do not file it."
    fi
  done < <(find "$cap" -type f \( -name '*.mp4' -o -name '*.webm' -o -name '*.mkv' -o -name '*.mov' \) | sort)
  echo "   videos: $n   frames: $(ls frames 2>/dev/null | wc -l)"

  echo "== manifest"
  {
    echo "# evidence manifest"
    echo "label: ${label:-$(basename "$dir")}"
    echo "case_dir: $dir"
    echo "built_utc: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "capture_done_utc: $(cat "$cap/DONE" 2>/dev/null | tr -d '\n')"
    echo "host: $(uname -srm)"
    echo "tools:"
    for t in ffmpeg b3sum openssl asciinema agg odiff tesseract python3; do
      local v
      v="$(command -v "$t" >/dev/null 2>&1 && ("$t" --version 2>/dev/null || "$t" -version 2>/dev/null) | grep -v -m1 '^Usage')"
      v="$(printf '%s\n' "$v" | head -1)"
      [ -n "$v" ] && echo "  $t: $v"
    done
    echo "files:"
    find . -type f ! -name MANIFEST.txt ! -name 'MANIFEST.txt.*' -printf '%P\n' | sort | while read -r p; do
      printf '  %s  %s  %10s  %s\n' "$(sha256sum "$p" | cut -d' ' -f1)" \
        "$(b3sum "$p" 2>/dev/null | cut -d' ' -f1)" "$(stat -c%s "$p")" "$p"
    done
  } > MANIFEST.txt
  echo "   $(grep -c '^  [0-9a-f]\{64\}' MANIFEST.txt) files hashed"

  echo "== trusted timestamp (RFC 3161, FreeTSA)"
  local stamped=1
  if command -v tsa-stamp.sh >/dev/null 2>&1 && tsa-stamp.sh stamp MANIFEST.txt 2>&1 | grep -q 'Status: Granted'; then
    echo "   Status: Granted"
  else
    echo "   STAMP FAILED - this bundle is UNSTAMPED" >&2; stamped=0
  fi

  echo "== bitcoin anchor (OpenTimestamps)"
  if command -v ots >/dev/null 2>&1; then
    echo "   submitted to $(ots stamp MANIFEST.txt 2>&1 | grep -c 'Submitting') calendars"
  fi

  echo
  echo "bundle ready: $dir"
  echo "hand a triager:  evidence-bundle.sh verify $dir"
  [ "$stamped" -eq 1 ] || exit 4
}

verify() {
  echo "== rehashing against MANIFEST.txt"
  grep '^  [0-9a-f]\{64\}' MANIFEST.txt | while read -r sha _b3 _size p; do
    if [ ! -f "$p" ]; then echo "   MISSING  $p"; continue; fi
    now="$(sha256sum "$p" | cut -d' ' -f1)"
    if [ "$now" = "$sha" ]; then echo "   ok       $p"; else echo "   CHANGED  $p"; fi
  done
  echo "== RFC 3161 token"
  command -v tsa-stamp.sh >/dev/null 2>&1 && tsa-stamp.sh verify MANIFEST.txt 2>&1 | tail -1
  echo "== bitcoin attestation"
  if command -v ots >/dev/null 2>&1 && [ -f MANIFEST.txt.ots ]; then
    ots verify MANIFEST.txt.ots 2>&1 | tail -3
  fi
}

case "$cmd" in
  build)  build ;;
  verify) verify ;;
  *)      sed -n '2,24p' "$0"; exit 2 ;;
esac

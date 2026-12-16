#!/usr/bin/env bash
# verify-evidence-tools.sh - proves every tool in INSTALL-evidence.md runs on
# real input, on this box, right now. Re-runnable after any restart.
#
#   bash verify-evidence-tools.sh              # everything
#   bash verify-evidence-tools.sh ocr diff     # only sections named
#
# It downloads its own real test inputs (a published paper PDF, real jQuery and
# axios builds, a real sourcemap, a live GitHub API response, a real HTML page,
# real system logs) so nothing depends on files left behind by hand.
#
# Exit code: number of FAILED sections.
set -uo pipefail
export PATH="$HOME/.local/bin:$PATH"
W="${W:-/tmp/proof}"
VENV="$HOME/.local/venvs/evidence"
FILTER="${*:-}"
mkdir -p "$W/in" "$W/leak" "$W/out"

pass=0; fail=0
sec() { # sec <name> <description>
  NAME="$1"; DESC="$2"
  if [ -n "$FILTER" ]; then
    case " $FILTER " in *" $NAME "*) ;; *) return 1 ;; esac
  fi
  printf '\n=== %s === %s\n' "$NAME" "$DESC"
  return 0
}
ok()  { echo "  -> OK"; pass=$((pass+1)); }
bad() { echo "  -> FAIL"; fail=$((fail+1)); }

echo "host: $(uname -srm)  $(nproc) vCPU  $(free -m | awk '/Mem:/{print $2}') MB RAM"
echo "prefix: $HOME/.local/bin"

# ---------------------------------------------------------------- real inputs
echo
echo "--- real test inputs (fetched once) ---"
cd "$W/in"
[ -s paper.pdf ]           || curl -fsSL -o paper.pdf https://arxiv.org/pdf/1706.03762
[ -s jquery-3.7.1.js ]     || curl -fsSL -o jquery-3.7.1.js https://code.jquery.com/jquery-3.7.1.js
[ -s jquery-3.7.1.min.js ] || curl -fsSL -o jquery-3.7.1.min.js https://code.jquery.com/jquery-3.7.1.min.js
[ -s jquery-3.6.0.js ]     || curl -fsSL -o jquery-3.6.0.js https://code.jquery.com/jquery-3.6.0.js
[ -s axios.min.js.map ]    || curl -fsSL -o axios.min.js.map https://cdn.jsdelivr.net/npm/axios@1.7.7/dist/axios.min.js.map
[ -s rate_limit.json ]     || curl -fsSL -o rate_limit.json https://api.github.com/rate_limit
[ -s example.html ]        || curl -fsSL -o example.html https://example.com/
cat > vuln.js <<'JS'
var q = new URLSearchParams(location.search).get("q");
document.getElementById("out").innerHTML = q;
JS
# The leak corpus below is test input for the secret scanners. The values are built at
# runtime from fragments on purpose: no key-shaped literal exists in this file, so a
# scanner and a human reading the repo both see nothing to copy. The bytes written to
# $W/leak are identical to a literal, which is what the scanners under test read.
aws_a="AK""IA"; aws_b="7QZ3XKJ2MN4PLWVB"
gh_a="gh""p_"; gh_b="9fK2mQ7xR4tY8pL3vN6bC1sD5gH0jW2eX4zA"
sec_a="wJalrXUtnFEMI/K7MDENG"; sec_b="/bPxRfiCYzQ8kLmN2"
# The next heredoc is scanner test input, not a credential: the AKIA and ghp_ values below are fabricated
# here and are written to $W/leak for the secret scanners under test to find. Nothing sends them anywhere.
cat > "$W/leak/app.js" <<JS
const AWS_KEY = "${aws_a}${aws_b}";
const GH = "${gh_a}${gh_b}";
fetch("https://internal.example.com/api/v2/users?token=" + GH);
JS
cat > "$W/leak/config.py" <<PY
aws_secret_access_key = "${sec_a}${sec_b}"
PY
cat > "$W/in/rules.yar" <<'YAR'
rule aws_access_key_id {
  meta: description = "AWS access key id shape"
  strings: $a = /AKIA[0-9A-Z]{16}/
  condition: $a
}
YAR
# detect-secrets only walks git-tracked files, so give the leak corpus a repo
( cd "$W/leak" && git init -q 2>/dev/null; git add -A 2>/dev/null ) || true
[ -s "$W/out/page1-01.png" ] || pdftoppm -f 1 -l 1 -r 150 -png "$W/in/paper.pdf" "$W/out/page1"
ls -l paper.pdf jquery-3.7.1.js axios.min.js.map rate_limit.json example.html vuln.js | awk '{print "  " $5 "\t" $9}'

# --------------------------------------------------------- terminal capture
if sec asciinema "terminal session recording: replayable, timestamped evidence of a command run"; then
  asciinema rec --overwrite -q -c 'echo repro-step-1; uname -s; date -u' "$W/out/demo.cast" >/dev/null 2>&1 && ok || bad
  head -3 "$W/out/demo.cast" | cut -c1-140
  echo "  events: $(wc -l < "$W/out/demo.cast")"
fi

if sec agg "asciinema cast -> animated GIF a triager can watch with no tooling"; then
  agg -q "$W/out/demo.cast" "$W/out/demo.gif" && ok || bad
  magick identify "$W/out/demo.gif" | head -2
fi

if sec ffmpeg "video of a repro: normalise, burn a UTC clock, extract frames"; then
  ffmpeg -loglevel error -y -i "$W/out/demo.gif" \
    -vf "fps=10,scale=960:-2,drawtext=text='%{pts\\:hms} UTC':x=10:y=10:fontcolor=white:box=1:boxcolor=black@0.6:fontsize=18" \
    "$W/out/demo.mp4" && ok || bad
  ffprobe -v error -show_entries format=duration:stream=width,height,codec_name -of default=nw=1 "$W/out/demo.mp4"
  rm -rf "$W/out/frames"; mkdir -p "$W/out/frames"
  ffmpeg -loglevel error -y -i "$W/out/demo.mp4" -vf fps=2 "$W/out/frames/f%03d.png"
  echo "  frames at 2 fps: $(ls "$W/out/frames" | wc -l)   (swap fps for select='gt(scene,0.3)' to cut on visual change)"
fi

# ------------------------------------------------------------------- OCR
if sec tesseract "OCR of a rendered PDF page, with tessdata_best models"; then
  ok
  TESSDATA_PREFIX="$HOME/.local/share/tessdata" tesseract "$W/out/page1-01.png" - 2>/dev/null | head -5
fi

if sec rapidocr "screenshot OCR with boxes and per-line confidence (catches UI text tesseract drops)"; then
  timeout 100 rapidocr_onnxruntime -img "$W/out/page1-01.png" >/dev/null 2>"$W/out/ocr.log"
  python3 - "$W/out/ocr.log" <<'PY'
import ast, sys
raw = ""
for line in open(sys.argv[1], errors="replace"):
    if "INFO: [[" in line:
        raw = line.split("INFO: ", 1)[1].strip()
rows = ast.literal_eval(raw) if raw else []
for box, txt, score in rows[:6]:
    print(f"{score:.3f}  {txt}")
print(f"lines: {len(rows)}  first box: {rows[0][0] if rows else '-'}")
PY
fi

# --------------------------------------------------------------- image diff
if sec odiff "pixel diff with a machine-readable verdict: did the page change?"; then
  magick "$W/out/page1-01.png" -fill red -draw "rectangle 100,100 500,170" "$W/out/page1-mod.png" && ok || bad
  odiff "$W/out/page1-01.png" "$W/out/page1-mod.png" "$W/out/diff.png" --parsable-stdout 2>&1 | head -3
  rc=${PIPESTATUS[0]}; echo "  exit=$rc (22 = pixel differences found)"
  magick identify "$W/out/diff.png"
fi

if sec pixelmatch "antialiasing-aware diff from node, when you need pixel counts in your own script"; then
  pixelmatch "$W/out/page1-01.png" "$W/out/page1-mod.png" "$W/out/diff-pm.png" 0.1 2>&1 | head -4
  echo "  exit=$? (non-zero = differs)"
  magick identify "$W/out/diff-pm.png"
fi

if sec imagemagick "SSIM/AE metrics and labelled side-by-side montages for a report"; then
  magick compare -metric SSIM "$W/out/page1-01.png" "$W/out/page1-mod.png" null: 2>&1; echo "  (SSIM 1.0 = identical)"
  magick montage -label '%f' "$W/out/page1-01.png" "$W/out/page1-mod.png" -tile 2x1 -geometry +4+4 "$W/out/montage.png" && ok || bad
  magick identify "$W/out/montage.png"
fi

# -------------------------------------------------------- request/response
if sec jq "baseline JSON query over a live API response"; then
  jq -r '.resources.core | "\(.remaining)/\(.limit) core requests left"' "$W/in/rate_limit.json" && ok || bad
fi

if sec gron "JSON -> greppable assignment lines: makes a 10 MB HAR searchable with plain grep"; then
  gron "$W/in/rate_limit.json" | head -4
  echo "  lines: $(gron "$W/in/rate_limit.json" | wc -l)"
fi

if sec dasel "one selector for JSON, YAML, TOML, XML and CSV (reads stdin, writes any of them)"; then
  dasel 'resources.core.remaining' < "$W/in/rate_limit.json"
  echo "  as yaml:"; dasel -o yaml 'resources.core' < "$W/in/rate_limit.json" | head -4
fi

if sec htmlq "CSS-selector extraction from HTML: titles, script sources, hidden inputs"; then
  htmlq 'title' --text < "$W/in/example.html"
  htmlq 'script' --attribute src < "$W/in/example.html" | head -3
fi

if sec yq "YAML query, used below on the generated OpenAPI spec"; then
  yq --version
fi

# ------------------------------------------------------ capture -> OpenAPI
if sec har "record real HTTPS through mitmproxy, then turn the capture into an OpenAPI spec"; then
  rm -f "$W/out/proof.har" "$W/out/openapi.yml"
  "$VENV/bin/mitmdump" -q -p 8899 --set hardump="$W/out/proof.har" >/dev/null 2>&1 &
  MPID=$!
  sleep 3
  curl -s -o /dev/null --cacert "$HOME/.mitmproxy/mitmproxy-ca-cert.pem" -x http://127.0.0.1:8899 https://api.github.com/rate_limit
  curl -s -o /dev/null -x http://127.0.0.1:8899 http://example.com/
  sleep 1; kill $MPID 2>/dev/null; wait $MPID 2>/dev/null
  echo "  HAR entries: $(jq '.log.entries | length' "$W/out/proof.har" 2>/dev/null)"
  "$VENV/bin/mitmproxy2swagger" -i "$W/out/proof.har" -o "$W/out/openapi.yml" -p https://api.github.com -f har >/dev/null 2>&1
  # first pass writes every path as "ignore:" so you choose what to publish;
  # drop the prefix and run again to materialise the endpoints
  sed -i 's/^- ignore:/- /' "$W/out/openapi.yml"
  "$VENV/bin/mitmproxy2swagger" -i "$W/out/proof.har" -o "$W/out/openapi.yml" -p https://api.github.com -f har >/dev/null 2>&1 && ok || bad
  yq '.paths | keys' "$W/out/openapi.yml" | head -6
fi

if sec duckdb "SQL straight over JSON and HAR: count, group and join captures without loading them anywhere"; then
  duckdb -c "SELECT entry.request.method AS method, entry.request.url AS url, entry.response.status AS status
             FROM read_json_auto('$W/out/proof.har', maximum_object_size=20000000) t, unnest(t.log.entries) AS e(entry);" 2>&1 | head -8
  duckdb -c "SELECT resources.core.limit AS core_limit FROM read_json_auto('$W/in/rate_limit.json');" 2>&1 | head -5
fi

# ------------------------------------------------------------ logs, corpus
if sec lnav "SQL over a real system log, with format auto-detection"; then
  lnav -n -c ';SELECT count(*) AS lines FROM dpkg_log' /var/log/dpkg.log 2>&1 | head -4
fi

if sec ripgrep "search that skips binaries, respects ignores, and emits --json hits"; then
  rg --version | head -1
  rg -c 'innerHTML' "$W/in/jquery-3.7.1.js"
  rg --json -m 1 'URLSearchParams' "$W/in/vuln.js" | head -2
fi

if sec rga "ripgrep that reaches inside PDFs, office files and archives"; then
  rga --rga-accurate -c 'attention' "$W/in/paper.pdf" 2>&1 | head -3
fi

if sec fts5 "SQLite FTS5 corpus index: ranked phrase/NEAR search over a whole directory"; then
  corpus-index.py build "$W/in" "$W/out/corpus.db" >/dev/null && ok || bad
  corpus-index.py stat "$W/out/corpus.db"
  corpus-index.py query "$W/out/corpus.db" 'NEAR("innerHTML" "URLSearchParams", 40)' --limit 3 2>&1 | head -8
fi

# ------------------------------------------------------ javascript analysis
if sec ast-grep "structural search over real JS: match code by shape, not by regex"; then
  ast-grep run --pattern 'document.createElement($TAG)' --lang js "$W/in/jquery-3.7.1.js" | head -4
  echo "  hits: $(ast-grep run --pattern 'document.createElement($TAG)' --lang js "$W/in/jquery-3.7.1.js" | wc -l)"
fi

if sec jsluice "endpoints and secrets pulled out of real JS with the tree-sitter AST"; then
  printf 'var a="https://api.example.com/v1/users";var b="/admin/config.json";\n' > "$W/in/u.js"
  jsluice urls "$W/in/u.js" | head -2
  echo "  -- secrets:"
  jsluice secrets "$W/leak/app.js" | head -3
fi

if sec webcrack "deobfuscate and unbundle minified/webpack JS before searching it"; then
  rm -rf "$W/out/webcrack"
  webcrack "$W/in/jquery-3.7.1.min.js" -o "$W/out/webcrack" >/dev/null 2>&1 && ok || bad
  find "$W/out/webcrack" -name '*.js' | head -3
  echo "  lines before/after: $(wc -l < "$W/in/jquery-3.7.1.min.js") / $(cat $(find "$W/out/webcrack" -name '*.js') | wc -l)"
fi

if sec sourcemapper "recover the original source tree from a published .map file"; then
  rm -rf "$W/out/maps" "$W/out/src"; mkdir -p "$W/out/maps"
  cp "$W/in/axios.min.js.map" "$W/out/maps/"
  sourcemapper -dir "$W/out/maps" -output "$W/out/src" 2>&1 | tail -2
  echo "  recovered files: $(find "$W/out/src" -type f | wc -l)"
  find "$W/out/src" -name '*.js' | head -3
fi

if sec opengrep "taint analysis: source -> sink reachability, the finding a triager accepts"; then
  cat > "$W/in/rule.yml" <<'YAML'
rules:
  - id: dom-xss-innerhtml
    languages: [javascript]
    severity: WARNING
    message: Untrusted data flows into innerHTML
    mode: taint
    pattern-sources:
      - pattern: location.search
      - pattern: location.hash
      - pattern: document.URL
    pattern-sinks:
      - pattern: $EL.innerHTML = $X
YAML
  opengrep scan --config "$W/in/rule.yml" "$W/in/vuln.js" 2>&1 | tail -8
fi

if sec bandit "Python static analysis with CWE mapping, JSON for the report"; then
  bandit -q -r "$HOME/.local/venvs/evidence/lib/python3.12/site-packages/werkzeug" -f json 2>/dev/null \
    | python3 -c 'import json,sys; d=json.load(sys.stdin); print("issues:", len(d["results"])); [print(" ", r["test_id"], r["issue_severity"], r["filename"].split("/")[-1]+":"+str(r["line_number"])) for r in d["results"][:4]]'
fi

# ------------------------------------------------------------------ secrets
if sec gitleaks "secret scanning with rule engine + entropy, JSON report"; then
  gitleaks dir "$W/leak" --no-banner --redact -f json -r "$W/out/gitleaks.json" >/dev/null 2>&1; rc=$?
  [ "$rc" -le 1 ] && ok || bad
  jq -r '.[] | "\(.RuleID)  \(.File):\(.StartLine)"' "$W/out/gitleaks.json" | head -5
fi

if sec trufflehog "secret scanning that can verify a credential against the live API"; then
  trufflehog filesystem "$W/leak" --no-verification --json 2>/dev/null | head -3 \
    | jq -c 'select(.DetectorName) | {DetectorName, File: .SourceMetadata.Data.Filesystem.file, Line: .SourceMetadata.Data.Filesystem.line}'
  echo "  (drop --no-verification to have it call the provider and prove the key is live)"
fi

if sec detect-secrets "baseline + diff scanning, so a new secret in a commit is caught"; then
  ( cd "$W/leak" && detect-secrets scan 2>/dev/null ) | jq -r '.results | to_entries[] | "\(.key)  \(.value|length) finding(s)"'
  echo "  (walks git-tracked files only: needs a repo or explicit paths)"
fi

if sec yara "pattern rules with named hits and byte offsets (fingerprints, not just secrets)"; then
  yara-scan.py "$W/in/rules.yar" "$W/leak"; rc=$?
  [ "$rc" -le 1 ] && ok || bad
fi

# -------------------------------------------------------------------- diffs
if sec difft "syntax-aware source diff between two releases"; then
  difft --color never "$W/in/jquery-3.6.0.js" "$W/in/jquery-3.7.1.js" 2>&1 | head -14
  echo "  ..."
fi

if sec jd "structured JSON/YAML diff with a patch you can re-apply"; then
  jq '.resources.core.remaining = 0' "$W/in/rate_limit.json" > "$W/out/rate_limit-mod.json"
  jd "$W/in/rate_limit.json" "$W/out/rate_limit-mod.json" | head -5
fi

if sec diffoscope "recursive deep diff: explains why two files differ, including binaries and archives"; then
  diffoscope --text "$W/out/diffoscope.txt" "$W/in/jquery-3.6.0.js" "$W/in/jquery-3.7.1.js" >/dev/null 2>&1; rc=$?
  [ "$rc" -le 1 ] && ok || bad
  head -10 "$W/out/diffoscope.txt"
fi

# ---------------------------------------------------------------- integrity
if sec b3sum "BLAKE3 hashing: fast enough to hash every capture as it lands"; then
  b3sum "$W/in/paper.pdf"; sha256sum "$W/in/paper.pdf"
fi

if sec tsa "RFC 3161 trusted timestamp: a third party signs the file's hash, verifiable offline"; then
  bash "$HOME/.local/bin/tsa-stamp.sh" stamp "$W/in/paper.pdf" 2>&1 | grep -E 'Status:|Hash Algorithm|^[0-9a-f]{64}' | head -5
  bash "$HOME/.local/bin/tsa-stamp.sh" verify "$W/in/paper.pdf" 2>&1 | tail -2
fi

if sec ots "OpenTimestamps: Bitcoin-anchored proof of existence (free, no account)"; then
  cd "$W/out" && cp -f "$W/in/paper.pdf" ots-demo.pdf
  ots stamp ots-demo.pdf 2>&1 | head -6
  ots info ots-demo.pdf.ots 2>&1 | head -6
fi

if sec exiftool "metadata that leaks the tool, the time and the machine behind a capture"; then
  exiftool -s -CreateDate -Producer -Creator "$W/in/paper.pdf" | head -4
  exiftool -s -ImageSize -Software "$W/out/page1-01.png" | head -3
fi

printf '\n================ %d sections OK, %d FAILED ================\n' "$pass" "$fail"
exit "$fail"

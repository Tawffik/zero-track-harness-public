#!/usr/bin/env bash
# _shared/data-bootstrap.sh - rebuild the data and automation toolchain.
#
# Companion to _shared/INSTALL-data.md. Idempotent: run it on a fresh box, or
# again after a restart, and it installs only what is missing. No root, no sudo,
# no apt. Everything lands in $HOME/.local (binary, pip and tessdata), which a
# sandbox restart wipes, so this file is the persistence.
#
#   bash _shared/data-bootstrap.sh          # ~60-90 s, ~500 MB disk
#
# Exit code 0 means every check at the end printed a version.

set -uo pipefail

BIN="$HOME/.local/bin"
TESSDATA="$HOME/.local/share/tessdata"
mkdir -p "$BIN" "$TESSDATA"
export PATH="$BIN:$PATH"
export TESSDATA_PREFIX="$TESSDATA"
FAILED=0

step(){ printf '\n== %s\n' "$*"; }
ok(){   printf '   ok    %s\n' "$*"; }
bad(){  printf '   FAIL  %s\n' "$*"; FAILED=$((FAILED+1)); }
dl(){   curl -fsSL --retry 2 --max-time 240 -o "$2" "$1"; }

# ---------------------------------------------------------------- shell wiring
if ! grep -q 'data-bootstrap' "$HOME/.bashrc" 2>/dev/null; then
  cat >> "$HOME/.bashrc" <<'RC'
# data-bootstrap: toolchain PATH and OCR languages
export PATH="$HOME/.local/bin:$PATH"
export TESSDATA_PREFIX="$HOME/.local/share/tessdata"
RC
  ok "added PATH and TESSDATA_PREFIX to ~/.bashrc"
else
  ok "~/.bashrc already wired"
fi

# ------------------------------------------------------------ 1. dasel 3.11.2
step "dasel 3.11.2 (JSON/YAML/TOML/XML/CSV in one binary, MIT)"
if [ "$(dasel version 2>/dev/null | head -1)" = "3.11.2" ]; then ok "present"
else dl "https://github.com/TomWright/dasel/releases/download/v3.11.2/dasel_linux_amd64" "$BIN/dasel" \
  && chmod +x "$BIN/dasel" && ok "installed $(dasel version 2>/dev/null | head -1)" || bad "dasel"; fi

# -------------------------------------------------------------- 2. htmlq 0.4.0
step "htmlq 0.4.0 (CSS select in the shell, MIT)"
if htmlq --version 2>/dev/null | grep -q '0.4.0'; then ok "present"
else dl "https://github.com/mgdm/htmlq/releases/download/v0.4.0/htmlq-x86_64-linux.tar.gz" /tmp/htmlq.tgz \
  && tar xzf /tmp/htmlq.tgz -C /tmp && mv /tmp/htmlq "$BIN/htmlq" && chmod +x "$BIN/htmlq" \
  && ok "installed $(htmlq --version 2>/dev/null)" || bad "htmlq"; fi

# ------------------------------------------------------------- 3. protoc 36.2
step "protoc 36.2 (protobuf decode_raw without a .proto, BSD-3-Clause)"
if protoc --version 2>/dev/null | grep -q '36.2'; then ok "present"
else dl "https://github.com/protocolbuffers/protobuf/releases/download/v36.2/protoc-36.2-linux-x86_64.zip" /tmp/protoc.zip \
  && mkdir -p "$HOME/.local/protoc-36.2" && ( cd "$HOME/.local/protoc-36.2" && unzip -oq /tmp/protoc.zip ) \
  && cp "$HOME/.local/protoc-36.2/bin/protoc" "$BIN/protoc" && ok "installed $(protoc --version 2>/dev/null)" || bad "protoc"; fi

# ---------------------------------------------------------------- 4. qsv 30.0.0
step "qsv 30.0.0 (CSV toolkit: join, stats, frequency, schema, validate, excel, MIT)"
if qsv --version 2>/dev/null | grep -q '30.0.0'; then ok "present"
else dl "https://github.com/jqnatividad/qsv/releases/download/30.0.0/qsv-30.0.0-x86_64-unknown-linux-musl.zip" /tmp/qsv.zip \
  && unzip -oq /tmp/qsv.zip -d /tmp && mv /tmp/qsv "$BIN/qsv" && chmod +x "$BIN/qsv" \
  && ok "installed $(qsv --version 2>/dev/null | head -1)" || bad "qsv"; fi

# ------------------------------------------------------------------ 5. dyff
step "dyff 1.12.0 (semantic diff for YAML and JSON, MIT)"
if dyff version 2>/dev/null | grep -q '1.12.0'; then ok "present"
else dl "https://github.com/homeport/dyff/releases/download/v1.12.0/dyff_1.12.0_linux_amd64.tar.gz" /tmp/dyff.tgz \
  && tar xzf /tmp/dyff.tgz -C /tmp && mv /tmp/dyff "$BIN/dyff" && chmod +x "$BIN/dyff" \
  && ok "installed $(dyff version 2>/dev/null)" || bad "dyff"; fi

# ------------------------------------------------- 5. task-spooler 1.0.2 (ts)
step "task-spooler 1.0.2 (serialise jobs on one vCPU, GPL-2.0)"
if command -v ts >/dev/null 2>&1; then ok "present"
else dl "http://vicerveza.homeunix.net/~viric/soft/ts/ts-1.0.2.tar.gz" /tmp/ts.tgz \
  && tar xzf /tmp/ts.tgz -C /tmp && ( cd /tmp/ts-1.0.2 && make -s >/dev/null 2>&1 ) \
  && cp /tmp/ts-1.0.2/ts "$BIN/ts" && ok "installed (built with cc)" || bad "task-spooler"; fi

# ------------------------------------------------------------ 6. python tools
step "python tools (pip --user, pinned)"
pip_need(){
  pkg="$1"; want="$2"
  have=$(python3 -c "import importlib.metadata as m;print(m.version('$pkg'))" 2>/dev/null || echo none)
  if [ "$have" = "$want" ]; then ok "$pkg $want present"; return; fi
  python3 -m pip install --user -q --no-input "$pkg==$want" 2>/dev/null \
    && ok "$pkg installed $(python3 -c "import importlib.metadata as m;print(m.version('$pkg'))" 2>/dev/null)" \
    || bad "$pkg $want"
}
pip_need sqlite-utils 4.2.2
pip_need jc           1.26.3
pip_need polars       2.0.0
pip_need scrapy       2.19.0
pip_need csv-diff     1.2
pip_need markitdown   0.1.10

# ------------------------------------------------------- 7. Arabic OCR data
step "tesseract languages: ara (Apache-2.0, tessdata_fast)"
SYS_TD=$(ls -d /usr/share/tesseract-ocr/*/tessdata 2>/dev/null | head -1)
for f in eng.traineddata osd.traineddata; do
  [ -f "$TESSDATA/$f" ] || cp -n "$SYS_TD/$f" "$TESSDATA/" 2>/dev/null
done
if [ -f "$TESSDATA/ara.traineddata" ]; then ok "ara present"
else dl "https://github.com/tesseract-ocr/tessdata_fast/raw/main/ara.traineddata" "$TESSDATA/ara.traineddata" \
  && ok "installed ara.traineddata ($(stat -c%s "$TESSDATA/ara.traineddata") bytes)" || bad "ara.traineddata"; fi

# ------------------------------------------------------------------ 8. check
step "check"
CHECKS="dasel htmlq protoc qsv dyff ts sqlite-utils jc csv-diff scrapy markitdown"
for c in $CHECKS; do command -v "$c" >/dev/null 2>&1 && printf '   %-13s %s\n' "$c" "$(command -v $c)" || bad "$c not on PATH"; done
python3 - <<'PY'
import importlib.metadata as m
for p in ("sqlite-utils","jc","polars","scrapy","csv-diff","markitdown"):
    try: print(f"   {p:<13} {m.version(p)}")
    except Exception: print(f"   {p:<13} MISSING")
PY
tesseract --list-langs 2>/dev/null | tail -n +2 | tr '\n' ' ' | sed 's/^/   tesseract langs: /'; echo
printf '\n'
if [ "$FAILED" -eq 0 ]; then echo "BOOTSTRAP OK - every tool present"; exit 0
else echo "BOOTSTRAP INCOMPLETE - $FAILED failure(s) above"; exit 1; fi

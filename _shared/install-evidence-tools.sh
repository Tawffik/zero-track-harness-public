#!/usr/bin/env bash
# install-evidence-tools.sh - rebuild the evidence/analysis toolchain from zero.
#
#   bash install-evidence-tools.sh
#
# No root, no accounts, no trials, nothing that expires. Everything lands under
# $HOME/.local (bin/, opt/, share/, venvs/) so a wipe of the box costs one run
# of this file. Idempotent: already-installed tools are skipped, so it is also
# the repair path.
#
# Requires: bash, curl, tar, unzip, git, and the distro's python3/gcc (present
# on the stock Ubuntu 22.04 image). Needs ~1.5 GB free and outbound HTTPS.
#
# After it finishes:  bash verify-evidence-tools.sh
set -euo pipefail

PREFIX="${PREFIX:-$HOME/.local}"
BIN="$PREFIX/bin"; OPT="$PREFIX/opt"; SHARE="$PREFIX/share"; VENV="$PREFIX/venvs/evidence"
mkdir -p "$BIN" "$OPT" "$SHARE" "$PREFIX/venvs"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
export PATH="$BIN:$PATH"

say() { printf '\n== %s\n' "$*"; }
ver() { "$@" 2>&1 | head -3 || printf '  !! version check failed for %s\n' "$1"; }
gh() { # gh <repo> <tag> <asset> <outfile>
  curl -fsSL --retry 3 --retry-delay 2 -o "$4" \
    "https://github.com/$1/releases/download/$2/$3"
}

# --------------------------------------------------------------- 1. uv, python
if [ ! -x "$BIN/uv" ]; then
  say "uv 0.13.13 (python runner + tool installer)"
  gh astral-sh/uv 0.13.13 uv-x86_64-unknown-linux-gnu.tar.gz "$T/uv.tgz"
  mkdir -p "$OPT/uv"; tar -xzf "$T/uv.tgz" -C "$OPT/uv" --strip-components=1
  install -m755 "$OPT/uv/uv" "$OPT/uv/uvx" "$BIN/"
fi
say "CPython 3.12.16 (uv-managed, no root, no distro upgrade)"
uv python install 3.12

# ------------------------------------------------------- 2. static binaries
# Each block: download -> unpack -> install -> print version.
say "difftastic 0.72.0 (syntax-aware diff)"
if [ ! -x "$BIN/difft" ]; then
  gh Wilfred/difftastic 0.72.0 difft-0.72.0-x86_64-unknown-linux-gnu.tar.gz "$T/difft.tgz"
  tar -xzf "$T/difft.tgz" -C "$T" difft
  install -m755 "$T/difft" "$BIN/difft"
fi; ver "$BIN/difft" --version | head -1

say "jd 2.5.0 (JSON/YAML structural diff + patch)"
if [ ! -x "$BIN/jd" ]; then
  gh josephburnett/jd v2.5.0 jd-amd64-linux "$T/jd"
  install -m755 "$T/jd" "$BIN/jd"
fi; ver "$BIN/jd" --version

say "gron 0.7.1 (JSON -> greppable lines)"
if [ ! -x "$BIN/gron" ]; then
  gh tomnomnom/gron v0.7.1 gron-linux-amd64-0.7.1.tgz "$T/gron.tgz"
  tar -xzf "$T/gron.tgz" -C "$T" gron
  install -m755 "$T/gron" "$BIN/gron"
fi; ver "$BIN/gron" --version

say "dasel 3.11.2 (one selector for JSON/YAML/TOML/XML/CSV)"
if [ ! -x "$BIN/dasel" ]; then
  gh TomWright/dasel v3.11.2 dasel_linux_amd64 "$T/dasel"
  install -m755 "$T/dasel" "$BIN/dasel"
fi; ver "$BIN/dasel" version

say "yq 4.54.3 (YAML query)"
if [ ! -x "$BIN/yq" ]; then
  gh mikefarah/yq v4.54.3 yq_linux_amd64 "$T/yq"
  install -m755 "$T/yq" "$BIN/yq"
fi; ver "$BIN/yq" --version

say "htmlq 0.4.0 (CSS selectors over HTML)"
if [ ! -x "$BIN/htmlq" ]; then
  gh mgdm/htmlq v0.4.0 htmlq-x86_64-linux.tar.gz "$T/htmlq.tgz"
  tar -xzf "$T/htmlq.tgz" -C "$T" htmlq
  install -m755 "$T/htmlq" "$BIN/htmlq"
fi; ver "$BIN/htmlq" --version

say "duckdb 2.0.1 (SQL over JSON/CSV/Parquet/HAR)"
if [ ! -x "$BIN/duckdb" ]; then
  gh duckdb/duckdb v2.0.1 duckdb-cli-linux-amd64.tar.gz "$T/duckdb.tgz"
  tar -xzf "$T/duckdb.tgz" -C "$T" duckdb
  install -m755 "$T/duckdb" "$BIN/duckdb"
fi; ver "$BIN/duckdb" --version

say "lnav 0.14.1 (log navigator + SQL, static musl build)"
if [ ! -x "$BIN/lnav" ]; then
  gh tstack/lnav v0.14.1 lnav-0.14.1-linux-musl-x86_64.zip "$T/lnav.zip"
  unzip -q -o "$T/lnav.zip" -d "$T"
  install -m755 "$T/lnav-0.14.1/lnav" "$BIN/lnav"
fi; ver "$BIN/lnav" -V

say "ast-grep 0.51.3 (tree-sitter structural search/rewrite)"
if [ ! -x "$BIN/ast-grep" ]; then
  gh ast-grep/ast-grep 0.51.3 app-x86_64-unknown-linux-gnu.zip "$T/sg.zip"
  unzip -q -o "$T/sg.zip" -d "$T"
  install -m755 "$T/ast-grep" "$BIN/ast-grep"
  ln -sf ast-grep "$BIN/sg"
fi; ver "$BIN/ast-grep" --version

say "opengrep 2.1.0 (semgrep-compatible taint engine, LGPL fork)"
if [ ! -x "$BIN/opengrep" ]; then
  gh opengrep/opengrep v2.1.0 opengrep_linux_x86 "$T/opengrep"
  install -m755 "$T/opengrep" "$BIN/opengrep"
fi; ver "$BIN/opengrep" --version

say "gitleaks 8.30.1 (secret scanning, rule engine + entropy)"
if [ ! -x "$BIN/gitleaks" ]; then
  gh gitleaks/gitleaks v8.30.1 gitleaks_8.30.1_linux_x64.tar.gz "$T/gitleaks.tgz"
  tar -xzf "$T/gitleaks.tgz" -C "$T" gitleaks
  install -m755 "$T/gitleaks" "$BIN/gitleaks"
fi; ver "$BIN/gitleaks" version

say "trufflehog 3.100.1 (secret scanning with live verification)"
if [ ! -x "$BIN/trufflehog" ]; then
  gh trufflesecurity/trufflehog v3.100.1 trufflehog_3.100.1_linux_amd64.tar.gz "$T/th.tgz"
  tar -xzf "$T/th.tgz" -C "$T" trufflehog
  install -m755 "$T/trufflehog" "$BIN/trufflehog"
fi; ver "$BIN/trufflehog" --version

say "b3sum 1.8.9 (BLAKE3 hashing)"
if [ ! -x "$BIN/b3sum" ]; then
  gh BLAKE3-team/BLAKE3 1.8.9 b3sum_linux_x64_bin "$T/b3sum"
  install -m755 "$T/b3sum" "$BIN/b3sum"
fi; ver "$BIN/b3sum" --version

say "asciinema 3.2.1 (terminal session recording)"
if [ ! -x "$BIN/asciinema" ]; then
  gh asciinema/asciinema v3.2.1 asciinema-x86_64-unknown-linux-gnu "$T/asciinema"
  install -m755 "$T/asciinema" "$BIN/asciinema"
fi; ver "$BIN/asciinema" --version

say "agg 1.9.0 (asciinema -> GIF; musl build: the gnu one needs glibc 2.38)"
if [ ! -x "$BIN/agg" ]; then
  gh asciinema/agg v1.9.0 agg-x86_64-unknown-linux-musl "$T/agg"
  install -m755 "$T/agg" "$BIN/agg"
fi; ver "$BIN/agg" --version

say "ripgrep-all 0.10.10 (grep inside PDFs/office/archives)"
if [ ! -x "$BIN/rga" ]; then
  gh phiresky/ripgrep-all v0.10.10 ripgrep_all-v0.10.10-x86_64-unknown-linux-musl.tar.gz "$T/rga.tgz"
  tar -xzf "$T/rga.tgz" -C "$T"
  install -m755 "$T/ripgrep_all-v0.10.10-x86_64-unknown-linux-musl/rga" \
                 "$T/ripgrep_all-v0.10.10-x86_64-unknown-linux-musl/rga-preproc" "$BIN/"
fi; ver "$BIN/rga" --version

# --------------------------------------------- 3. Go tools (built from source)
export GOBIN="$BIN"
if [ ! -x "$BIN/jsluice" ]; then
  say "jsluice (URLs + secrets out of JS via tree-sitter)"
  go install github.com/BishopFox/jsluice/cmd/jsluice@latest
fi; ver "$BIN/jsluice" -h 2>&1 | head -2

if [ ! -x "$BIN/sourcemapper" ]; then
  say "sourcemapper (recover source tree from .map files)"
  go install github.com/denandz/sourcemapper@latest
fi; ver "$BIN/sourcemapper" -h 2>&1 | head -2

# -------------------------------------------------- 4. python venv (3.12)
say "python venv: bandit, detect-secrets, yara-python, diffoscope, ots, mitmproxy2swagger, rapidocr"
[ -x "$VENV/bin/python" ] || uv venv --python 3.12 "$VENV"
uv pip install --python "$VENV/bin/python" --no-cache \
  bandit==1.9.4 \
  detect-secrets==1.5.0 \
  yara-python==4.5.4 \
  diffoscope==341 \
  opentimestamps-client==0.8.0 \
  mitmproxy2swagger==0.15.0 \
  rapidocr-onnxruntime==1.4.4
for b in bandit detect-secrets diffoscope mitmproxy2swagger ots ots-git-gpg-wrapper rapidocr_onnxruntime; do
  ln -sf "$VENV/bin/$b" "$BIN/$b"
done
# yara-python is a library: also give the system python3 the module, so
# yara-scan.py works from a plain `#!/usr/bin/env python3` shebang
python3 -c 'import yara' 2>/dev/null || pip install --user -q yara-python==4.5.4
bandit --version | head -1
detect-secrets --version
diffoscope --version
ots --version
"$VENV/bin/mitmproxy2swagger" --help >/dev/null && echo "mitmproxy2swagger 0.15.0"
"$VENV/bin/rapidocr_onnxruntime" --help >/dev/null && echo "rapidocr-onnxruntime 1.4.4"
python3 -c 'import yara; print("yara-python", yara.__version__)'

# ------------------------------------------------------- 5. node tools
say "node: odiff, pixelmatch, webcrack (local prefix, no root)"
mkdir -p "$OPT/node"
if [ ! -x "$OPT/node/node_modules/.bin/odiff" ]; then
  npm install --prefix "$OPT/node" --no-audit --no-fund \
    odiff-bin@4.5.0 pixelmatch@8.0.0 webcrack@2.16.0
fi
for b in odiff pixelmatch webcrack; do ln -sf "$OPT/node/node_modules/.bin/$b" "$BIN/$b"; done
odiff --version | head -1
webcrack --version

# ------------------------------------------------ 6. tesseract best models
say "tessdata_best eng+osd (the stock eng model is the fast/legacy one)"
mkdir -p "$SHARE/tessdata"
for m in eng osd; do
  [ -s "$SHARE/tessdata/$m.traineddata" ] || \
    curl -fsSL --retry 3 -o "$SHARE/tessdata/$m.traineddata" \
      "https://raw.githubusercontent.com/tesseract-ocr/tessdata_best/main/$m.traineddata"
done
TESSDATA_PREFIX="$SHARE/tessdata" tesseract --list-langs

# ------------------------------------------------------ 7. our own scripts
say "helper scripts (corpus-index, yara-scan, tsa-stamp, verify-evidence-tools)"
here="$(cd "$(dirname "$0")" && pwd)"
for f in corpus-index.py yara-scan.py tsa-stamp.sh evidence-bundle.sh verify-evidence-tools.sh; do
  [ -f "$here/$f" ] && install -m755 "$here/$f" "$BIN/$f"
done

# ------------------------------------------------------------- 8. shell PATH
say "PATH"
if ! grep -qs 'HOME/.local/bin' "$HOME/.bashrc"; then
  printf '\nexport PATH="$HOME/.local/bin:$PATH"\nexport TESSDATA_PREFIX="$HOME/.local/share/tessdata"\n' >> "$HOME/.bashrc"
  echo "added ~/.local/bin and TESSDATA_PREFIX to ~/.bashrc"
else
  echo "~/.bashrc already exports ~/.local/bin"
fi

say "done"
echo "installed binaries: $(ls -1 "$BIN" | wc -l) in $BIN"
echo "next: bash $BIN/verify-evidence-tools.sh"

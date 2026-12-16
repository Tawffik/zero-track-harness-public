#!/usr/bin/env bash
# install-camofox.sh - install camofox-browser so it actually launches, in one command.
#
# Why this exists: the package's own install does not finish on a normal Linux box.
# Measured 2026-12-12 on the room host, four failures in a row:
#   1. `npm install` dies because the dev dependency `openclaw` demands Node >= 24.16
#      (the box runs 22.23.5). Fixed with --omit=dev --ignore-scripts.
#   2. `camoufox fetch` downloads the 1.31 GB engine but leaves the install broken:
#      properties.json missing, so launch fails with `UnknownProperty: addons`.
#   3. The shared libraries (libnspr4.so and the rest) are not extracted, so the
#      launcher dies with "XPCOMGlueLoad error".
#   4. The launcher loses its exec bit, so the first launch is EACCES.
# This script does the install, repairs 2-4 from the release zip, and then proves
# itself by printing the status code and the page title of a real page.
#
#   ./scripts/install-camofox.sh                      # smoke test against example.com
#   ./scripts/install-camofox.sh https://example.org/ # or against a URL of your choice
#
# Environment:
#   CAMOFOX_SRC          where the source is cloned      (default ~/camofox-browser)
#   CAMOUFOX_INSTALL_DIR where the engine is unpacked    (default ~/.cache/camoufox)
#
# Requires: git, node+npm, curl, unzip, python3.
set -euo pipefail

SMOKE_URL="${1:-https://example.com/}"
SRC="${CAMOFOX_SRC:-$HOME/camofox-browser}"
CACHE="${CAMOUFOX_INSTALL_DIR:-$HOME/.cache/camoufox}"
REPO="${CAMOFOX_REPO:-https://github.com/jo-inc/camofox-browser}"

say() { printf '\n== %s\n' "$*"; }
for c in git node npm curl unzip python3; do
  command -v "$c" >/dev/null || { echo "missing dependency: $c" >&2; exit 2; }
done
mkdir -p "$CACHE"

say "1/5 source"
if [ -d "$SRC/.git" ]; then
  git -C "$SRC" fetch --depth 1 origin >/dev/null 2>&1 || true
else
  git clone --depth 1 "$REPO" "$SRC"
fi
cd "$SRC"
echo "node $(node -v), npm $(npm -v)"

say "2/5 dependencies (dev deps skipped: openclaw needs Node >= 24.16)"
if [ ! -d node_modules/camoufox-js ]; then
  npm install --omit=dev --ignore-scripts --no-audit --no-fund
else
  echo "already installed"
fi

say "3/5 engine (1.31 GB on first run)"
export CAMOUFOX_INSTALL_DIR="$CACHE"
if [ ! -f "$CACHE/camoufox-bin" ]; then
  node node_modules/camoufox-js/dist/__main__.js fetch || true
else
  echo "engine already present"
fi

say "4/5 repair (the part the package leaves undone)"
need=0
[ -f "$CACHE/properties.json" ] || need=1
[ -f "$CACHE/libnspr4.so" ] || need=1
[ -x "$CACHE/camoufox-bin" ] || need=1
if [ "$need" = 1 ]; then
  ZIP="$(ls -t /tmp/camoufox-*/camoufox.zip 2>/dev/null | head -1 || true)"
  if [ -z "${ZIP:-}" ] || [ ! -s "${ZIP:-}" ]; then
    case "$(uname -m)" in
      x86_64) PAT=lin.x86_64 ;;
      aarch64|arm64) PAT=lin.arm64 ;;
      *) echo "unsupported arch $(uname -m)" >&2; exit 3 ;;
    esac
    URL="$(curl -sS -m 60 https://api.github.com/repos/daijro/camoufox/releases/latest \
      | python3 -c "import json,sys;d=json.load(sys.stdin);print([a['browser_download_url'] for a in d['assets'] if '$PAT' in a['name']][0])")"
    echo "downloading $URL"
    ZIP="$CACHE/engine.zip"
    curl -L --retry 3 --retry-delay 2 -o "$ZIP" "$URL"
  fi
  echo "extracting $(basename "$ZIP") into $CACHE"
  unzip -o -q "$ZIP" -d "$CACHE"
else
  echo "nothing to repair"
fi
chmod +x "$CACHE/camoufox-bin" "$CACHE/camoufox" 2>/dev/null || true
# The release zip carries properties.json but not version.json - only the fetch writes that,
# and the fetch is what gets killed mid-download. Derive it from application.ini instead.
if [ ! -f "$CACHE/version.json" ]; then
  INI="$CACHE/application.ini"
  if [ -f "$INI" ]; then
    FULL="$(sed -n 's/^Version=//p' "$INI" | head -1)"          # e.g. 159.0-beta.43
    VERSION="${FULL%%-*}"                                          # 159.0
    RELEASE="${FULL#*-}"                                           # beta.43
    printf '{"version":"%s","release":"%s"}' "$VERSION" "$RELEASE" > "$CACHE/version.json"
    echo "version.json written from application.ini: $VERSION / $RELEASE"
  else
    echo "application.ini missing - cannot derive version.json" >&2; exit 4
  fi
fi
[ -f "$CACHE/properties.json" ] || { echo "properties.json still missing" >&2; exit 4; }
[ -f "$CACHE/libnspr4.so" ] || { echo "libnspr4.so still missing" >&2; exit 4; }

say "5/5 smoke test against $SMOKE_URL"
export SMOKE_URL CAMOUFOX_INSTALL_DIR="$CACHE"
node --input-type=module -e "
import { Camoufox } from '$SRC/node_modules/camoufox-js/dist/index.js';
const b = await Camoufox({ headless: true });
const p = await b.newPage();
const r = await p.goto(process.env.SMOKE_URL, { waitUntil: 'domcontentloaded', timeout: 45000 });
const out = {
  url: process.env.SMOKE_URL,
  status: r ? r.status() : null,
  title: (await p.title()).slice(0, 80),
  webdriver: await p.evaluate(() => navigator.webdriver),
  ua: (await p.evaluate(() => navigator.userAgent)).slice(0, 60),
};
console.log(JSON.stringify(out, null, 1));
await b.close();
if (!out.status || out.status >= 400) { console.error('smoke test failed: status ' + out.status); process.exit(5); }
"
say "done - camofox launches and returned the page above"

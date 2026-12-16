#!/usr/bin/env bash
# bootstrap-media.sh - rebuild the whole media toolchain from nothing.
# Box: 1 vCPU, 2 GB RAM, no GPU, no root. Everything lands in ~/media-toolchain.
# Measured cold rebuild on this box: ~3 min (network bound). Idempotent: re-running skips finished steps.
set -euo pipefail
ROOT="${HOME}/media-toolchain"
MAMBA_ENV="${ROOT}/manim"
BLENDER_VER="4.5.17"
say(){ printf '\n== %s\n' "$*"; }

mkdir -p "${ROOT}"/{bin,fonts,work,proof,dl,models} "${HOME}/.fonts"

say "0. base check (ffmpeg, python, magick, sox ship with the image)"
command -v ffmpeg >/dev/null || { echo "ffmpeg missing from image, stop"; exit 1; }
ffmpeg -hide_banner -version | head -1
python3 --version; magick -version | head -1; sox --version

say "1. python venv + editing/ASR packages (~24 s)"
if [ ! -x "${ROOT}/venv/bin/python" ]; then python3 -m venv "${ROOT}/venv"; fi
"${ROOT}/venv/bin/pip" install -q --upgrade pip setuptools wheel
"${ROOT}/venv/bin/pip" install -q \
  "moviepy==2.2.1" "pysubs2==1.8.1" "faster-whisper==1.2.1" "scenedetect==0.7.4" \
  "arabic-reshaper==3.0.0" "python-bidi==0.6.6"

say "2. fonts (SIL OFL 1.1, from google/fonts)"
G="https://raw.githubusercontent.com/google/fonts/main/ofl"
declare -A F=(
 ["Inter%5Bopsz,wght%5D.ttf"]="$G/inter/Inter%5Bopsz,wght%5D.ttf"
 ["JetBrainsMono%5Bwght%5D.ttf"]="$G/jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf"
 ["NotoNaskhArabic%5Bwght%5D.ttf"]="$G/notonaskharabic/NotoNaskhArabic%5Bwght%5D.ttf"
 ["Cairo%5Bslnt,wght%5D.ttf"]="$G/cairo/Cairo%5Bslnt,wght%5D.ttf"
 ["Amiri-Regular.ttf"]="$G/amiri/Amiri-Regular.ttf"
 ["Amiri-Bold.ttf"]="$G/amiri/Amiri-Bold.ttf"
 ["BebasNeue-Regular.ttf"]="$G/bebasneue/BebasNeue-Regular.ttf"
 ["Anton-Regular.ttf"]="$G/anton/Anton-Regular.ttf"
 ["Oswald%5Bwght%5D.ttf"]="$G/oswald/Oswald%5Bwght%5D.ttf"
)
for name in "${!F[@]}"; do
  out="${ROOT}/fonts/$(python3 -c "import urllib.parse,sys;print(urllib.parse.unquote(sys.argv[1]))" "$name")"
  [ -s "$out" ] || curl -sSL --retry 2 -o "$out" "${F[$name]}"
done
cp -f "${ROOT}"/fonts/*.ttf "${HOME}/.fonts/"; fc-cache -f "${HOME}/.fonts" >/dev/null

say "3. Manim CE 0.22.1 via micromamba (~46 s). pip cannot build it here: manimpango needs pangocairo headers and we have no root."
if [ ! -x "${ROOT}/dl/bin/micromamba" ]; then
  mkdir -p "${ROOT}/dl" && ( cd "${ROOT}/dl" \
    && curl -sSL https://micro.mamba.pm/api/micromamba/linux-64/latest -o mm.tar.bz2 \
    && tar -xjf mm.tar.bz2 bin/micromamba )
fi
export MAMBA_ROOT_PREFIX="${ROOT}/mamba"
[ -d "${MAMBA_ENV}" ] || "${ROOT}/dl/bin/micromamba" create -y -q -p "${MAMBA_ENV}" -c conda-forge "manim=0.22.1"

say "4. Blender ${BLENDER_VER} LTS (~360 MB download, 16 s extract)"
if [ ! -x "${ROOT}/blender/blender" ]; then
  ( cd "${ROOT}/dl" \
    && curl -sSL -o blender.tar.xz "https://download.blender.org/release/Blender${BLENDER_VER%.*}/blender-${BLENDER_VER}-linux-x64.tar.xz" \
    && tar -xf blender.tar.xz \
    && mv "blender-${BLENDER_VER}-linux-x64" "${ROOT}/blender" )
fi

say "5. PATH shim"
# wrappers, not symlinks: a symlinked venv python loses its site-packages
printf '#!/bin/sh\nexec "%s/bin/manim" "$@"\n' "${MAMBA_ENV}"   > "${ROOT}/bin/manim"
printf '#!/bin/sh\nexec "%s/blender" "$@"\n'   "${ROOT}"        > "${ROOT}/bin/blender"
printf '#!/bin/sh\nexec "%s/venv/bin/python" "$@"\n' "${ROOT}"  > "${ROOT}/bin/mpy"
printf '#!/bin/sh\nexec "%s/venv/bin/scenedetect" "$@"\n' "${ROOT}" > "${ROOT}/bin/scenedetect"
chmod +x "${ROOT}"/bin/{manim,blender,mpy,scenedetect}
cat > "${ROOT}/env.sh" <<'ENV'
export PATH="$HOME/media-toolchain/bin:$PATH"   # keep system ffmpeg 8.1.3 first: manim/bin also ships an ffmpeg 9.1
export HF_HOME="$HOME/media-toolchain/models"
ENV
for rc in "${HOME}/.bashrc" "${HOME}/.profile"; do
  grep -q 'media-toolchain/env.sh' "$rc" 2>/dev/null || \
    printf '\n# media toolchain\n[ -f "$HOME/media-toolchain/env.sh" ] && . "$HOME/media-toolchain/env.sh"\n' >> "$rc"
done

say "6. verify"
ffmpeg -hide_banner -version | head -1
magick -version | head -1
sox --version
"${ROOT}/venv/bin/python" -c "import moviepy,pysubs2,faster_whisper,scenedetect;print('python stack ok')"
"${ROOT}/bin/manim" --version 2>&1 | grep -i manim
"${ROOT}/blender/blender" --version | head -1
fc-list | grep -c -E 'Inter|Noto Naskh|Amiri|Cairo|Anton|Bebas|Oswald|JetBrains' | sed 's/^/fonts registered: /'
echo; echo "done. source ${ROOT}/env.sh"

#!/usr/bin/env bash
# install-ai.sh - rebuild the whole AI tool lane on a fresh box, top to bottom.
# Idempotent: re-running skips anything already present. No sudo, no accounts,
# no card. Tested on Ubuntu 22.04, 1 vCPU, ~2 GB RAM, no GPU.
#
#   bash install-ai.sh            # install everything
#   AI=/some/root bash install-ai.sh
#
set -euo pipefail
AI="${AI:-/home/sandbox/ai}"
LLAMA_BUILD="b13023"          # llama.cpp release tag (binary tarball)
WHISPER_TAG="v1.9.6"          # whisper.cpp source tag
mkdir -p "$AI"/{bin,models,src,tessdata,data,logs,tools,testdata}
export PATH="$AI/bin:$AI/npm-global/bin:$HOME/.local/bin:$PATH"
export LD_LIBRARY_PATH="$AI/bin:${LD_LIBRARY_PATH:-}"   # whisper loads its own libs through $AI/bin/whisper

say() { printf '\n== %s\n' "$*"; }

# ---------------------------------------------------------------- llama.cpp ---
# Prebuilt ubuntu-x64 tarball: no compile, ships AVX512 kernels in libggml-cpu-*.so
if [ ! -x "$AI/bin/llama-cli" ]; then
  say "llama.cpp $LLAMA_BUILD"
  curl -sSL -o "$AI/bin/llama-$LLAMA_BUILD-bin-ubuntu-x64.tar.gz" \
    "https://github.com/ggml-org/llama.cpp/releases/download/$LLAMA_BUILD/llama-$LLAMA_BUILD-bin-ubuntu-x64.tar.gz"
  mkdir -p "$AI/bin/.unpack" && tar xzf "$AI/bin/llama-$LLAMA_BUILD-bin-ubuntu-x64.tar.gz" -C "$AI/bin/.unpack"
  cp -a "$AI/bin/.unpack/llama-$LLAMA_BUILD/." "$AI/bin/" && rm -rf "$AI/bin/.unpack"
fi

# ------------------------------------------------------------------- models ---
hf() { # hf <repo> <file> <dest>
  [ -s "$3" ] || curl -sSL -o "$3" "https://huggingface.co/$1/resolve/main/$2"
}
say "models"
hf unsloth/Qwen3-0.6B-GGUF Qwen3-0.6B-Q4_K_M.gguf "$AI/models/Qwen3-0.6B-Q4_K_M.gguf"          # 397 MB, text
hf ggerganov/whisper.cpp ggml-tiny-q5_1.bin "$AI/models/ggml-tiny-q5_1.bin"                        #  32 MB
hf ggerganov/whisper.cpp ggml-base-q5_1.bin "$AI/models/ggml-base-q5_1.bin"                        #  60 MB
hf ggerganov/whisper.cpp ggml-small-q5_1.bin "$AI/models/ggml-small-q5_1.bin"                      # 181 MB
hf ggerganov/whisper.cpp ggml-large-v3-turbo-q5_0.bin "$AI/models/ggml-large-v3-turbo-q5_0.bin"    # 574 MB
hf ggml-org/SmolVLM-256M-Instruct-GGUF SmolVLM-256M-Instruct-Q8_0.gguf "$AI/models/SmolVLM-256M-Instruct-Q8_0.gguf"
hf ggml-org/SmolVLM-256M-Instruct-GGUF mmproj-SmolVLM-256M-Instruct-Q8_0.gguf "$AI/models/mmproj-SmolVLM-256M-Instruct-Q8_0.gguf"

# --------------------------------------------------------------- whisper.cpp ---
# GGML_NATIVE=ON is not optional: the default build is generic and ~8x slower.
if [ ! -x "$AI/src/whisper.cpp/build/bin/whisper-cli" ]; then
  say "whisper.cpp $WHISPER_TAG (GGML_NATIVE=ON)"
  [ -d "$AI/src/whisper.cpp/.git" ] || git clone -q --depth 1 --branch "$WHISPER_TAG" \
    https://github.com/ggml-org/whisper.cpp "$AI/src/whisper.cpp"
  cmake -S "$AI/src/whisper.cpp" -B "$AI/src/whisper.cpp/build" \
    -DCMAKE_BUILD_TYPE=Release -DGGML_NATIVE=ON -DWHISPER_BUILD_TESTS=OFF > "$AI/logs/whisper-cmake.log" 2>&1
  make -C "$AI/src/whisper.cpp/build" whisper-cli -j"$(nproc)" > "$AI/logs/whisper-make.log" 2>&1
fi

# whisper-cli and llama-cli both ship libggml/libllama. Whichever directory comes
# first on LD_LIBRARY_PATH wins and the other binary crashes. Call whisper through
# this wrapper, never with both directories on the path.
cat > "$AI/bin/whisper" <<EOS
#!/usr/bin/env bash
export LD_LIBRARY_PATH="$AI/src/whisper.cpp/build/bin"
exec "$AI/src/whisper.cpp/build/bin/whisper-cli" "\$@"
EOS
chmod +x "$AI/bin/whisper"

# ------------------------------------------------------------------ tessdata ---
say "tesseract traineddata (ara fast + best)"
[ -s "$AI/tessdata/ara.traineddata" ] || curl -sSL -o "$AI/tessdata/ara.traineddata" \
  https://github.com/tesseract-ocr/tessdata_fast/raw/main/ara.traineddata
[ -s "$AI/tessdata/ara-best.traineddata" ] || curl -sSL -o "$AI/tessdata/ara-best.traineddata" \
  https://github.com/tesseract-ocr/tessdata_best/raw/main/ara.traineddata
for d in /usr/share/tesseract-ocr/*/tessdata; do
  [ -s "$AI/tessdata/eng.traineddata" ] || cp "$d/eng.traineddata" "$AI/tessdata/" 2>/dev/null || true
done

# ------------------------------------------------------------------- python ---
say "python packages"
python3 -m pip install --user -q --upgrade model2vec sqlite-vec fastembed scikit-learn

# --------------------------------------------------------------------- node ---
if [ ! -x "$AI/npm-global/bin/promptfoo" ]; then
  say "promptfoo"
  npm config set prefix "$AI/npm-global"
  npm install -g --silent promptfoo
fi

# -------------------------------------------------------------------- verify ---
say "versions"
"$AI/bin/llama-cli" --version | head -2
"$AI/bin/whisper" --help 2>&1 | head -1 || true
tesseract --version | head -1
TESSDATA_PREFIX="$AI/tessdata" tesseract --list-langs 2>/dev/null | tail -n +2 | tr '\n' ' '; echo
python3 - <<'PY'
import fastembed, model2vec, sqlite_vec, sklearn, onnxruntime
print("fastembed", fastembed.__version__, "| model2vec", model2vec.__version__,
      "| onnxruntime", onnxruntime.__version__, "| sklearn", sklearn.__version__)
PY
"$AI/npm-global/bin/promptfoo" --version
say "done: binaries in $AI/bin, models in $AI/models, index at $AI/data/idx.db"

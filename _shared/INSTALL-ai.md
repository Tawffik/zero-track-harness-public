# INSTALL-ai.md

AI and language models as working tools on our own box. What is installed, what it is proven to do,
what it costs to run, and how to rebuild it from nothing.

Measured on the sandbox we actually have: **1 vCPU (Xeon 8375C, AVX-512), ~1.9 GB RAM, no GPU,
497 GB disk**, Ubuntu 22.04, Python 3.10.12, Node 22.23.5, gcc/cmake present, no sudo.
Everything here is user-level: no root, no accounts, no card, no expiring trials.
Install root: `/home/sandbox/ai`. Rebuild: `bash /home/sandbox/ai/install-ai.sh` (idempotent; measured
2.5 minutes from an empty directory: 1.6 GB of downloads plus one 80 s compile).

---

## The rules

These are measured results. Treat them as defaults, not options.

**R1. Arabic speech to text means `large-v3-turbo`, or it is wrong.**
On real Egyptian-Arabic clips with human transcripts, word error rate was tiny 1.00, base 0.81,
small 0.44 over five clips, and large-v3-turbo q5 0.23 on the two clips small handled worst (0.43 and
0.38 there). tiny and base are not "cheap but rough": they produce text that reads like Arabic and
means something else. Anything cheaper than large-v3-turbo is a wrong answer, not a trade.
The cost is **about 2.5x realtime**: 75 s of compute for a 30 s window, so a 1-minute clip is ~2.5
minutes and a 10-minute recording is ~25 minutes. Whisper pads every input to a 30 s window, so a 7 s
clip costs the same as a 30 s one. Do not start a long recording on this box without deciding it is
worth the wait, and prefer the free Groq endpoint (below) for anything over a few minutes.

**R2. Build every ggml project with `-DGGML_NATIVE=ON`.**
whisper.cpp's default build is a generic binary. On this box it ran 8x slower: 45 s for one clip
instead of 2.5 s, with no AVX2 and no AVX-512 kernels. That looks exactly like "the box is too small"
and is not. `cmake -DGGML_NATIVE=ON` is in `install-ai.sh`; if a future build feels impossibly slow,
check that flag before blaming the hardware.

**R3. Bulk triage is not a language-model job at this size.**
TF-IDF + LinearSVC on 90 real emails: 0.93 accuracy held-out (0.96 on "needs a human" vs "file away"),
trained in under a second, tens of thousands of emails per second. The local 0.6B model on the same 30
held-out emails: 0.23 accuracy, 3.1 s per email, and it answered "bounty" for 28 of 30. Use the
classifier for volume; use the LLM only where a classifier has no labels and the volume is small.

**R4. There is no usable local vision model here.**
SmolVLM-256M is the largest vision model that fits. At 768 px it took 17 s to answer "this is a page
from a book". At full page resolution the image encoder alone needed 63 chunks at 3.2 s each (~200 s)
and did not finish. For screenshots and diagrams: OCR first (tesseract reads Arabic pages in 6 s),
then a hosted vision model for anything that needs understanding rather than text.

**R5. Check the answer, do not believe it.**
promptfoo runs a fixed suite against the local model and reports pass/fail per case. On a 5-case
triage suite the 0.6B model passed 2. Every model change, prompt change or quantisation change gets a
re-run. `--json-schema` makes the output parseable; it does not make it correct.

**R6. Two environment traps, both hit while building this.**
Port 8080 on this box is already taken by the sandbox's own service (`agent-exec-server`), so
llama-server silently fails to bind. Use 18080.
llama-server refuses any client that sends browser-style headers (`sec-fetch-*`, `Origin`) with
`403 browser requests are not allowed`, and it needs `--api-key` set. `tools/llmproxy.py` strips those
headers; point promptfoo or any browser-shaped client at the proxy port.

**R7. Never put llama.cpp and whisper.cpp on the same `LD_LIBRARY_PATH`.**
Both ship `libggml`/`libllama`. Whichever directory is first wins and the other binary dies with a
segfault that looks like a corrupt model. Call whisper through `bin/whisper`, which pins its own
library path. This is the most confusing failure in the whole stack.

---

## The tools

| Capability | Tool | Install | Version | Proof (measured on our work) | Licence | Free limit |
|---|---|---|---|---|---|---|
| Local text LLM, OpenAI-compatible server | llama.cpp (`llama-cli`, `llama-server`) + Qwen3-0.6B Q4_K_M | `curl -sSL -o llama.tgz https://github.com/ggml-org/llama.cpp/releases/download/b13023/llama-b13023-bin-ubuntu-x64.tar.gz && tar xzf llama.tgz && cp -a llama-b13023/. $AI/bin/` ; model: `curl -sSL -o $AI/models/Qwen3-0.6B-Q4_K_M.gguf https://huggingface.co/unsloth/Qwen3-0.6B-GGUF/resolve/main/Qwen3-0.6B-Q4_K_M.gguf` | b13023 (reports 1.1.1-dev, commit 7258196bf); model 397 MB | 20 tok/s generation, 103 tok/s prompt on 2 threads; real bug title classified correctly in 1.7 s; JSON-schema-constrained triage returned `{"label":"xss","severity":"high"}` in 2.6 s | MIT (llama.cpp), Apache-2.0 (Qwen3) | none needed, runs offline |
| Speech to text, Egyptian Arabic | whisper.cpp + `ggml-large-v3-turbo-q5_0` | `git clone -q --depth 1 --branch v1.9.6 https://github.com/ggml-org/whisper.cpp $AI/src/whisper.cpp && cmake -S $AI/src/whisper.cpp -B $AI/src/whisper.cpp/build -DCMAKE_BUILD_TYPE=Release -DGGML_NATIVE=ON && make -C $AI/src/whisper.cpp/build whisper-cli -j1` ; model: `curl -sSL -o $AI/models/ggml-large-v3-turbo-q5_0.bin https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo-q5_0.bin` ; run it as `$AI/bin/whisper` (see R7) | v1.9.6 (tested build: master at 1978877, reports 1.9.6); model 574 MB | WER 0.23 / CER 0.10 on 2 real Egyptian clips; 74 s per clip. Same two clips with `small`: 0.40 | MIT | offline; or free Groq tier, 28,800 audio-seconds/day |
| Speech to text, other/cheap | whisper.cpp + `ggml-small-q5_1` | `curl -sSL -o $AI/models/ggml-small-q5_1.bin https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small-q5_1.bin` | v1.9.6; model 181 MB | WER 0.443 / CER 0.178 over 5 Egyptian clips, 18 s per clip. Fine for clean MSA or English, not for dialect | MIT | offline |
| Embeddings + semantic search over code and reports | fastembed + `minishlab/potion-multilingual-128M`, stored in `sqlite-vec` | `pip3 install --user model2vec sqlite-vec fastembed` (model downloads on first use) | fastembed 0.9.1, onnxruntime 1.23.2, sqlite-vec 0.1.9, 256-dim | 988 chunks from our repos and docs indexed in 2.1 s (2 ms/chunk). 3 of 3 queries returned the right file first; an Arabic query ("فحص الأسرار المسربة قبل النشر") returned our own Arabic checklist | MIT (model, model2vec), MIT/Apache-2.0 (sqlite-vec), Apache-2.0 (fastembed) | offline |
| Embeddings, higher quality | fastembed + `paraphrase-multilingual-MiniLM-L12-v2` | same install, `--model sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | 384-dim | 988 chunks in 88 s (89 ms/chunk); sharper top-1 on ambiguous queries, so use it to re-rank the top 50 from the fast model | Apache-2.0 | offline |
| Vector store | sqlite-vec | included above | 0.1.9 | 988 vectors, 5.3 MB index file, exact KNN over the whole index in milliseconds | MIT / Apache-2.0 | offline |
| OCR, Arabic and English | tesseract + `ara` / `ara-best` traineddata | `curl -sSL -o $AI/tessdata/ara.traineddata https://github.com/tesseract-ocr/tessdata_fast/raw/main/ara.traineddata` (and `tessdata_best` for `ara-best.traineddata`); `export TESSDATA_PREFIX=$AI/tessdata` | 4.1.1; ara 1.4 MB, ara-best 12.6 MB | Real scanned Arabic book page (2338x3301): 6.3 s with `ara`, 11.7 s with `ara-best`, ~4,160 characters of readable Arabic | Apache-2.0 | offline |
| Document understanding | poppler `pdftotext` (already installed) + markitdown | `pip3 install --user markitdown` | markitdown 0.1.10, poppler as packaged | 15-page arXiv PDF: `pdftotext` 40k chars in 0.026 s with correct spacing; markitdown 3.1 s and loses inter-word spaces. Use pdftotext for PDFs, markitdown for docx/xlsx/pptx/html | MIT (markitdown), GPL-2.0 (poppler) | offline |
| Classification and triage at volume | scikit-learn TF-IDF + LinearSVC | `pip3 install --user scikit-learn` | 1.7.2 | 90 real emails, 5 classes: 0.93 held-out accuracy, macro-F1 0.93; binary "needs a human": 0.956, missed 3 of 19. Train + score under 1 s | BSD-3-Clause | offline |
| Evaluation harness | promptfoo | `npm config set prefix $AI/npm-global && npm install -g promptfoo` | 0.127.0 | 5-case triage suite against the local model: 2 pass, 3 fail, per-case diffs; reruns in ~15 s | MIT | offline |
| Constrained output (prompting you can check) | llama.cpp `--json-schema` | included in llama.cpp | b13023 | Triage prompt forced into a 2-field schema: valid JSON every time, 2.6 s per call | MIT | offline |
| Vision (weak, last resort) | llama.cpp `llama-mtmd-cli` + SmolVLM-256M-Instruct Q8 + mmproj | `curl -sSL -o $AI/models/SmolVLM-256M-Instruct-Q8_0.gguf https://huggingface.co/ggml-org/SmolVLM-256M-Instruct-GGUF/resolve/main/SmolVLM-256M-Instruct-Q8_0.gguf` (plus the matching `mmproj-...` file) | 175 MB + 104 MB | 17 s for one sentence about a page image at 768 px; unusable at full resolution. Captions, not reading | Apache-2.0 | offline |
| Orchestration glue | `tools/llmproxy.py` (30 lines, stdlib) | included | - | Makes promptfoo and other browser-shaped clients work against llama-server, which otherwise 403s | ours | offline |

Everything above is offline after install. Nothing phones home, nothing expires, nothing needs an account.

---

## The proofs, in full

All commands assume `export LD_LIBRARY_PATH=/home/sandbox/ai/bin` (whisper is always called through
`./bin/whisper`, see R7)
and `cd /home/sandbox/ai`.

**Text model.** `./bin/llama-cli -m models/Qwen3-0.6B-Q4_K_M.gguf -t 2 -c 1024 -n 96 --no-warmup -st -p "..."`
gave `XSS` for a stored-XSS bug title, `[Prompt: 102.6 t/s | Generation: 19.8 t/s]`, 1.7 s wall.
Same model through `llama-server` on port 18080 answers `/v1/chat/completions` normally.

**Egyptian Arabic STT.** Five clips with human transcripts pulled from the public dataset
`Marwan101/egyptian-arabic-asr-stt` by `tools/fetch_ea.py` (no account, no token), scored by
`tools/wer.py` (Arabic-normalised: diacritics stripped, alef/ya/ta-marbuta folded).

| Model | Size | Wall per clip | WER | CER |
|---|---|---|---|---|
| tiny q5_1 | 32 MB | 4.4 s | 1.00 | 0.55 |
| base q5_1 | 60 MB | 6.2 s | 0.81 | 0.32 |
| small q5_1 | 181 MB | 18 s | 0.443 | 0.178 |
| large-v3-turbo q5_0 | 574 MB | 74 s | 0.229 | 0.096 |

The turbo figure is on the two clips small handled worst (0.43 and 0.38 there); it is a sanity check
on 5 clips, not a benchmark. What it shows is the shape of the curve: below `small` the output is
confidently wrong, and only turbo is worth transcribing anything a human will read.
Reference vs turbo on one clip:
`والله هي الموضوع مش كليب خلي بالك ولا أغنيه الموضوع هو مشروع مشروع أنا قولت أعمله يعني اللي أنا أقدر عليه`
→ `والله هي الموضوع مش كليب خلي بالك ولا أغنية الموضوع هو مشروع أنا قلت عمله يعني لا أنا أقدر عليه`.

**Embeddings and retrieval.** `tools/index.py` walks the corpus, chunks by 40 lines with 8 lines of
overlap, embeds with ONNX on CPU, stores into a `vec0` table. `tools/search.py` queries it.
Index of our two public repos plus the platform docs (988 chunks): 2.1 s with potion, 88 s with MiniLM.
Queries that returned the right chunk first: "where do we scan for leaked secrets before deploy" →
`predeploy-security-checks/README.md`; "how do I pay a checkout with Link" → `payments/SKILL.md`;
"booking a table at a restaurant with a deposit" → `restaurant-booking/SKILL.md`; and the Arabic query
above → the Arabic pre-deploy checklist. Private repos were not reachable from this sandbox
(no GitHub credentials here), so the corpus is our public repos plus platform docs; pointing it at a
private clone is one argument.

**OCR.** `TESSDATA_PREFIX=$AI/tessdata tesseract testdata/ocr/ar_page.jpg out -l ara --psm 3` on a real
scanned Arabic book page from archive.org: 6.3 s, 4,165 characters, readable. `ara-best` takes 11.7 s
and produced almost the same length (4,142 chars); use `ara` for volume and `ara-best` when the page is
going to a human.

**Document understanding.** `pdftotext` on a 15-page arXiv paper: 0.026 s, 40k characters, correct
spacing. `markitdown` on the same file: 3.1 s, 40,174 characters, but words run together
("Providedproperattributionisprovided"). pdftotext first for PDFs; markitdown for Office formats and
HTML where poppler has nothing to say.

**Triage.** `tools/triage.py` on 90 real emails from our own mail store, hand-labelled into bounty /
security_code / marketing / report / ci. Held-out 30: accuracy 0.933, macro-F1 0.926. 4-fold CV over
all 90: macro-F1 0.887. Binary "needs a human today" (ci + report): accuracy 0.956, confusion
`[[70,1],[3,16]]` — three real action emails were missed, which is the number to watch.
`tools/llm_triage.py` ran the same 30 held-out emails through Qwen3-0.6B zero-shot: accuracy 0.233,
binary 0.767, 3.1 s per email, 28 of 30 predicted "bounty". The classifier wins on every axis.

**Evaluation.** `evals/pfconfig.yaml` with `promptfoo eval -c evals/pfconfig.yaml`: 5 cases, 2 pass,
3 fail, each with the model's actual answer next to the assertion. This is the tool that makes an
answer checkable rather than believable.

**Constrained output.** `./bin/llama-cli ... -j '{"type":"object","properties":{"label":{"enum":[...]},"severity":{...}}}'`
returned parseable JSON on every call. Grammar-constrained decoding is what turns a chatty model into
something a program can consume.

---

## Hosted options (API, not an install)

These are the places where a job is bigger than the box. All are free-tier only, no card. Numbers
below are from each provider's own docs on 6 December 2026; they move, so re-read the page before
relying on a limit.

| What it is for | Service | Free limit | Cost after the free limit | Source |
|---|---|---|---|---|
| Egyptian Arabic STT at 30x the speed of this box | Groq, `whisper-large-v3-turbo` | 20 requests/min, 2,000 requests/day, 7,200 audio-seconds/hour, 28,800 audio-seconds/day (8 hours of audio) | pay per audio-second | https://console.groq.com/docs/rate-limits |
| Fast text models | Groq, `openai/gpt-oss-120b` | 30 req/min, 1,000 req/day, 8K tokens/min, 200K tokens/day | pay per token | https://console.groq.com/docs/rate-limits |
| Vision on screenshots and diagrams | Google AI Studio (Gemini API), Flash-class models | free of charge on the Free tier; top-tier models are not available on it; free-tier traffic may be used to improve their products | per-token once billing is linked | https://ai.google.dev/gemini-api/docs/pricing |
| Embeddings and small models at the edge | Cloudflare Workers AI | 10,000 Neurons/day (~2M input tokens on llama-3.1-8b) | $0.011 per 1,000 Neurons | https://developers.cloudflare.com/workers-ai/platform/pricing/ |
| Occasional access to big models | OpenRouter `:free` models | 20 req/min; 50 req/day with under 10 credits ever purchased, 1,000 req/day once 10 credits have been bought | pass-through pricing | https://openrouter.ai/docs/api-reference/limits |
| Hosted inference, general | Hugging Face Inference Providers | **no monthly credits for free accounts** (PRO/Team only) | pay as you go | https://huggingface.co/docs/inference-providers/pricing |

Two notes. Groq's free `whisper-large-v3-turbo` is the same model that scored 0.23 WER locally, so the
quality rule holds and only the 2.5x realtime cost goes away; that is the right answer for a long
recording. Hugging Face no longer gives free accounts inference credits, so it is not a free option
despite being the obvious guess.

---

## What I could not do, and why

- **A local vision model worth using.** Nothing above ~2B parameters fits in 1.9 GB, and even the 256M
  model spends 3.2 s per image chunk on this CPU. Screenshots go to OCR, then to a hosted model.
- **A local model that can be trusted with judgement.** 0.6B is the ceiling here (a 1.5B Q4 is 1.1 GB
  and would leave no room for context). It classifies badly, follows short instructions adequately, and
  is fine for extraction into a schema. It is not a substitute for the hosted models we already use.
- **Egyptian-Arabic STT fast enough for long audio.** Correct, but 2.5x realtime. No dialect-tuned
  whisper that runs on CPU was tested beyond stock whisper; the honest fix is Groq's free endpoint.
- **Indexing our private repos.** This sandbox has no GitHub credentials, so the corpus was our two
  public repos plus platform docs. The indexer takes any directory; point it at a clone.
- **A fresh-box test of `install-ai.sh`.** Run end to end into an empty root (`AI=/tmp/ai-test`) and
  it produced working binaries, models, tessdata, python packages and promptfoo in 2.5 minutes; llama,
  whisper (through `bin/whisper`) and tesseract were then run from that fresh root. The one thing not
  exercised is a machine with no compilers or a different distro.
- **Anything that needed an account, a card or a trial.** Not installed, not recommended.

---

## Rebuild from scratch

```bash
# 1. layout + path
mkdir -p /home/sandbox/ai/{bin,models,src,tessdata,data,logs,tools,testdata}
export PATH=/home/sandbox/ai/bin:/home/sandbox/ai/npm-global/bin:$HOME/.local/bin:$PATH
export LD_LIBRARY_PATH=/home/sandbox/ai/bin   # NOT the whisper build dir as well: see R7

# 2. everything, in order (downloads, compile, python, node, verify)
bash /home/sandbox/ai/install-ai.sh

# 3. sanity checks that the install is real, not just present
./bin/llama-cli --version
./bin/llama-cli -m models/Qwen3-0.6B-Q4_K_M.gguf -t 2 -n 32 -st -p "Say OK. /no_think"
./bin/whisper -m models/ggml-large-v3-turbo-q5_0.bin -f some_16k.wav -l ar -t 2
TESSDATA_PREFIX=/home/sandbox/ai/tessdata tesseract --list-langs
python3 -c "import fastembed, sqlite_vec, sklearn, markitdown; print('ok')"
/home/sandbox/ai/npm-global/bin/promptfoo --version
```

Files that belong with this document (all under `/home/sandbox/ai`):

```
install-ai.sh              one-command rebuild
bin/whisper                wrapper that pins whisper's own libraries (see R7)
tools/index.py             build the semantic index (fastembed + sqlite-vec)
tools/search.py            query it
tools/fetch_ea.py          pull real Egyptian-Arabic clips with transcripts
tools/wer.py               score a transcript against a reference (Arabic-normalised)
tools/triage.py            TF-IDF + LinearSVC baseline with holdout and CV numbers
tools/llm_triage.py        the same test through the local 0.6B model
tools/llmproxy.py          strips browser headers so clients can reach llama-server
evals/pfconfig.yaml        promptfoo suite against the local model
testdata/                  the proof artifacts: clips, page image, PDF, labels, scores
```

Model inventory (1.5 GB total, all Apache-2.0 or MIT):

```
Qwen3-0.6B-Q4_K_M.gguf            397 MB   text
ggml-large-v3-turbo-q5_0.bin      574 MB   Egyptian Arabic STT (the only one to use)
ggml-small-q5_1.bin               181 MB   STT for clean MSA/English
ggml-base-q5_1.bin                 60 MB   kept only as a control
ggml-tiny-q5_1.bin                 32 MB   kept only as a control
SmolVLM-256M-Instruct-Q8_0.gguf   175 MB   weak vision
mmproj-SmolVLM-256M-...-Q8_0.gguf 104 MB   its projector
```

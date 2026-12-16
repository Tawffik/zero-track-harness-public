# INSTALL-evidence.md

Evidence and analysis toolchain: the half of the work that turns a finding into
something a triager accepts and a claim we can defend.

This is the evidence section of `INSTALL.md`. It does not install Playwright or
mitmproxy; the free-compute lane owns those. It installs what consumes their
output (HAR to OpenAPI) and everything downstream of a capture.

- Rebuild: `bash _shared/install-evidence-tools.sh` (measured 98 s, no root, no accounts, no trials)
- Prove: `bash _shared/verify-evidence-tools.sh` (36 sections, every tool run against real input)
- Produce: `evidence-bundle.sh build <capture-dir>` turns a raw capture into a stamped, filable bundle
- Both were tested end to end from an empty `$HOME` on this box: install finished
  in 98 s, verify exited 0 with 0 failures.

## Where things land

| Path | Contents |
| --- | --- |
| `~/.local/bin` | 37 entry points: every static binary plus wrappers and symlinks into the venv and node dirs |
| `~/.local/opt` | `uv` (python runner), `node/` (odiff, pixelmatch, webcrack) |
| `~/.local/venvs/evidence` | CPython 3.12.16 venv: bandit, detect-secrets, yara-python, diffoscope, opentimestamps-client, mitmproxy2swagger, rapidocr-onnxruntime |
| `~/.local/share/tessdata` | `eng` + `osd` from `tessdata_best` (better than the stock fast model) |
| `~/.local/share/tsa` | cached FreeTSA root and signing certs for `tsa-stamp.sh` |
| `~/.local/share/uv/python` | the uv-managed CPython 3.12.16 (no distro upgrade needed) |

Nothing goes in the repo. The box has no `sudo` and no bind mount; everything
sits on the container disk. It does survive a restart: this sandbox was stopped
and resumed at 03:47 EET and all 37 entry points, the venv and the timestamp
files came back working (difftastic 0.72.0, opengrep 2.1.0, yara 4.5.4 all still
run). Background processes and shell state do not survive, so nothing here may
depend on a daemon. If the box is ever rebuilt from the base image, one run of
the install script restores the whole thing in 98 seconds.

`~/.local` is 1.5 GB, almost all of it onnxruntime + opencv behind rapidocr.
Drop that one line from the install script if space ever matters.

## One entry point

The tools are ingredients. This is the command that produces the thing we file.

```
evidence-bundle.sh build  <capture-dir> [--label TEXT]
evidence-bundle.sh verify <capture-dir>
```

`build` takes a capture directory (the live-browser recording from the Playwright
lane, a terminal cast, screenshots, logs, a HAR), re-encodes every video with a
burned-in UTC clock so a frame cannot be re-timed, cuts key frames, writes
`MANIFEST.txt` with SHA-256 and BLAKE3 for every file plus the versions of the
tools that touched them, then has that manifest trusted-timestamped by FreeTSA
and anchored with OpenTimestamps.

`verify` re-hashes every file against the manifest and re-verifies the token.
That is the command a triager runs with no context from us, which is the point of
the whole exercise.

The contract with the capture lane is `_shared/CAPTURE-HANDOFF.md`: who hands
what to whom, in which directory, in what order, and the six cases where the
bundle refuses to build at all.

Proven on a real bundle: 9 files, RFC 3161 `Status: Granted` and
`Verification: OK`, submitted to 4 OpenTimestamps calendars, and appending a
single byte to one log flipped exactly one line to `CHANGED` (restored, 9/9 ok
again). All five layout refusals were exercised and exit 3 (missing `NOTES.md`,
missing `DONE`, a file newer than `DONE`, no visual, an undecodable video), and
a build over an untouched case exits 0.

## How the install commands are written

Every row below uses the same three helpers, defined once:

```bash
B=~/.local/bin
gh() { curl -fsSL --retry 3 -o "$4" "https://github.com/$1/releases/download/$2/$3"; }
T=$(mktemp -d)
```

`gh <repo> <tag> <asset> <out>` fetches one release asset. `install -m755 <src> $B`
puts it on PATH. The literal, ordered form of all of this is
`_shared/install-evidence-tools.sh`; run that file, not the table.

## The tools

| Capability | Tool | Ver | Install | Proof (command, then what came back) | Licence |
| --- | --- | --- | --- | --- | --- |
| Terminal session capture | asciinema | 3.2.1 | `gh asciinema/asciinema v3.2.1 asciinema-x86_64-unknown-linux-gnu asciinema && install -m755 asciinema $B` | `asciinema rec -c 'echo repro-step-1; uname -s; date -u' d.cast` -> cast header with command + 5 timed events | GPL-3.0 |
| Cast to GIF a triager can watch | agg | 1.9.0 | `gh asciinema/agg v1.9.0 agg-x86_64-unknown-linux-musl agg && install -m755 agg $B` | `agg -q d.cast d.gif` -> `GIF 790x560 8-bit sRGB 4494B` | GPL-3.0 |
| Video of a repro: normalise, burn UTC clock, cut frames | ffmpeg | 8.1.3 (preinstalled) | none | `ffmpeg -i d.gif -vf "fps=10,scale=960:-2,drawtext=text='%{pts\:hms} UTC'..." d.mp4` -> `h264 960x680 3.00s`; `-vf fps=2` -> 6 PNG frames | LGPL/GPL (build dependent) |
| Page to image | pdftoppm (poppler) | 22.02.0 (preinstalled) | none | `pdftoppm -f 1 -l 1 -r 150 -png paper.pdf page1` -> `page1-01.png 1275x1651` | GPL-2+ |
| OCR of documents | tesseract + tessdata_best | 4.1.1 + best models | `curl -fsSL -o ~/.local/share/tessdata/eng.traineddata https://raw.githubusercontent.com/tesseract-ocr/tessdata_best/main/eng.traineddata` (same for `osd`) | `TESSDATA_PREFIX=... tesseract page1-01.png -` -> correct body text; the rotated arXiv stamp comes out as `ar X1v d` | Apache-2.0 |
| OCR of UI screenshots, with boxes + confidence | rapidocr-onnxruntime | 1.4.4 | `uv venv --python 3.12 ~/.local/venvs/evidence && uv pip install --python ~/.local/venvs/evidence/bin/python rapidocr-onnxruntime==1.4.4` | same page -> 60 lines, `0.983 Attention Is All You Need`, box coords per line; 17 s on 1 vCPU | Apache-2.0 |
| Pixel diff with a machine-readable verdict | odiff | 4.5.0 | `npm install --prefix ~/.local/opt/node odiff-bin@4.5.0` | `odiff a.png b.png diff.png --parsable-stdout` -> `27923;1.33`, exit 22 = differs, diff PNG written | MIT |
| Programmatic pixel diff inside your own script | pixelmatch | 8.0.0 | `npm install --prefix ~/.local/opt/node pixelmatch@8.0.0` | `pixelmatch a.png b.png d.png 0.1` -> `different pixels: 26755  error: 1.27%` | ISC |
| Diff metrics and labelled montages | ImageMagick | 7.1.2-36 (preinstalled) | none | `magick compare -metric SSIM a.png b.png null:` -> `334.699 (0.0051)`; `magick montage -label '%f' ...` -> 2566x1676 panel | ImageMagick licence (Apache-2.0 compatible) |
| JSON query | jq | 1.6 (preinstalled) | none | `jq -r '.resources.core \| "\(.remaining)/\(.limit)"' rate_limit.json` -> `41/60` | MIT |
| JSON to greppable lines | gron | 0.7.1 | `gh tomnomnom/gron v0.7.1 gron-linux-amd64-0.7.1.tgz g.tgz && tar -xzf g.tgz gron && install -m755 gron $B` | `gron rate_limit.json \| wc -l` -> 32 flat assignments, so a 10 MB HAR is `grep`-able | MIT |
| One selector for JSON/YAML/TOML/XML/CSV | dasel | 3.11.2 | `gh TomWright/dasel v3.11.2 dasel_linux_amd64 dasel && install -m755 dasel $B` | `dasel 'resources.core.remaining' < rate_limit.json` -> `41`; `-o yaml` -> block | MIT |
| YAML query | yq | 4.54.3 | `gh mikefarah/yq v4.54.3 yq_linux_amd64 yq && install -m755 yq $B` | `yq '.paths \| keys' openapi.yml` -> `- /rate_limit` | MIT |
| CSS-selector extraction from HTML | htmlq | 0.4.0 | `gh mgdm/htmlq v0.4.0 htmlq-x86_64-linux.tar.gz h.tgz && tar -xzf h.tgz htmlq && install -m755 htmlq $B` | `htmlq 'title' --text` -> `Example Domain`; `htmlq 'script' --attribute src` -> `/s.js` | MIT |
| Captured traffic to OpenAPI spec | mitmproxy2swagger | 0.15.0 | `uv pip install --python ~/.local/venvs/evidence/bin/python mitmproxy2swagger==0.15.0` | 2-entry HAR -> `paths: /rate_limit: get: responses: 200: schema...` (two passes: drop the `ignore:` prefix, re-run) | MIT |
| SQL over JSON/CSV/Parquet/HAR | duckdb | 2.0.1 | `gh duckdb/duckdb v2.0.1 duckdb-cli-linux-amd64.tar.gz d.tgz && tar -xzf d.tgz duckdb && install -m755 duckdb $B` | `duckdb -c "SELECT entry.request.method, entry.request.url, entry.response.status FROM read_json_auto('proof.har'), unnest(log.entries) AS e(entry)"` -> `GET example.com 200`, `GET api.github.com/rate_limit 200` | MIT |
| Log navigation and SQL over logs | lnav | 0.14.1 | `gh tstack/lnav v0.14.1 lnav-0.14.1-linux-musl-x86_64.zip l.zip && unzip -q l.zip && install -m755 lnav-0.14.1/lnav $B` | `lnav -n -c ';SELECT count(*) FROM dpkg_log' /var/log/dpkg.log` -> `13256` | BSD-2-Clause |
| Grep inside PDFs, office files, archives | ripgrep-all | 0.10.10 | `gh phiresky/ripgrep-all v0.10.10 ripgrep_all-v0.10.10-x86_64-unknown-linux-musl.tar.gz r.tgz && tar -xzf r.tgz && install -m755 ripgrep_all-*/rga ripgrep_all-*/rga-preproc $B` | `rga --rga-accurate -c 'attention' paper.pdf` -> `83` | AGPL-3.0 (GitHub API says NOASSERTION; the LICENSE is AGPL) |
| Corpus index with ranked full-text search | corpus-index.py + sqlite3 FTS5 | 3.37.2 (preinstalled) | `install -m755 corpus-index.py $B` | `corpus-index.py build dir c.db` -> `9 documents`; `query c.db 'NEAR("innerHTML" "URLSearchParams", 40)'` -> 1 ranked hit with snippet | Public domain / SQLite blessing |
| Fast text search with JSON hits | ripgrep | 14.1.1 (preinstalled) | none | `rg --json -m 1 URLSearchParams vuln.js` -> begin/match events with byte offsets | MIT |
| Structural search and rewrite over source | ast-grep | 0.51.3 | `gh ast-grep/ast-grep 0.51.3 app-x86_64-unknown-linux-gnu.zip s.zip && unzip -q s.zip && install -m755 ast-grep $B && ln -sf ast-grep $B/sg` | `ast-grep run -p 'document.createElement($TAG)' -l js jquery-3.7.1.js` -> 18 hits by AST shape, not regex | MIT |
| Endpoints and secrets out of JS | jsluice | go1.26 build | `GOBIN=$B go install github.com/BishopFox/jsluice/cmd/jsluice@latest` | `jsluice urls u.js` -> `{"url":"https://api.example.com/v1/users",...}`; `jsluice secrets app.js` -> `AWSAccessKey`, `githubKey` | MIT |
| Deobfuscate and unbundle minified JS | webcrack | 2.16.0 | `npm install --prefix ~/.local/opt/node webcrack@2.16.0` | `webcrack jquery-3.7.1.min.js -o out` -> 2 minified lines become 6224 readable lines | MIT |
| Recover source tree from a published .map | sourcemapper | go build | `GOBIN=$B go install github.com/denandz/sourcemapper@latest` | `sourcemapper -dir maps -output src` on axios's map -> 49 original files (`lib/core/Axios.js`, ...) | BSD-3-Clause |
| Taint analysis: source to sink | opengrep | 2.1.0 | `gh opengrep/opengrep v2.1.0 opengrep_linux_x86 opengrep && install -m755 opengrep $B` | rule with `pattern-sources: location.search` / `pattern-sinks: $EL.innerHTML = $X` -> `1 finding`, vuln.js:2 | LGPL-2.1 |
| Python static analysis with CWE mapping | bandit | 1.9.4 | `uv pip install --python ~/.local/venvs/evidence/bin/python bandit==1.9.4` | `bandit -r -f json <site-packages>/werkzeug` -> `28 issues`, B101/B404/B603/B110 with file:line | Apache-2.0 |
| Secret scanning with rule engine and entropy | gitleaks | 8.30.1 | `gh gitleaks/gitleaks v8.30.1 gitleaks_8.30.1_linux_x64.tar.gz g.tgz && tar -xzf g.tgz gitleaks && install -m755 gitleaks $B` | `gitleaks dir leak -f json` -> `generic-api-key config.py:1`, `github-pat app.js:2`, `aws-access-token app.js:1` | MIT |
| Secret scanning with live verification | trufflehog | 3.100.1 | `gh trufflesecurity/trufflehog v3.100.1 trufflehog_3.100.1_linux_amd64.tar.gz t.tgz && tar -xzf t.tgz trufflehog && install -m755 trufflehog $B` | `trufflehog filesystem leak --no-verification --json` -> `{"DetectorName":"Github","File":".../app.js","Line":2}`; drop the flag and it calls the provider to prove the key is live | AGPL-3.0 (see notes) |
| Baseline and diff secret scanning | detect-secrets | 1.5.0 | `uv pip install --python ~/.local/venvs/evidence/bin/python detect-secrets==1.5.0` | `cd leak && detect-secrets scan` -> `app.js 3 finding(s)`, `config.py 2 finding(s)` | Apache-2.0 |
| Pattern rules with named hits and offsets | yara-python + yara-scan.py | 4.5.4 | `uv pip install --python ~/.local/venvs/evidence/bin/python yara-python==4.5.4` (also `pip install --user yara-python` so `python3` can import it) | `yara-scan.py rules.yar leak` -> `{"rule":"aws_access_key_id","strings":[{"identifier":"$a","offset":17}]}` | Apache-2.0 |
| Syntax-aware source diff | difftastic | 0.72.0 | `gh Wilfred/difftastic 0.72.0 difft-0.72.0-x86_64-unknown-linux-gnu.tar.gz d.tgz && tar -xzf d.tgz difft && install -m755 difft $B` | `difft --color never jquery-3.6.0.js jquery-3.7.1.js` -> 135 structural sections, aligned by syntax | MIT |
| Structured JSON/YAML diff with a patch | jd | 2.5.0 | `gh josephburnett/jd v2.5.0 jd-amd64-linux jd && install -m755 jd $B` | `jd a.json b.json` -> `@ ["resources","core","remaining"] - 41 + 0` | MIT |
| Deep recursive diff (binaries, archives, PDFs) | diffoscope | 341 | `uv pip install --python ~/.local/venvs/evidence/bin/python diffoscope==341` | `diffoscope --text out.txt a.js b.js` -> `@@ -1,18037 +1,17833 @@` with hexdump of what changed | GPL-3+ |
| Fast hashing of every capture | b3sum | 1.8.9 | `gh BLAKE3-team/BLAKE3 1.8.9 b3sum_linux_x64_bin b3sum && install -m755 b3sum $B` | `b3sum paper.pdf` -> `8110b31b...6d6600`; `sha256sum` -> `bdfaa68d...2df697` | Apache-2.0 / CC0 |
| Third-party trusted timestamp, verifiable offline | openssl ts + tsa-stamp.sh | OpenSSL 3.0.2 (preinstalled) | `install -m755 tsa-stamp.sh $B` | `tsa-stamp.sh stamp paper.pdf` -> `Status: Granted`, `Hash Algorithm: sha512`; `verify` -> `Verification: OK` | Apache-2.0 (OpenSSL) |
| Bitcoin-anchored proof of existence | opentimestamps-client | 0.8.0 | `uv pip install --python ~/.local/venvs/evidence/bin/python opentimestamps-client==0.8.0` | `ots stamp paper.pdf` -> submitted to 4 public calendars, `.ots` written; `ots info` shows the pending attestation tree | LGPL-3.0 |
| Metadata behind a capture | exiftool | 12.40 (preinstalled) | none | `exiftool -s -CreateDate -Producer -Creator paper.pdf` -> `2024:04:10 21:11:43Z`, `pdfTeX-1.40.25` | Artistic-1.0 or GPL |

## Already on the box, no install needed

Worth knowing so nobody reinstalls them: ffmpeg 8.1.3, ImageMagick 7.1.2,
tesseract 4.1.1, poppler 22.02 (`pdftotext`, `pdftoppm`), exiftool 12.40, jq 1.6,
ripgrep 14.1.1, sqlite3 3.37.2 with FTS5, openssl 3.0.2, git 2.34.1,
go 1.26.6, node 22.23.5, npm 10.9.9, python3 3.10.12, gcc 11.4.

Two of those are quietly strong: `gcc -fanalyzer` is a real static analyser for
C/C++ that is already here, and `sqlite3` FTS5 is the corpus index that beats
every "semantic search" toy at this size.

## Considered and not installed, with reasons

| Thing | Why not |
| --- | --- |
| semgrep (pip, 1.188.0) | The engine is LGPL-2.1 but the useful rules live behind an account and the registry. opengrep 2.1.0 is the maintained LGPL fork, takes the same rule syntax, needs no account. Installed that instead. |
| PaddleOCR / easyocr | Pull torch, 2 GB+, and minutes per page on 1 vCPU. rapidocr (onnxruntime, 200 MB) is the right size for this box and beats tesseract on UI text. |
| noseyparker | Rust, needs cargo or a container. gitleaks + trufflehog cover the same ground for our corpus sizes. |
| zoekt / sourcegraph | Server-shaped. FTS5 over sqlite, plus duckdb, covers a target's JS at our scale. |
| vhs | Needs ttyd plus a font stack and ships as .deb/.rpm. asciinema + agg give the same replayable GIF without a package manager. |
| yara CLI, zbar (QR decode), cppcheck, qpdf | apt-only, and there is no root on this box. yara is covered by yara-python + wrapper; the others have no no-root path and are noted as gaps. |
| Playwright, mitmproxy | Owned by the free-compute lane. mitmproxy 12 does arrive as a dependency of mitmproxy2swagger, in the same venv; do not count it as ours and do not install it twice. |
| Semgrep Pro rules, Burp, any commercial scanner | Not free, or needs a licence key and a card. Out of scope by the rules. |

## Gotchas that cost real time

- `agg`'s glibc build needs glibc 2.38; this is Ubuntu 22.04 with 2.35. Use the musl asset.
- `dasel` v3 dropped the `-f/--file` flag. It reads stdin: `dasel 'path' < file.json`.
- `detect-secrets` silently scans nothing outside a git repo. `cd` into the repo, or pass explicit paths.
- `sourcemapper` skips maps with no `sourcesContent` (jQuery's is one). axios's works.
- `diffoscope` falls back to a binary hexdump when `js-beautify` is not on PATH. Fine for proof, ugly to read.
- `rapidocr_onnxruntime` logs its result to stderr, not stdout, and only as a Python repr.
- `trufflehog` exit codes and log lines both land on stderr; `--json` is stdout.
- FreeTSA verification prints "certificate ... is not a CA cert" before `Verification: OK`. That warning is expected: the signing cert is passed with `-untrusted`, the root with `-CAfile`.
- `ots stamp` proves existence immediately but only reaches a Bitcoin attestation after a block confirms, typically 1 to 2 hours. `ots upgrade` then `ots verify`.
- `mitmproxy2swagger` writes every endpoint as `ignore:/path` on the first pass. Remove the prefix and run it again to get real paths. That is the tool's workflow, not a bug.

## Licence flags

Most of this is MIT, Apache-2.0 or BSD. Three need a decision before we ship
anything built on them:

- **trufflehog is AGPL-3.0.** Fine for internal use. If we ever hand a tool that
  links it to a client, the AGPL network clause applies. gitleaks (MIT) is the
  drop-in for anything distributed.
- **ripgrep-all is AGPL-3.0** (GitHub's API reports NOASSERTION; the LICENSE file
  says AGPL). Same rule: fine internally, keep it out of anything shipped.
- **diffoscope is GPL-3+** and **asciinema/agg are GPL-3.0**. Running them as
  separate processes over our data creates no obligation; linking them would.

## What this changes about what we can prove

Before: a finding was a sentence and a screenshot someone could dispute.

Now, for each claim we make, there is a tool that produces the artefact a
triager accepts:

- A repro is a video with a burned-in UTC clock, or a replayable terminal cast,
  not a description of steps.
- A screenshot difference is a pixel count and a diff image (`27923` pixels,
  1.33% of the frame), not "the page looked different".
- A captured API is an OpenAPI spec generated from the real traffic, so the
  attack surface is enumerated rather than guessed.
- A JS finding is a taint path from a named source to a named sink, found by an
  engine, with the rule that found it attached. `ast-grep` and `jsluice` cover
  the code we cannot read by eye; `sourcemapper` and `webcrack` turn a minified
  bundle back into something reviewable, including the original source tree when
  a `.map` was published.
- A secret is a rule ID, a file and a line, and with trufflehog, a live
  verification against the provider. "This key is valid" is no longer a claim we
  make; it is a call the tool made.
- A changed file is explained, not just flagged: difftastic for source, jd for
  JSON, diffoscope down to the byte for binaries.
- A capture is fixed in time by a third party: an RFC 3161 token anyone can
  verify offline in one command, plus a Bitcoin anchor. The evidence file cannot
  be quietly edited afterwards without breaking both.

The one thing that still needs a human: the integrity chain has to be run at
capture time. A timestamp applied a week later proves nothing about the week
before. The pipeline order that works is: capture, hash (`b3sum` + `sha256sum`),
stamp (`tsa-stamp.sh`, then `ots stamp`), then analyse. `verify-evidence-tools.sh`
runs that whole chain so the habit is testable.

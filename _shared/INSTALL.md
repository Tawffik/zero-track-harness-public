# INSTALL.md - recording and evidence stack, machine rebuild

Target box: the persistent sandbox. 1 vCPU, 1-2 GB RAM, no GPU, no `/dev/dri`,
no sudo, no systemd, no swap. Runs as user `sandbox` (uid 1000).

Every command below is copy-paste. Run them in order, top to bottom, then run
the check block at the end. If every check prints a version, the box is back to
a working recording state.

Verified working on 2026-12-06. Versions are the ones that worked.

---

## 0. What is already in the image (do not reinstall)

These come with the box and survive a rebuild. Only verify them.

| Tool | Version | Check |
|---|---|---|
| Google Chrome | 157.0.8103.78 | `google-chrome --version` |
| ffmpeg / ffprobe | 8.1.3-instinct | `ffmpeg -version \| head -1` |
| ImageMagick | 7.1.2-36 | `magick -version \| head -1` |
| tesseract | 4.1.1 | `tesseract --version \| head -1` |
| pdftotext | 22.02.0 | `pdftotext -v 2>&1 \| head -1` |
| node | v22.23.5 | `node -v` |
| python3 | 3.10.12 | `python3 -V` |

Chrome is the browser Playwright drives. Do **not** run
`playwright install chromium` - it downloads a second 170 MB browser that needs
shared libraries this image does not have (`libxcomposite`, `libxdamage` are
missing and cannot be installed without root). Point Playwright at the system
Chrome with `channel="chrome"`.

---

## 1. Python venv for the harness

```
python3 -m venv ~/.venvs/harness
~/.venvs/harness/bin/python -m pip install --upgrade pip
```

Check: `~/.venvs/harness/bin/python -V` -> `Python 3.10.12`

## 2. Playwright, Pillow, numpy

```
~/.venvs/harness/bin/pip install playwright==1.65.3 pillow numpy
```

Pillow and numpy are not optional: `vh/captions.py` imports `PIL.ImageFont` to
measure real font metrics, and `vh/verify.py` imports numpy to find the ink by
pixel statistics. Without them `run.py` dies on import before it opens a browser.

Check: `~/.venvs/harness/bin/playwright --version` -> `Version 1.65.3`

## 3. Playwright's bundled ffmpeg (needed for video recording)

Playwright records `.webm` with its own ffmpeg build, not the system one. Without
this step `record_video_dir` silently produces no file.

```
~/.venvs/harness/bin/playwright install ffmpeg
```

Check: `ls ~/.cache/ms-playwright/ffmpeg-1013/` -> contains `ffmpeg-linux`

## 4. mitmproxy - do NOT pin a version here

The evidence lane already ships mitmproxy (it arrives with mitmproxy2swagger).
Use that one. `run.py`'s `find_mitmdump()` prefers `shutil.which("mitmdump")`,
so whatever is on PATH wins and the venv copy is only a fallback. The harness
touches exactly one mitmproxy symbol - `from mitmproxy import http` in
`vh/proxy_addon.py` - which is unchanged between 11 and 12, so either works.

Only if nothing else provides it:

```
~/.venvs/harness/bin/pip install mitmproxy
```

Check: `~/.venvs/harness/bin/mitmdump --version` -> `Mitmproxy: 11.0.2`

## 5. The harness itself

It is `tools/video-harness` in the repo, restored to its fixed path
`/downloads/video-harness`. Entry point: `python3 run.py --steps <steps.json>
--out <dir>`. A new video is a new steps file, never a new script. Read its
README before changing anything.

`~/harness/` holds only the two stand-in scripts I wrote before the real harness
was found. They are superseded; keep one verifier, not two:

- `capture.py` - starts mitmdump on a free port, launches system Chrome through
  it, drives the page, records video, screenshots, writes `manifest.json`.
- `verify.py` - proves the capture is real: video has duration, screenshot
  exists, tesseract reads text off the frame, the proxy log has flows.

Copy them into place, or restore from the repo `tools/video-harness/`.

Check: `~/.venvs/harness/bin/python ~/harness/capture.py --help`

## 6. End-to-end proof (the only test that counts)

```
cd ~/harness
~/.venvs/harness/bin/python capture.py --url https://example.com --out /tmp/proof --seconds 5
~/.venvs/harness/bin/python verify.py /tmp/proof
```

Expected: `5/5 checks passed`, exit 0. Measured on this box: 8.3 s wall,
756 MB peak system memory during capture.

---

## One-block rebuild

```
python3 -m venv ~/.venvs/harness \
 && ~/.venvs/harness/bin/python -m pip install -q --upgrade pip \
 && ~/.venvs/harness/bin/pip install -q playwright==1.65.3 pillow numpy \
 && ~/.venvs/harness/bin/playwright install ffmpeg
```

Then make the user binaries visible, or every one of them looks missing:

```
export PATH="$HOME/.local/bin:$PATH"     # add to ~/.bashrc as well
```

And restore the harness tree from the repo to its fixed path:

```
git clone <repo> /tmp/bt && cp -r /tmp/bt/tools/video-harness /downloads/video-harness
```

## One-block check

```
google-chrome --version \
 && ffmpeg -version | head -1 \
 && tesseract --version 2>&1 | head -1 \
 && ~/.venvs/harness/bin/playwright --version \
 && ~/.venvs/harness/bin/mitmdump --version | head -1 \
 && ls ~/.cache/ms-playwright/ffmpeg-1013/ffmpeg-linux
```

---

---

## 7. Artifact storage

**Provider: Google Drive, through the user's connected account.** Not Cloudflare
R2 and not Backblaze B2: both require a payment method and a billing address
before the bucket exists. R2's "Activate R2" modal asks for Apple Pay, Google
Pay, PayPal, Card or Bank plus a full billing address, and B2 gates the same
way. Drive is free at 15 GB on this account and needs neither.

Bucket equivalent: the Drive folder **`zt-store`** in the account's My Drive.
Keys are flat strings; `/` is stored as `__` in the Drive file name, so
`evidence/proof-1/capture.webm` is the file `evidence__proof-1__capture.webm`
inside `zt-store`.

**Where the credentials live:** nowhere in this repo and nowhere on the box.
The only credential is the Google Drive connection the Instinct runtime already
holds. A fresh box therefore restores nothing but `scripts/zt_store.py`.

`scripts/zt_store.py` is stdlib only and runs **in the tools box**, because that
is where the `tools` CLI exists. Paths it takes and prints are workspace paths,
because `tools` resolves them there. It never reads artifact bytes itself: the
tools box cannot see the workspace box's files, so hashing is done by the
verifier in the box where the bytes live.

```
python3 scripts/zt_store.py put    <workspace-path> --key evidence/<run>/<file>
python3 scripts/zt_store.py get    <key>
python3 scripts/zt_store.py list   [--prefix evidence/]
python3 scripts/zt_store.py exists <key>
```

**The one command that proves the store works:**

```
python3 scripts/zt_store.py exists evidence/proof-20261206-0312/capture.webm
```

It must print `"exists": true`. To prove the round trip, not just the key:
put a file, delete the local copy, get it back by key, and compare sha256.
That was run on 6 Dec 2026: all three artifacts matched their pre-wipe hashes,
and the recovered video still decoded (`ffprobe`: 4.56 s) and the recovered
proxy log still parsed (2 flows).

**The rule that goes with it:** an artifact a finding relies on is uploaded and
its store key recorded next to the finding. A path in the box is never the only
reference to evidence.

---

## 8. Where things run, and the boundary

Four sentences, then the detail. Written 6 Dec 2026.

- **This box** records what a person is watching, right now, and holds no
  evidence of its own.
- **GitHub Actions** runs scheduled jobs that produce small text results, and
  those results get committed.
- **Codespaces** is a bigger machine on demand, for interactive work, and its
  limit is hours per month, not memory.
- **Video evidence belongs to an interactive session**, which stores it to the
  store as it goes. It is not an Actions job.

### This box: the container

1 vCPU, 1-2 GB RAM, no GPU, no `/dev/dri`, no root, no swap. A full capture
peaks at about 756 MB, so one capture at a time, never two.

Runs: `run.py` with Chrome, mitmproxy, ffmpeg and tesseract; captures of about a
minute or less; every file, text and document tool; anything interactive.
Does not run: anything heavier than one browser, anything that must stay up for
hours, and anything that must be reachable from outside.

Everything here is lost on restart. `/downloads` is wiped every session. That is
the reason section 7 exists.

### GitHub Actions: scheduled jobs, small results

A runner is 2-core / 7 GB for a public repo, larger on paid plans. No card.

**The cost, stated plainly:** a job on a *public* repo does not draw from the
minute allowance. A job on a *private* repo draws from the account's monthly
included compute allowance; when that is used up, jobs stop running - they do
not quietly bill unless billing has been enabled on the account. So a scheduled
job that quietly uses 2,000 minutes a month will simply start failing at the end
of the month, and the failure looks like a broken workflow, not a bill.

Runs: the scheduled capture (`.github/workflows/capture.yml`, every 6 hours at
:17), and any job whose output is a small text result - a diff, a check, a
measurement - that can be committed back to the repo.

Does not run: video evidence. A 1080p capture is hundreds of kilobytes to tens
of megabytes per run; committing that to a repo is how a repo becomes unusable.
Large artifacts are published by the job with a key and a sha256, and ingested
by the runtime side. The job does not hold a store credential, and it must not:
a Drive or S3 credential in repo secrets is exactly what the store design exists
to avoid.

### Codespaces: a bigger machine on demand

120 core-hours and 15 GB-month of storage per month on a GitHub Free personal
account, no card. A 2-core machine is therefore about 60 hours a month. The
limit is the hours, not the memory - which is the opposite of this box.

Runs: interactive work that needs more than 1-2 GB, with the harness installed
in one pass from this file. Not verified against the account yet.

Does not run: anything that must stay up while nobody is watching. A codespace
stops.

### The one thing that still needs a paid host

Something that must be **always-on**, **larger than this box**, and **reachable
from outside**, all at the same time.

Oracle's Always Free A1 (2 OCPU / 12 GB ARM, 200 GB block) is the only free
shape that meets all three, and it requires a card at signup for identity
verification. That decision has not been made, so today an always-on service has
to fit in this container. Nothing else on the free list qualifies: Fly's $5
monthly credit does not cover a 1 GB machine at $6.70, and Render, Koyeb,
Railway and Hugging Face Spaces all cap at 512 MB to 0.5 GB, sleep on idle, or -
in Hugging Face's case as of this month - require a paid plan before a Docker
Space can be created at all.

## What this box cannot do

- **No second browser install.** Missing `libxcomposite.so.1` and
  `libxdamage.so.1`, no root to add them. System Chrome only.
- **No GPU, no `/dev/dri`.** Everything is software rendering. Fine for
  screenshots and video; useless for WebGL-heavy targets.
- **No sudo, no apt.** Any dependency not already in the image cannot be added
  at the system level. Everything user-level: `~/.venvs`, `~/.local/bin`.
- **No persistence outside the box.** `~/.venvs`, `~/.cache`, `~/harness` and
  `/downloads` are all inside the container. A sandbox restart wipes them.
  `/downloads` is wiped every session. **Artifacts that matter must leave the
  box the same session** - upload to Drive, or push to object storage.
- **Memory.** A capture peaks around 756 MB of a 1-2 GB box. One capture at a
  time, never two in parallel, and keep `--js-flags=--max-old-space-size=384`.

## Why the last install vanished

The binaries were installed into the container and nothing recorded what they
were, at which version, or how to rebuild them. A restart reset the container
and the knowledge died with it. This file is the fix: it is the state, not a
description of the state. Keep it in the repo, not only on the box.

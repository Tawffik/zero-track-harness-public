# CAPTURE-HANDOFF.md

The seam where a recording becomes evidence. Two lanes own a half each; this is
the one page that stops the halves drifting apart.

- **Capture lane** (Playwright + mitmproxy): produces the raw recording.
- **Evidence lane** (`evidence-bundle.sh`): turns it into something stamped and
  filable, and can prove afterwards that nobody touched it.
- **Main**: files it. Nobody submits anything from either lane.

## Case directory

One directory per finding, named `<programme>-<yyyymmdd>-<hhmm>-<slug>`, for
example `acme-20261206-0310-idor-invoice`. Everything about that finding lives
inside it and nothing lives outside it.

```
<case-dir>/
  capture/                 <- capture lane writes, and only capture lane
    NOTES.md               <- required, written FIRST
    DONE                   <- required, written LAST
    *.mp4|*.webm|*.mov     <- the recording
    *.png|*.jpg            <- screenshots
    *.har|*.flow           <- proxy capture
    *.cast                 <- terminal session
    *.log
  bundle/                  <- evidence lane writes
    capture/*.stamped.mp4  <- clock burned in
  frames/                  <- evidence lane writes, 1 fps key frames
  MANIFEST.txt             <- hashes + tool versions + UTC window
  MANIFEST.txt.tsr|.tsq    <- RFC 3161 token
  MANIFEST.txt.ots         <- OpenTimestamps anchor
```

## Order of operations

1. **Capture lane creates `capture/` and writes `NOTES.md` before recording.**
   Required fields: target, exact URL, account and role used, UTC start, and the
   tooling that will be visible on screen (devtools network panel, proxy).
2. **Capture lane records with the clock in frame.** A terminal on camera running
   `date -u` at the start, or the browser's own clock visible. A frame that
   cannot be tied to a time is a demonstration, not a proof.
3. **Capture lane stops recording and writes `capture/DONE` last**, containing
   the UTC end time and the file list. That file is the handoff signal. Nothing
   is written into `capture/` after it.
4. **Evidence lane runs:**
   `evidence-bundle.sh build <case-dir> --label <case-id>`
5. **Evidence lane checks the result** with `evidence-bundle.sh verify <case-dir>`
   and reports the manifest hash to main. Build is measured at 5.7 s for a
   nine-file bundle, so there is no reason to skip it.
6. **Main files it.** The triager gets the case directory plus one line:
   `evidence-bundle.sh verify <case-dir>`.

## What evidence-bundle refuses

It exits 3 and writes nothing when any of these hold, because in each case the
bundle would look stronger than the evidence is:

| Refusal | Why |
| --- | --- |
| No `capture/NOTES.md` | No target, URL, account or start time. A bundle you cannot attribute is not evidence. |
| No `capture/DONE` | The capture may still be writing. A manifest over a moving directory is worthless. |
| A file in `capture/` newer than `DONE` | Something was written after the capture was declared finished, which is the exact quiet-edit case the hashes exist to catch. |
| No video and no screenshot | A bundle with no visual is a text claim. |
| A video that will not decode, or decodes to zero duration | A broken recording is not a proof. Re-record it. |
| The RFC 3161 stamp fails | It still writes the manifest but exits 4 and prints `UNSTAMPED`, so you know before you file it. |

None of these are negotiable at the bundle step. If the bundle refuses, the fix
belongs in the capture, not in the bundle.

## What the evidence lane hands back

- `MANIFEST.txt`: SHA-256 and BLAKE3 for every file, the UTC capture window, the
  host, and the versions of the tools that produced the artefacts.
- `MANIFEST.txt.tsr`: a FreeTSA RFC 3161 token over the manifest, verifiable
  offline with `openssl ts -verify`. Instant, no account, no cost.
- `MANIFEST.txt.ots`: an OpenTimestamps anchor, which becomes a Bitcoin
  attestation after one block. `ots upgrade` then `ots verify`.
- `bundle/` and `frames/`: the clock-stamped video and key frames a triager can
  watch without our tooling.

## Two rules that keep this working

**Capture is immutable.** After `DONE`, nobody edits, renames or re-encodes
anything inside `capture/`. All derived work goes to `bundle/` and `frames/`. If
a capture is wrong, make a new case directory; do not repair history in place.

**The clock is not optional.** Every video gets a burned-in UTC clock at bundle
time, and the capture itself must show a real clock. The two together are what
let someone else say "this happened at 01:46Z" without trusting us.

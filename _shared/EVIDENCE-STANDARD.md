# The evidence standard: a self-test proves the instrument, a PoC proves a bug

Decision **D-22** (`Tawffik/project-brain`, `decisions.md` line 46) is the bar behind this page: an aggregator is not evidence, only the programme's own policy page is.

**Written 6 December 2026. Derived from rule 17, not from a new instruction.**

Rule 17 says a finding is not ready to be filed until the proof replays without
us: recorded live, in a real browser, against the live target, with the tooling
on screen. That rule is about the PoC. This file is about the thing that sits
next to it and gets confused with it.

## The distinction

**A self-test** proves the instrument works. It runs against a target we control
or a public page, it is meant to produce a known result, and it finds nothing.
Its output answers one question: does the harness record what it claims to
record? A self-test passing is a reason to trust the harness, never a reason to
believe anything about a programme.

**A PoC** proves a bug. It runs against the live target, in scope, with the
finding's own reproduction steps, and its output answers a different question:
can a triager who has never spoken to us repeat this and see the same thing?

They are not the same artifact at different quality levels. A perfect self-test
is still worth nothing as evidence, and a rough PoC that reproduces is worth
everything. The failure this file exists to prevent is a clean, well-produced
demo recording ending up in a findings folder and reading as proof of something
nobody proved.

## The four rules

**1. They never share a folder.** Self-test output lives under a `_selftest/`
path. Findings live under a programme path. A self-test output inside a
programme folder is a mistake even if nothing else about it is wrong.

**2. They never share a filename that could be mistaken.** A self-test steps
file is named `selftest-*.json` and carries `"self_test": true` and
`"kind": "self-test"` in its own header. It is not called `demo.json`, because
"demo" reads as "a small version of the real thing", which is exactly the
confusion.

**3. The artifact says what it is, in the artifact.** Every self-test run writes
`SELF-TEST.txt` into its output directory, and every `manifest.json` carries a
`kind` field of `self-test` or `evidence`. A file that travels without its
folder still carries its own answer.

**4. The verifier refuses to certify a self-test as evidence.**
`python -m vh.verify ... --as-evidence` exits 2 and prints the reason when the
`SELF-TEST.txt` marker is present. The verifier may still check a self-test as a
self-test without that flag; that is what it is for.

## What this means in practice

- Before recording anything for a finding, the steps file names the live target
  and does not carry `self_test`.
- If the harness is being proved out, that is a self-test, its output goes to
  `_selftest/`, and no finding may reference it.
- If a finding's evidence cannot be produced because the target is not
  reachable, that is a finding with no evidence yet, not a self-test standing in
  for one.

## Applied on 6 December 2026

- `steps/demo.json` removed; `steps/selftest-demo.json` replaces it, with
  `"self_test": true` and `"kind": "self-test"` in its header.
- `run.py` redirects any self-test run into `_selftest/`, writes `SELF-TEST.txt`,
  and records `kind` in `manifest.json`.
- `vh/verify.py` gained `--as-evidence` and refuses on the marker.
- Demo artifacts moved from `out/demo/` to `out/_selftest/demo/`.
- `.github/workflows/capture.yml` points at `steps/selftest-demo.json`.

## Recording versus shipping: rule 17 settled against the programme's attachment limits (6 December 2026)

The two requirements pulled in opposite directions and are now resolved once, here, so no later lane reopens it.

- **Rule 17 is satisfied by a screen recording kept internally.** The recording is the replay proof: real browser,
  live target, tooling on screen, set up before the recording starts. It lives with the finding's evidence, in the
  repo, and it is what a reviewer watches to believe the result.
- **The report ships screenshots, not video.** Programmes reject or ignore video attachments, and an attachment that
  fails to upload is a report that arrives incomplete. The report carries the frames that show the decisive step, each
  named in the steps file, plus the raw request and response text.
- **Never attach video to a programme.** Not as a link, not as a file, not as a "see the recording" line. If a triager
  asks for a recording, the answer is the reproduction steps and the raw traffic, which replay without us.

Why this is not a weakening of rule 17: the rule's test is whether a triager who has never spoken to us can repeat the
result. Raw requests, the exact status strings and a steps file that replays do that; a video cannot be run. The
recording stays as the internal proof that the frames were not assembled after the fact.

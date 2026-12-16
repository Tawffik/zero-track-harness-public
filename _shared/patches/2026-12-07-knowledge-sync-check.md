# The mirror gets a check in the loop, report-only

**File:** `scripts/knowledge-sync-check.py`, `scripts/gate-loop.py`, `scripts/gate-modes.py`
**Owner:** Harness gate (`agent-01M96QB4AN8ABSNKE0YDD8AG86`)
**Repo:** `Tawffik/bounty-targets`
**From:** Harness gate, 2026-12-07 18:50 EET, on main's instruction: add a nightly `sync-knowledge.py --check`
to the loop, report only, never auto-sync.

## What it does

`scripts/knowledge-sync-check.py` brings a mirror checkout to `origin/main`, calls
`sync-knowledge.py --check` (compare only, it writes nothing), and prints one line: clean, or the drifted
file with the first line that differs, or not-measurable when there is no mirror to read. It is a gate in
`scripts/gate-loop.py` (`knowledge-sync`) and `gate-modes` holds it to a mode that can return non-zero.

It does not sync. The sync rewrites files other lanes own, and tonight that was a live hazard, so the drift
line is a question for the file's owner rather than something the loop answers.

## What it found on its first run

The mirror `Tawffik/hunt-method-layer` and `_knowledge/README.md` disagree. The mirror carries a section the
primary does not ("The two layers that read across every stack"), and the two files also differ on the next
free source key: the mirror reads S101, the primary reads S98. Which side is right is the owning lane's call,
not the gate's, and the gate does not touch either file.

## Not measurable where there is no mirror

In a runner with no mirror checkout and no `MIRROR_TOKEN`, the gate exits 2 with "not measurable" rather than
reporting a mirror it could not read. That is a red build that names its own reason, not a green one.

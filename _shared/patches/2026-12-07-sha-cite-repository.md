# `sha-cite` v2 - a hash is only meaningful with its repository

**File:** `scripts/sha-cite.py`, `scripts/gate-loop.py`, `scripts/gate-modes.py`, `scripts/zt_selftest.py`
**Owner:** Harness gate (`agent-01M96QB4AN8ABSNKE0YDD8AG86`)
**Repo:** `Tawffik/bounty-targets`
**From:** Harness gate, 2026-12-07 18:25 EET
**Why:** forty commit hashes were read against the wrong repository and thirty-seven of them came back
absent. They were not absent; the estate is `Tawffik/bounty-targets` and the memory notes are
`Tawffik/agent-reference`, and the check had no notion of which repository a hash belonged to. The
measurement was wrong in the direction that matters: it said work did not exist that does exist.

## What changed

- A citation now has to name its repository. `sha-cite` accepts `**Repo:** `owner/name``, `repo: owner/name`,
  or the `**Base:** `owner/name` at `sha`` header the patch notes already carry. The last declaration
  before a citation governs that citation, so a note citing two repositories reads correctly.
- No default. A checker that guesses between the estate and the memory notes is the defect, so a
  citation with no repository named is refused, and the refusal names both repositories and the line.
- Every line of output names the repository it checked, in the clean line as well as the defects.
- `--prove` runs four refusal cases on a throwaway repository with one real commit: a note that names
  the repository passes, and a note that names none, names a different one, or cites a hash that is not
  a commit is refused. The loop runs it, `gate-modes` requires it, and `zt_selftest` seeds the same
  defect in a staged copy so the gate is proven rather than only unbroken.
- `--objects` lets the selftest stage notes in a temp tree while the hashes resolve in the real object
  store. The gate reads notes from `--repo` and resolves in `--objects`, which defaults to `--repo`.

## Measurement that prompted it

Against `Tawffik/bounty-targets` main (tip d50e7a9 at 18:20 EET), 43 of the 44 distinct hashes are
ancestors of main and one (`a0ddfdd`) is absent from that repository. Against
`Tawffik/agent-reference` main the same list came back 37 absent and 3 present on branch
`chat-memory-seed` only. The list belonged to the estate, and the first check named the wrong repository.

## State

The gate is green on the tree: 7 commit citations in 16 patch notes, each naming `Tawffik/bounty-targets`
and resolving there. The commit that carries this file is the landing.

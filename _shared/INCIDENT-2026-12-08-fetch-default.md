# Incident, 2026-12-08: a default harness run contacted third-party hosts

**What ran.** `python3 scripts/harness-run.py --repo .` at about 20:09 local, with no `--from` and no
`--only`. The chain's first link is `fetch`, and the runner's default was to start at the first link.

**What it did before it was stopped.** `scripts/zt_fetch.py --repo . --limit 0 --max-endpoint-hosts 25`
ran for roughly three minutes and rewrote three files in the tree:

- `programmes/aiven/subdomains.txt`
- `programmes/cloudinary/subdomains.txt`
- `programmes/gitlab/subdomains.txt`

It was killed at about 20:12, and those three files were reverted with `git checkout --` before anything
was committed. Nothing from that attempt is in any commit on `main`.

**Which hosts were contacted: not recorded, and that is a second defect.** The three rewritten files were
reverted without first recording what they had gained, so the tree cannot now say which hosts the fetcher
reached. The files named the programmes, not the hosts. If a scope question is ever raised about this
window, the answer is "three programmes' own sources were being walked and the added hostnames were
discarded", and that is weaker than it should be. The next incident of this shape records the diff
before it reverts it.

**Why it happened: the default, not the flag.** The runner's protection against a run reaching out was
`--from`, a flag a person has to remember. A default that reaches third-party hosts and a rule that lives
in somebody's memory is not a protection, and the estate has paid for that shape repeatedly.

**What changed, in the same commit as this file.**

1. `fetch` is marked `third_party: true` in `_shared/harness-links.json`, and
   `scripts/harness-run.py` will not start there by default: a run that names no links starts at the
   first link that stays inside the estate. A third-party link runs only when the run names both its
   links and a `--scope`. Checked: `--dry-run` with no arguments now starts at `data`.
2. `scripts/harness-scope-gate.py`, wired into the loop as `harness-scope`: a state file that carries a
   verdict for a third-party link, written by a run that did not name its links and its scope, is a red.
   Checked against a seeded state that says `fetch` PASS with `named_links: false`, and it refuses it.

**What this does not fix.** The fetcher itself has no notion of scope: it walks what the programme's own
sources list. That is the owner's to name, which is why the link is held rather than guarded.

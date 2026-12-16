# Unresolved references in the briefs, and who owns them

**What this is.** The path audit run on 2026-12-08 after lane 4 spent six hours working from its own description instead
of its plan, because its evidence file named a plan path that does not exist. Every backticked `*.md`, `*.tsv`, `*.json`,
`*.txt` and `*.py` reference in the 45 brief-shaped files - `programmes/*/lanes/*.md`, `programmes/*/LANES/*.md`,
`programmes/*/LANE-BRIEF.md` - was resolved against three bases: the repo root, the brief's own folder, and the
programme folder. Anything that resolved under none of them is here.

**Owned by the lifecycle lane and fixed in the same pass:** seven references in the six `programmes/aswatson/lanes/`
briefs that pointed at `05-lanes/`, `00-brief/`, `03-evidence/` and `04-reports/` - folders that exist under
`programmes/superdrug/` and not under `programmes/aswatson/`. Each now carries the `programmes/superdrug/` prefix.

**Not owned here, and carried with its owner so it stops being an open question.** Everything below is written by
`scripts/zt_harness.py`, which generates each programme's `LANE-BRIEF.md` from its `STATE.md`. The generator names
`KNOWLEDGE.md`, `ANOMALIES.md` and `FLOWS.md` whether or not the programme has one, so the brief of a programme without
those files reads as if it points at them. That is the generator's wording, not a lane's missing file, and the fix
belongs in the generator's template, not in 25 programme folders.

- **Owner: the harness gate lane**, `scripts/zt_harness.py` (the brief generator; the same lane that owns
  `scripts/zt_gate.py`). The inputs are `programmes/<programme>/STATE.md` and the ledger beside it.
- **The 51 remaining references** were that class: `programmes/<p>/KNOWLEDGE.md` and `programmes/<p>/ANOMALIES.md` for
  programmes that have neither, plus `FLOWS.md` and `scope.md` where the brief already says the file is absent.
  **Fixed on 2026-12-08 in `scripts/zt_harness.py`.** The generator now writes a path in backticks only when it
  resolves against the repo root, the brief's folder or `programmes/`; the absence sentences name the document in
  plain text, `KNOWLEDGE.md`, `ANOMALIES.md`, `SYSTEM-MAP.md` and `FLOWS.md` are named only when the folder has
  them, and anything quoted from `STATE.md` or the index keeps its words but loses the mark that claims the file is
  here, with the brief saying once, at the end, which names did not resolve. Re-run of the audit over the 26 compiled
  briefs: 0 dangling references, down from 51.
- **One of them is a real broken pointer rather than a conditional name:** `programmes/okx/LANE-BRIEF.md` line 41 cites
  `findings/aptos-v2-feepayer-verifier/DUPECHECK.md`, and that folder does not exist. The finding's real files are
  `programmes/okx/recon/APTOS_V2_FEEPAYER_VERIFIER.md` and `programmes/okx/recon/poc/aptos_v2_feepayer_*`. **That line
  is quoted from okx's own `STATE.md`, so the generator cannot correct the path, only stop claiming it exists:** the
  brief carried the sentence in plain text and a line naming it as not in this tree. **The pointer itself was corrected
  on 2026-12-08** in `programmes/okx/STATE.md` line 86: the path now reads `programmes/okx/recon/APTOS_V2_FEEPAYER_VERIFIER.md`,
  which is the file that exists, with the sentence's meaning unchanged. It was a factual correction to a path, not a
  judgement about okx's findings.
- **Two briefs were deleted on 2026-12-08, by decision, and this is the record of it.** `programmes/intigriti/LANE-BRIEF.md`
  and `programmes/mcp/LANE-BRIEF.md` sat in folders with no `STATE.md`, so the compiler never visited them and no
  generator would ever update them: each was a document that had begun drifting the moment it was written, and a folder
  with no `STATE.md` has not been set up as a programme. Both are removed, and with them the last four references in
  this file - the audit over the generated briefs now reads 0. If either target is revived, writing the `STATE.md` is
  the first step and the brief comes out of it. `scripts/zt_gate.py` keeps a warning on any folder that holds a
  `LANE-BRIEF.md` and no `STATE.md`, so the next person to add one is told at that moment rather than at the next audit.

**A matrix per brand, which does not exist yet.** The MTA-STS hosts on `superdrugmobile.com` and `savers.co.uk` are
documented in `programmes/aswatson/04-evidence/preprod-exposure-2026-12-07.md` section 8 and are not rows in
`host-matrix-2026-12-07.tsv`, because that matrix is `superdrug.com` only. If the register expects one matrix per
brand, the missing two are a real gap and not an oversight of that run: **owner is whoever owns the host list of
record** (`programmes/aswatson/HOSTS.md` and its matrix), with the measurements already in hand from lane 4.
Recorded here rather than dropped, because a host that is measured and not written into the matrix is a host the
next lane re-measures.

## The two chain registers cannot be joined, so they cannot be checked against each other

`programmes/superdrug/CHAINS-2026-12-07.md` numbers its chains 1-11 and closes 1, 4, 6 and 8 (6 as a negative).
`SYSTEM-MAP.md` section 5 carries C1-C14 and C41 with its own dead list. Nothing maps one id space onto the other, and
they are not even the same size, so no check can compare them. C11 was the only disagreement anyone found, and it was
found by hand, because it was the one place where the same claim was written in both registers.

That will not happen twice. Two ways out, one owner:

- write the mapping once, as a table both registers cite, and let a check run on it; or
- declare the two sets different: `CHAINS` keeps the numbered plan, the map's C-ids stay its own taxonomy, and neither
  file claims to enumerate the other's closures. A C-id closed on the map and a chain open in `CHAINS` is then not a
  disagreement, and the reader is told which register answers which question.

**Owner: the chains lane (lane 6), which is unstaffed as of 2026-12-08** - create one before a session, per
`programmes/aswatson/lanes/06-chains.md`. Until then, treat a closure in one register as unverified in the other: the
two files were reconciled by hand on 2026-12-08 (patch21, patch24), and a hand reconciliation is not repeatable.

**How to re-run the audit.** Extract the backticked filenames from the 45 briefs, resolve each against the repo root, the
brief's folder and the programme folder, and print what resolves under none. The seven fixed here are the only ones that
were a hand-kept brief pointing somewhere wrong; the rest are generated.

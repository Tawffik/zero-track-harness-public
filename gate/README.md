# The report gate

One gate, two arms, one enforcement point. `scripts/report_gate.py` is the gate; ARTEX calls it
from `report/gate.go` before a finding's report is written.

- **Shape arm.** The nine mandatory sections of ARTEX's reporter prompt (`agent/promptcatalog.go`,
  `ReporterDefaultPrompt`), plus what a triager rejects on sight: two findings in one report, an
  unfilled template, evidence that is not quoted, steps that are not steps, a fix that is not a
  fix, an impact with no number. Nothing here is bound to the production standard: that document
  governs frames, holds and narration, not a bug report's quality.
- **Duplicate arm.** `scripts/dupe_gate.py`, called, never reimplemented. The gate also fails when
  dupe_gate.py did not walk the folder it was asked about, because an exit 0 over a tree it never
  read is the vacuous pass this arm must not accept.
- **The row.** Every run stores one row per report in `gate/report_gate.sqlite3`: each check by
  name with its pass or fail, the verdict, and dupe_gate.py's closing line. `--audit` fails when a
  report on disk has no passing row for its current bytes.

```
python3 scripts/report_gate.py --root . --report programmes/a/findings/c/REPORT-1.md --check
python3 scripts/report_gate.py --root . --check
python3 scripts/report_gate.py --root . --audit
```

Exit 0 pass, 1 refused, 2 could not run. A refusal names every check that failed.

## Wiring ARTEX

`ARTEX_ESTATE_ROOT` arms the hook. With it set, `update_finding_report` writes the candidate folder
and the reporter's `DUPECHECK.md`, runs this gate, and refuses the save when the gate refuses. The
reporter passes `programme`, `candidate`, `dupe_disclosed`, `dupe_own`, `dupe_verdict` and
`dupe_sources`; with no `dupe_verdict` no `DUPECHECK.md` is written at all, and dupe_gate.py refuses
the report by name.

## Fixtures

`gate/fixtures/` holds the three runs the item is accepted on: a report with `## Measured impact`
deleted, a finding folder with no `DUPECHECK.md`, and a complete report that passes.

## Limits

An interface that says a thing is ready is not evidence that the operation will succeed: GitHub's
uploader staged this very file, listed it, enabled its Commit button, and then answered the POST
with HTTP 400. The verification is the bytes fetched back from the committed path and compared by
hash, never the enabled button, the staged filename or a green checkmark.

Two operational facts from putting these files in through the web editor, for whoever does it next:

- The editor fill fails above roughly 180 KB with "context deadline exceeded". A file that size has
  to go in another way.
- The paste route double-inserts unless the whole document is selected first: 182,572 bytes became
  365,027, and the doubled file looked plausible enough to commit. Select all, then paste.

And the rule for a mismatch, as corrected: do not leave the tree worse than you found it. Either
restore it and stop, or correct it and prove the correction with a fresh clone and a build. A wrong
commit followed by a right one that compiles beats a deletion that leaves the repository broken.

# _shared

The parts every programme folder uses.

- `BUILD.md` - what we are building, the state of each link, and the measured results.
- `START-HERE.md` - the boot file: read order and paths, for a session that remembers nothing.
- `FAILURE-LOG.md` - every breakage we have had and the guard that prevents it.
- `LANDING-ROUTES.md` - the routes a patch takes into a repository, the one that needs neither a checkout nor a credential, and the pin every landing carries.
- `ACCOUNTS.md` - which accounts exist and where their mail lands.
- `TARGET-SPINE.md` - the ten targets we work, with the criteria and the gap where they are not chosen.
- `METHOD-ADDITIONS-2026-12-06.md` - what was added to the method on 6 December.
- `AI-SURFACE-CLASSES.md` - the AI surface as its own class.
- `INDEX-LANE.md` - the index lane's own record: what it owns, the weakest point it named, and how it was closed.
- `RESEARCH-SKILL.md` - the research skill: how to search, judge and choose, the one scoring scale, and the one-line drop
  record every lane leaves behind (rule 19).

- `REVIEW.md` - the review: the five questions, answered with a number or a path on every line. The single source for the verdict; the Notion page is a view of it.
- `scope-schema.md` - what goes in `scope.md`, and where the machine-readable authority lives.
- `templates/STATE.md` - the state file: eight headers, same shape everywhere.
- `templates/DUPECHECK.md` - the duplicate check that has to exist before any work on a candidate.
- `templates/provenance.md` - the line every folder carries.

- `dec-credit-plan/` - the cross-programme plan for one credited advisory ID, and the route material behind it.
- `findings-ledger.jsonl` - the old state ledger, three lines only; the finding folders are the record.
- `FINDINGS.tsv` - the live findings ledger: one row per finding a lane asserted as a true positive, appended forward from 2026-12-15, with `strength`, `proof_level` and `status` on every row; `scripts/findings.py` turns it into the strength/proven/accepted line. It is not the submission ledger - `submissions/LEDGER.md` owns what was sent.
- `VOICE-TRANSCRIPTS-2026-12-06.md` - his voice notes of 6 December as transcribed. Blocks 1-26 are keyed by the audio file name, blocks 27 onward by the Telegram message id; the file name is also given on each block, so a quote traces to one file either way.

The method itself is not copied here: `Tawffik/hunt-method-layer` holds it (`hunt-method-layer-v1.2.md`), and
`programmes/<slug>/notes/` records how one programme was actually worked.

**The lane model is the standing method for any new target: `LANE-MODEL.md` in `Tawffik/hunt-method-layer`.**
Seven phases in a fixed order, nine lanes with one owner each, the handoff format between lanes, the lifecycle
table with its closed status vocabulary, and the rules that came from failures on a live programme. A new
engagement is assigned from it, and it sits beside the owner rules and the transport recipe rather than inside
any one programme folder. https://github.com/Tawffik/hunt-method-layer/blob/main/LANE-MODEL.md

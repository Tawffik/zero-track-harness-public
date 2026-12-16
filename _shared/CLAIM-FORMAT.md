# The claim file — how a lane's proven row reaches the queue without a human

The loop can carry a candidate from intake to a gated queue row on its own. It cannot carry one to `ready`,
because `class`, `bar` and `attacker_win` are a lane's reading of evidence the lane holds. The loop has no
page content and no account, so it writes those three cells empty and stops.

The claim file is the one input that closes that gap. A lane that has proved something writes:

```
programmes/<slug>/claims/<id>.json
```

```json
{
  "id": "AV-3",
  "programme": "aiven",
  "asset": "api.aiven.io",
  "class": "authorization",
  "impact": "one sentence: what an attacker gets, in the programme's own terms",
  "bar": "yes - the clause or page that sets the bar, or 'no - what is missing'",
  "attacker_win": "yes - what they obtain that they could not obtain otherwise; measured: the request, path, replay or count that shows it",
  "control": "same actor <X>; <the sanctioned path>; <the request that produced it>; returned nothing",
  "basis": "knowledge: <path under _knowledge/> row <row id>; lesson: O-<id> - how this candidate differs",
  "evidence": "programmes/aiven/findings/<folder>/REPORT.md",
  "lane": "the lane that proved it",
  "date": ""
}
```

Rules, and they are the repo's rules, not the loop's:

1. **The lane writes it. The loop only copies it.** `scripts/zt_triage.py` reads every
   `programmes/*/claims/*.json` on each run and appends a `ready` row to `submissions/_QUEUE.md`. It never
   edits a claim, never fills a missing cell and never invents one: a claim missing `id`, `programme`,
   `asset`, `class`, `impact`, `bar` or `attacker_win` is skipped and the stage line says which key was
   missing.
2. **The gate decides, not the loop.** `scripts/ahead.py` runs after the copy, and a `ready` row whose class
   is killed by the programme's own published clause, or whose `bar`/`attacker_win` does not stand up, turns
   the run red. A red run records nothing, so a bad claim cannot enter the queue quietly.
3. **`ready` is not filed.** It means "we intend to file it". Filing is the owner's step, always (rule 1).
4. **`date` carries a date only when a source gives one** that gates the row, never today's date.
5. **A duplicate is skipped.** A claim whose programme and asset already sit in `submissions/_QUEUE.md` is
   ignored, so a lane can leave its claim in place across runs.

6. **The four declarations, added 2026-12-10.** A claim that lands as `ready` has to carry an `attacker_win`
   naming what the attacker obtains that they could not obtain otherwise and the measurement that shows they
   obtain it, a `control` naming the same actor refused through the sanctioned path with the request that
   produced the nothing, and a prior-art search in the draft folder's `DUPECHECK.md` covering the programme's
   published reports and its own prior answers. `scripts/ahead.py` refuses a `ready` row that cannot make all
   four, by name, and a refused row turns the run red - so a claim written without a `control` does not land
   quietly, it lands as a refusal that says which declaration is missing. Two submissions died in three days
   for want of these cells: a duplicate of a published report whose win was nil, and a behaviour the programme
   had already reviewed and called intended. `python3 scripts/ahead.py --prove` replays both, and the proof
   fails if any of the four checks is removed. The fourth is `basis`: the `_knowledge` row the candidate is built
   on, named by file and row, and the dead submission in `submissions/OUTCOMES.md` it is not repeating, with how
   it differs where that class on that surface is already there. `scripts/zt_triage.py`'s key list does not carry
   `basis` yet, so a claim written without one still lands as a `ready` row - and the gate refuses it on the next
   run, by name.

Tested end to end on 2026-12-07 with a throwaway claim: the row landed as `ready`, `ahead.py` returned PASS
for it and exit 0 for the queue.

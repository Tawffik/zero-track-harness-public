# EVIDENCE-RULE.md — a derived field names its primary source

A rule learned the expensive way on 2026-12-12, written down so it can be repeated instead of re-argued.

## E-1 — a derived value carries the record it came from, not the file that repeated it

Any field a generator or a person writes that is **not** read directly off a primary record must carry, in the same row:

- the **primary record's identifier** — a ticket number, a message id, a page URL with the date it was read — and
- the **date it was read**.

A value read directly off a primary record carries the same two things. There is no field that carries neither.

**The one-line test:** if this number is wrong, what would I open to prove it? If the answer is the file the number is written in, it is not a source.

## What went wrong, because the rule is easier to keep with the incident attached

`radar/ACCOUNT-STATE.json` recorded HackerOne `filings_available: 3`. That number was not read off HackerOne. It was inferred from a sentence in `_shared/ACCOUNTS.md` that describes HackerOne's *allowance* — every account gets three trial reports — and the allowance was written down as *capacity*.

Two things then happened, and the second is the one this rule exists for:

1. The reasoning travelled. My sentence ("Signal is blank and HackerOne grants three trial reports in total") was read into `radar/radar_board.py`, which regenerated `radar/board.json` with it.
2. The generator then looked like a second source. Reading the board afterwards produced a record that *agreed* with mine — two documents, one guess. The primary record, support ticket 696805, said the opposite: all three spent, account blocked until 2027-02-18, support will not attach reports manually.

A derived field that names its source would have failed at step one, because the source for "3 available" would have had to be a ticket or a page, and neither said 3.

## E-2 — a script that provisions writes its own teardown, in the same script

**From the estate's own cleanup problem, 2026-12-12.** Two assets survived the run that made them, for one reason: the
cloud name and the key pair lived in a lane's notes rather than in the program that created them, so nothing could
destroy them once the process ended.

**The rule.** A script that provisions a cloud writes the cloud name it received and a destroy-by-prefix call into
itself, and runs the teardown on every exit path - success, refusal and crash. The credential then never has to outlive
the process, and an asset that outlives its run is a defect the script can be read for rather than a memory someone has
to keep.

**The one-line test:** if this script is killed now, what destroys what it made? If the answer is a person, the script is
unfinished.

## E-3 — a control taken after the conclusion, not only before it

**Measured, 2026-12-12.** A control taken before a conclusion tests the observation; a control taken after it tests the
conclusion. On Cloudinary the difference was two rows drawn from too few samples, both wrong: four requests showed one
edge serving and the other refusing, and thirteen later showed both edges serve the host and which one answers moves.
Two reads of the same shell gave 2,253 and 2,553 bytes, and the cause was the client.

**The rule.** Re-run the control after the conclusion and record both runs. It costs one request, and it is the only
thing that catches a generalisation made from a single moment. The measurements are in `_shared/ESTATE-RULES-2026-12-12.md`,
Rule 3.

## E-4 — a measurement carries its client and its host's grammar

**Measured, 2026-12-12, two traps in one day.** On a host that negotiates content the same URL is several objects: one
delivery URL answered 38,161 bytes for `image/avif`, 46,116 for `image/webp` and 87,162 for `image/jpeg`, every response
carrying `vary: Accept,User-Agent`. And a status code means what that host's router says it means - a `404` on
`api.cloudinary.com` is bad version, bad path and bad verb alike, while on `api.aiven.io` the router's own header is
what separates "no such route" from "the application answered".

**The rule.** A row that reports a size says which client asked, or says that it did not hold the client fixed. A row that
reports a status says what that host's grammar makes it mean. Neither travels to another host. The measurements are in
`_shared/ESTATE-RULES-2026-12-12.md`, Rules 1 and 2.

## What compliance looks like

In JSON, every row that answers a question carries the pair, and a derived value says what it was derived from:

```json
{
  "can_file": "no",
  "filings_available": 0,
  "evidence": "HackerOne Support, ticket 696805, 2026-12-10 13:20 EET: all 3 trial reports have been used and the account is blocked until February 18th",
  "checked_at": "2026-12-10T13:20:00+02:00"
}
```

In a Markdown table, the row carries an evidence column, and a cell whose evidence is another file in this repo says so — `derived from ACCOUNTS.md, which cites no ticket` is a defect, not a citation.

In a generator, a copied reason string must cite **both** the artifact it was copied from **and** that artifact's own primary source. A string that cites only the artifact it came from turns one guess into two documents.

## Where it applies first

- `radar/radar_board.py` → `submit_why`. The HackerOne rows should read ticket 696805 and the 2027-02-18 date, not "three trial reports in total".
- `radar/ACCOUNT-STATE.json` → every row already carries `evidence` and `checked_at`; the `hackerone` row now also carries a `corrections` entry saying what it said before and why.
- Any future board, matrix or count that answers "can we file" or "how many remain": those are the fields where a derived number reads like a fact and is acted on as one.

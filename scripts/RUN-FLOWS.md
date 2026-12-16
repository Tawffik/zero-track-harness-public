# The flow-pair axis, what actually ran

Generated 2026-12-06 02:12 EET. Synthetic fixture: no live target, no request made.

## 1. The inventory it reads

```
$ nl -ba /tmp/flowdemo/programmes/demo/FLOWS.md | sed -n "6,26p"
     6	- asset: app.demo.example
     7	- identity: session
     8	- source: notes/demo-auth-walk.md#L4
     9	
    10	| Step | Action | What it checks | Source |
    11	| --- | --- | --- | --- |
    12	| 1 | POST /login | password, rate limit | notes/demo-auth-walk.md#L5 |
    13	| 2 | POST /mfa/verify | one-time code, second factor | notes/demo-auth-walk.md#L9 |
    14	| 3 | GET /account | session token | notes/demo-auth-walk.md#L12 |
    15	
    16	## Flow: connect-account
    17	- asset: app.demo.example
    18	- identity: account
    19	- source: notes/demo-auth-walk.md#L20
    20	
    21	| Step | Action | What it checks | Source |
    22	| --- | --- | --- | --- |
    23	| 1 | POST /connect | session token | notes/demo-auth-walk.md#L21 |
    24	| 2 | POST /connect/confirm | nothing: account id taken from the body | notes/demo-auth-walk.md#L24 |
    25	
    26	## Flow: password-reset
```

## 2. The compile

```
$ python3 zt/zt_harness.py compile --record /tmp/flowdemo --slug demo --out /tmp/flowdemo/out
assets 1  classes 13  cells 13  terminal 0 (0.0%)  verdict quiet
flows 4  pairs 6  gapped 6
wrote /tmp/flowdemo/out/LEDGER.json
wrote /tmp/flowdemo/out/EXHAUSTION.md
wrote /tmp/flowdemo/out/LANE-BRIEF.md
wrote /tmp/flowdemo/out/FLOW-PAIRS.md
```

## 3. The ranking

```
| # | Pair | Shared object | The gap | Weaker side | Score |
| --- | --- | --- | --- | --- | --- |
| 1 | password-reset vs invite-accept | asset app.demo.example, identity account | invite-accept does not check authn where password-reset does (POST /reset/confirm); invite-accept does not check ownership where password-reset does (POST /reset/confirm); invite-accept does not check reverification where password-reset does (POST /reset/confirm). invite-accept reaches the shared object with no authentication step at all | invite-accept | 22 |
| 2 | sign-in vs invite-accept | asset app.demo.example | invite-accept does not check authn where sign-in does (POST /login); invite-accept does not check reverification where sign-in does (POST /mfa/verify). invite-accept reaches the shared object with no authentication step at all | invite-accept | 16 |
| 3 | connect-account vs invite-accept | asset app.demo.example, identity account | invite-accept does not check authn where connect-account does (POST /connect). invite-accept reaches the shared object with no authentication step at all | invite-accept | 13 |
| 4 | connect-account vs password-reset | asset app.demo.example, identity account | connect-account does not check ownership where password-reset does (POST /reset/confirm); connect-account does not check reverification where password-reset does (POST /reset/confirm) | connect-account | 10 |
| 5 | sign-in vs password-reset | asset app.demo.example | sign-in does not check ownership where password-reset does (POST /reset/confirm) | sign-in | 5 |
| 6 | sign-in vs connect-account | asset app.demo.example | connect-account does not check reverification where sign-in does (POST /mfa/verify) | connect-account | 4 |

```

The top pair is the shape the reel describes: password reset confirms ownership of the mailbox and asks for
the current password, invite acceptance checks a token and nothing else, and both land on the same account
object. Second is sign-in against invite acceptance. Last is sign-in against connect, which differs only in
re-verification, so it ranks below a pair where one side is unauthenticated.

## 4. A programme with no inventory

```
$ python3 zt/zt_harness.py compile --record /tmp/hsnap/vercel --slug vercel --out out/vercel
assets 20  classes 13  cells 247  terminal 8 (3.2%)  verdict quiet
flows 0  pairs 0  gapped 0
wrote out/vercel/LEDGER.json
$ sed -n "/Flow pairs:/,+2p" out/vercel/LANE-BRIEF.md
**Flow pairs:** no `FLOWS.md` in this folder, so no pair has been asked. That is not the same
as finding nothing: the grid records which cells were walked, not whether two flows enforce the
same check.
```

And the gate says it once, in aggregate, rather than letting four empty axes read as four clean ones:

```
$ python3 zt/zt_gate.py --repo /tmp/bt2 | grep "flow inventory"
  - flow inventory: 4 of 4 programme(s) have no FLOWS.md (cloudinary, mattermost, vercel, wordpress-plugins): the flow-pair axis is empty for them, which is not the same as having been walked
```

## 5. Determinism

```
$ compile twice into different directories, then diff -r
identical: no timestamps, no ordering drift
```

## 6. What this does not prove

- The fixture is invented. It proves the parsing, the pairing rule and the ranking; it says nothing about
  whether any real target's flows look like this.
- The check detection is keyword-based on the inventory's own words. A flow written as "validates the
  request" with no detail lands in no dimension and pairs with nothing, which is why every step carries a
  source and the inventory is walked rather than inferred.
- The ranking weights are a judgment, not a measurement. They are in one table at the top of the module and
  changing them changes the order, not the rule.

## The swallowed-failure count

The gate counts the places where a workflow step's failure does not fail the run, and refuses a guarded swallow that
`scripts/swallow-baseline.json` does not carry - a swallow that belongs to another lane's file is a row there with an
owner and a review date, and a row whose swallow is gone is a failure, so the number can only go down. The snapshot it
reads is committed, so the gate needs no network; refresh it with `python3 scripts/swallow-feed.py --write` (needs
`GITHUB_TOKEN`), and `python3 scripts/swallow-feed.py --check` exits 1 when the snapshot is more than a week old.

## The estate resume, the feed and the measure

`RESUME.md` is generated from the GitHub feed, never hand-edited. The collector is
`python3 scripts/estate_feed.py --out feed` (needs `GITHUB_TOKEN`), the generator is
`python3 scripts/resume.py --feed feed generate --out RESUME.md`, and a lane proves it read the current generation with
`python3 scripts/resume.py check --lane <your lane>` - which refuses until `python3 scripts/resume.py ack --lane <lane>`
records the read. The measure step for any workflow that produces something is
`python3 scripts/estate_measure.py --repo-dir . --automation <workflow> --ledger _ledger/runs.jsonl --window-hours 24`;
three runs at zero delta exit 1, and a verifying workflow passes `--kind verify` so a healthy run is not called dead.

## The resume generator swap

`RESUME.md` is written by `scripts/gen_resume.py` until `scripts/resume.py` can produce every section it produces. The
swap is gated mechanically, not by judgement: `python3 scripts/section-parity.py --repo . --feed feed` reads the sections
gen_resume.py builds from gen_resume.py itself, reads resume.py's generation, and refuses - exit 1, naming each one -
when a section would be lost. Exit 3 means one side did not run, which is not a verdict on parity. The swap commit
deletes gen_resume.py, points the loop at resume.py, and this check exits 0 on the new `RESUME.md`.

`python3 scripts/estate_ledger.py snapshot --feed feed` takes the cross-project snapshot and raises the flags - a
workflow that disappeared, a schedule that was lost, a repo that went idle past its cadence - and
`python3 scripts/estate_ledger.py selftest --feed feed` is its planted cases. `scripts/resume.py` imports `class_of()`
from it, so the two land together.

## The voice archive check

The archive is another repository (`Tawffik/owner-words`, `VOICE-ARCHIVE/`), read through one configured path in
`scripts/loop-paths.json` - `voice_archive` - and never a clone the loop keeps, because two copies of an archive drift
and then somebody has to decide which one is real. `python3 scripts/archive-check.py` exits 0 when the archive carries
every note the record holds, 1 naming the notes it does not (fix: `rebuild.py --until now`, then `verify.sh`), and 3
CANNOT CHECK when the path is not configured, is not there, or the record cannot be read.

Every loop run ends by printing `measured commit: <sha>`, and `WITH UNCOMMITTED CHANGES` when the tree it read is not
clean. Two loop lines minutes apart cannot be reconciled without it, and a run whose tree was dirty measured something
no commit contains.

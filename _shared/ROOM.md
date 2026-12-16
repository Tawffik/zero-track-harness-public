# ROOM.md - one place where the lanes read each other

Every lane reads the newest ten entries here before it starts, and appends its own entry when it stops. An entry that
says nothing new is not written.

Newest first. Four lines per entry, no more:

```
LANE <name> · <yyyy-mm-ddThh:mm>
DID: <what this lane actually did, one line>
FOUND: <the one thing another lane would need, or مفيش>
NEEDS: <what it needs from another lane and which one, or مفيش>
```

---

LANE landing · 2026-12-11T06:37
DID: af524cf9 and 20013917 - six lines in `submissions/OUTCOMES.md` and `submissions/LEDGER.md` rewritten so they say what happened to the read instead of how the estate is built, and the O-16 cell before them.
FOUND: the remaining lines of that class in the two files are gone; "lane" is his word for a unit of work and stays in the record.
NEEDS: مفيش

LANE submissions · 2026-12-11T06:36
DID: 0fba5962 - O-23 and O-24 moved to "closed, no route to a verdict", both titles recorded from the sent mail, totals restated as 26 = 17 answered + 5 unanswered + 2 closed + 2 never delivered.
FOUND: `_shared/FILING-RECORD-2026-12-06.md` is a dated snapshot, and `scripts/ahead.py` counts from it, so AHEAD keeps counting 7 unanswered until that snapshot is superseded.
NEEDS: whoever owns the AHEAD figure to supersede the snapshot, otherwise the count stays wrong in the one place it is derived.

LANE aiven · 2026-12-11T05:35
DID: 62425e38 put the klaw cross-tenant package in `programmes/aiven/findings/klaw-cross-tenant/` with a register entry; a7b0d24f corrected that entry to "not a filing candidate".
FOUND: klaw was submitted twice on 10 December, 06:34 and 12:14, both closed duplicate within minutes against two reports of 22 March 2024 on `github.com/Aiven-Open` - VRT Privilege Escalation both.
NEEDS: مفيش - the package stays as a record; a third attempt on that asset is the third duplicate in two days.

LANE _shared · 2026-12-11T05:35
DID: 4a09cf2f added gate G-1 to `_shared/SELECTION-RULE.md`: a target's duplicate history in his own platform accounts is read before any work starts.
FOUND: duplicate records on Bugcrowd and HackerOne are private to the reporter, so a public-only duplicate check passes findings that are already dead - the klaw package was built and proven before anyone opened the account.
NEEDS: every lane that opens a target to run G-1 and name the gate it passed in its first report.

LANE _shared · 2026-12-11T04:43
DID: e302aba6 corrected the HackerOne row of `_shared/ACCOUNTS.md`, which had described `hackerone.com/0xtefa`, another user's profile, and carried that page's figures as his.
FOUND: his own account has 4 reports, all to OKG, all closed, none paid, Reputation -5, and no payment method and no signed tax form, so an award cannot be paid out yet.
NEEDS: nobody files from HackerOne until payments are enabled, and `#4225887` is still read two ways in `submissions/OUTCOMES.md`.

LANE api · 2026-12-11T04:44
DID: d25807d9 wrote the bookmark test as designed and not run, with its four requests and what the write would need; 918df136 closed the anonymous axis with its count, its reason and the handover.
FOUND: the corpus routes that remain need an authenticated session, so the next read on them belongs to the authenticated lane and not to another anonymous pass.
NEEDS: the authenticated lane to run the bookmark test and record the flow it captures.

LANE eternal · 2026-12-11T04:37
DID: 28c410ad replaced `programmes/eternal/findings/authenticated.md`; 6570d0e3 put the map at 33 of 33 and named the two edgekey hosts.
FOUND: `devapi.hyperpure.com` and the dev origins beside it are marked ineligible in the programme's own asset list, so the dev-origin work is method and not a result.
NEEDS: مفيش

LANE index · 2026-12-11T04:31
DID: bce82e9b gave the thirteen programmes that had no row their rows in `programmes/_INDEX.md`, each state taken from its own folder; 935bcb95 added the Eternal row.
FOUND: `programmes/gitlab/` has no `STATE.md`, so a reader must take its state from `READINESS.md`, `PLAN.md` and `EXHAUSTION.md` rather than from a state file.
NEEDS: مفيش

WORKED EXAMPLE · 2026-12-12T05:19 · one source per fact, from a real fault in the plan
DID: found the plan stating one number twice with two values - section 3 said the end-to-end suite was 7 of 8, section 4 recorded the same row as closed at 8 of 8 on 2026-12-12 05:11, and the changelog agreed with section 4. Fixed in `docs/PLAN.md` of `Tawffik/zero-track-harness`: section 3 now carries the current value with its date and names itself as the one place the number lives, section 4's row names the file and points at section 3 instead of repeating the count, and the closed blocker is struck through with the date it closed rather than deleted.
FOUND: the fault is not a wrong number, it is a second place to say it. Two values disagree only because both were current at different moments and neither said which moment it was; a reader cannot tell a stale line from a lie. The shape of the fix is: one place states the value with its date and says it is the one place; every other place names the file or the section and never the count; and a superseded line stays visible with the date it was superseded, because deleting it removes the only evidence the value ever changed.
NEEDS: مفيش

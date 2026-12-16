# The dupecheck gate, and one more of the same shape

Written 2026-12-08. For `_shared/`, beside the identical-response rule.

This file exists because a submission-ready pack was built, hashed and called ready on 2026-12-08 for a Mattermost
finding the programme had already received and answered the day before. The finding was sound and the writing was
sound. The check that decides whether a finding is new was not closed, and the pack went ahead anyway.

It is written as a rule, not as a post-mortem, because the same failure is available on every programme in the estate
and only the trigger changes.

---

## 1. What happened, in the order it happened

- **2026-12-05.** A submission on Mattermost MBB, in his own Bugcrowd account, titled by the programme
  "Team member can post into a private channel they cannot read, as the webhook's owner". That is the write route:
  MM-1. Answered **Not applicable** on 2026-12-07.
- **2026-12-07.** A second submission on the same programme, marked **duplicate** by the triager. The report it
  duplicates is titled by the programme "IDOR in Playbooks Plugin allows unauthorized access to Private Channel status
  updates via getStatusUpdates API". That is the status-updates read: MM-3.
- **2026-12-08, evening.** A pack was built for MM-3, its evidence hashed, and it was reported ready. It was ready in
  every respect except the one that decides whether it should exist.

The estate held both facts and neither was in it. MM-3's row said "filing status unknown". MM-1's row recorded a
2026-12-06 filing by his friend on the friend's Bugcrowd account, which is transcript-backed and is not retracted here;
the 5 December submission in his own account is a separate record of the same route, and the two are not yet
reconciled. Either the route was filed twice, or one record has the date wrong. Both are recorded rather than one
being chosen.

## 2. The defect, quoted

`programmes/mattermost/reports/finding-3-status-updates-private-run/DUPECHECK.md` contradicted itself five lines apart:

- Line 18, in the source table: "its disclosed submissions are not listed to a reader who is not signed in, so this
  column is **not closed**. That is stated rather than papered over: a triager who finds a disclosed duplicate will
  have found it somewhere this check could not read."
- Line 23, under "What this means for filing": "**The duplicate column is closed** and the package meets the filing
  bar."

The true sentence is in a table. The false one is in the verdict. A reader acts on the verdict, which is why a
document that states its own limitation and then overrules it is worse than one that never mentioned the limitation.

## 3. The deeper cause, which the signed-out session only exposed

Filings on this programme happen outside the estate. MM-1 was filed, and the repo carried it as "not filed" until a
file was written to correct it. The 7 December submission is not in the estate in any form. So the dupecheck was
reading the only source that cannot contain the answer, Bugcrowd's *disclosed* list, which by design never shows an
undisclosed report, while the source that could contain it, our own filing record, said unknown.

`submissions/_SUBMITTED.md` already says an unknown filing status blocks a candidate the same way a filed row does.
The rule was written and not applied. That is the whole failure in one line.

## 4. The rules

1. **A dupecheck has two columns, and it is closed only when both are closed:** the programme's disclosed list, read
   signed in, and the estate's own filing record for that programme, read row by row.
2. **"Unknown" in our own filing record blocks a pack the same way a filed row does.** Not a caveat, not a risk note,
   a block.
3. **No pack is called ready while any dupecheck column reads open. A caveat is not a gate.** If a column is open the
   pack is unfinished, whatever else in it is complete, and the caveat section does not convert an unfinished pack into
   a finished one.
4. **A signed-out browser session is a blocker for the dupecheck, not a note.** Sign in, or report that the pack cannot
   be completed. It is not a limitation to work around by lowering the claim in a footer.
5. **A filing made outside the estate is recorded the same day, by whoever learns of it.** Every future dupecheck on
   that programme depends on that record, and the estate has now lost the same fact twice on one programme.
6. **The loop closes like this:** the two columns are read in order, the signed-in disclosed list first and our own
   filing record second, and the pack names the date each was read. A pack that cannot name both dates is not ready,
   however good the finding is.

## 5. Cost, plainly

An evening of estate work produced a submission-ready pack for a finding the programme had already answered. Nothing
was submitted, so no filing was spent twice and no duplicate went out under his name. That outcome was luck: his own
screenshots arrived before he clicked send.

What the pack contains is not wasted. The source proof at v2.13.0, the VRT path, the live programme facts and the
exclusion analysis are reusable the moment a route that is genuinely new turns up on this programme. What was wasted is
the thing he actually asked for, which was an evening that ended with something he could submit.

The failure was not the finding, and it was not the writing. It was that a check which said it was open was read as
closed, and that the estate's own record of what he had already filed said "unknown" while a duplicate was being built
on top of it.

## 6. The same shape, one day later

Recorded 2026-12-08, the same evening, after the dupecheck defect above was written up.

A second defect of the same shape turned up in `programmes/mattermost/reports/finding-2-private-run-read/`. Three
documents - `REPORT.md`, step 2 of `BUGCROWD-PACK.md`, and row S-002 of `submissions/_SUBMITTED.md` - asserted that the
by-id run read returns the text of status updates posted inside the private channel, with the author. It does not.
`StatusPost` is `id`, `create_at`, `delete_at`; the `status_updated` timeline event is written with the post id and the
subject account and no summary. Nobody had read the struct. The sentence was written once and then copied forward, and
each copy made it look better established than the last.

This is the same failure as the dupecheck, with a different subject. There, a limitation was stated in a table and
overruled in a verdict. Here, a claim was made in a report and never re-read against the object it described. In both
cases the estate trusted its own earlier prose more than the source.

The rule that covers both:

7. **A claim about what a system returns is read against the source before a pack rests on it.** For a response, the
   source is the struct or the captured body, never our earlier description of it. A sentence that has survived three
   documents has been copied, not checked, and copying is not a check. The test is one look at the type or the body the
   sentence describes, and it takes a minute.

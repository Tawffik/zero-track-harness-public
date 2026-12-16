# The weakest point in this lane, named

**The gap: every CLEAR the duplicate guard has ever printed was a lexical judgement wearing
the clothes of a verdict.**

The guard decides a candidate is clear by comparing tokens and asset names. Two things follow
from that, and both are bad:

- A duplicate described in different words reads CLEAR. The guard fails open exactly where it
  matters most, because the report that collides with something we already produced is the one
  that costs us standing with a programme.
- Every test of the guard so far was written by the person who wrote the guard, against fixtures
  built from the same vocabulary. A test suite that shares its author's blind spot cannot see it.
  "Five candidates CLEAR" was therefore weaker evidence than it looked: it proved the plumbing,
  not the judgement.

**What I closed, tonight.** A candidate whose asset already appears in the record, in the same
class, with too little shared wording to call a duplicate, is no longer CLEAR. It becomes
UNKNOWN-CLOSED with the reason spelled out: a reworded restatement looks exactly like this, so
the guard will not clear it on its own. That converts the most dangerous false CLEAR into a
person's question, which is where it belonged.

Demonstrated, same fixture, before and after:

```
before:  CLEAR   reworded-registry: checked 9 record rows and 6 submitted rows
after:   UNKNOWN-CLOSED   reworded-registry: the same asset is already in the record but no row
         shares enough wording to call it a duplicate or to clear it - a reworded restatement
         looks exactly like this, so the guard will not clear it on its own
```

I deliberately did not widen it to "same asset, any class". That version blocked the Aiven Valkey
candidate because an unrelated authn claim mentioned the same host, and a guard that blocks
everything on a popular asset teaches lanes to write overrides, which is the failure this rule
exists to stop.

**What is still open, and why it is blocked tonight.**

- The guard still cannot read meaning. A reworded duplicate in a *different* class, or on a
  different host name for the same service, still reads CLEAR. Closing that needs an embedding or
  an LLM pass over candidate against record, and it needs to be deterministic enough that the same
  two files always give the same verdict - that is a build, not a patch, and I would not ship it
  tonight.
- The test corpus is still mine. The honest fix is to seed the fixtures from the record itself:
  take the five produced reports and the two Mattermost ones, reword them mechanically, and assert
  the guard blocks them. That turns my fixtures into the estate's fixtures.
- Nobody has yet run the guard against a candidate we *know* is a duplicate, because no such
  candidate exists in the folders. The first real test of this guard will be the first time it
  says DUPLICATE about something real, and until then its DUPLICATE path has only been exercised
  by fixtures I wrote.

## The defect that taught the most, added 2026-12-06

Three parser defects found in one evening, all the same shape:

1. Candidates were compared against the other candidates in their own folder, so two unrelated
   candidates "duplicated" each other.
2. A claim's asset was read out of the cell name (`aiven · authn`) instead of out of the row, so a
   host that appeared only in the evidence never matched.
3. The alias parser reused the claims row reader, which requires four cells. Every alias row has
   three, so every alias was silently dropped and the file read as empty.

The third is the worst and the lesson is general: **a silent parse failure that produces an empty
input is indistinguishable from a declaration that was never made, and the output is confident.**
The guard said "no aliases" when the truth was "aliases present, unreadable". From here, a parser
that drops rows prints the count it dropped, and a file that parses to zero rows is reported as
`PARSED ZERO` rather than as absence.

## The record had no content in the only column that matters, added 2026-12-06

Counted over the estate at commit 099b4fb: **7 programmes hold findings, and 0 of them have an
ALIASES.md.** Vendor-word matching is therefore not working anywhere, not because the parser is
wrong this time, but because nobody has declared what the vendor's products are called. Parked by
the owner's decision: it gets done for the two live targets first, and the count stays here so the
next person does not rediscover it as a surprise.

The same evening found the larger version of that hole. `submissions/_SUBMITTED.md` held five rows
whose `what` cell was a title (`report produced - Mattermost (first)`). A title has no mechanism,
no asset and no vocabulary in common with a restatement, so the guard's entire submissions history
was empty in the column it matches on. Every reworded duplicate of a finding we had already produced
came back CLEAR. The guard was not wrong about the rows; it had nothing to read.

Fixed by writing the finding into the cell, out of the report, for every row the estate can support.
Three rows could not be supported and are marked MISSING-TEXT rather than reconstructed from their
titles:

- S-013 and S-014 (the two closed Superdrug submissions) have no report and no evidence in the
  estate, only the programme's close reason.
- S-015 has a code and an outcome and nothing else.

**The general rule this adds:** a record row is only history if it carries the mechanism. A row with
a title is a receipt, and a receipt cannot block a duplicate. Any future row type that the guard
matches on must carry the same three things a candidate does - asset, class, mechanism - or the
guard should refuse to count it rather than silently count it as empty.

## Two matching defects the replay exposed, added 2026-12-06

Running the reworded variants against the repaired record found two defects that no fixture had:

1. **Precision on a shared host.** Two shared tokens plus the same site was enough to match. On
   `api.superdrug.com`, where the record holds seven findings, a loyalty-search variant matched the
   configuration-disclosure row on the words `returns`, `same` and `sap`, and four other rows too.
   The verdict was right and the reason was noise, and a wrong reason on a block is what teaches
   lanes to distrust the guard. Fixed by discounting tokens that most of a host's rows carry: a
   token shared by more than 40 percent of a site's rows, and by at least three of them, is not
   evidence. Wrong rows named per catch fell from 1.4 to 1.0, and the correct row is named every
   time.
2. **A candidate that IS its own record row.** Once aiven and wc-vendors had submission rows
   pointing at the report in their own folder, the guard called them DUPLICATE and blocked the
   lanes that own them. That is a false block of exactly the kind that manufactures overrides. New
   verdict `SELF-RECORDED`: not blocked, with the next step named (filing, not writing). It keys on
   the row's file path landing inside the candidate's own folder, so a lane cannot clear a real
   duplicate by pointing at itself in prose.

## The fetch link is one source away from failing quietly, added 2026-12-06

The first scheduled run fetched six roots and committed 2,039 subdomains and 392 endpoints. It also
showed the weakness in the same run: crt.sh, the primary certificate-transparency source, failed on
every single root - timeouts and 503s - and certspotter, the fallback, carried four of six. Two
roots returned nothing at all, and their files exist only because an earlier attempt got through.

That is the shape this whole page keeps finding: a link that returns zero looks exactly like a link
that is working on a quiet day. The fetcher exits 2 when every source fails for every target, so a
total blackout is loud. A partial blackout is not loud, and partial is what happened.

Next, in this order: a third CT source, then exponential backoff with a retry per root, then a log
line that says how many sources answered per root so a partial night is visible in the log rather
than only in the files that did not grow.

## The close-out, 2026-12-09: what is green, and every gap that is still open

The chain itself is finished: run `20261209T065033Z` at 2026-12-09T06:50:33Z on `cec54c38`, 11 of 11 links PASS,
nothing held back, `fetch` attempted under the cloudinary scope (`_shared/HARNESS-STATE.md`). A finished chain is not a
finished harness, and these are the gaps that survive it. None of them is a document that could be written today; each
one is a build, and the reason it is not built is the line under it.

- **The duplicate guard still cannot read meaning.** A reworded duplicate in a different class, or on a different host
  name for the same service, still reads CLEAR. Open: closing it needs an embedding or an LLM pass that is
  deterministic enough that the same two files always give the same verdict. A judge that answers differently on two
  runs is worse than the lexical guard, because a lane cannot tell a real CLEAR from a coin toss.
- **The test corpus is still the guard author's.** Open: the honest fix is to seed the fixtures from the record - the
  five produced reports and the two Mattermost ones, reworded mechanically - and assert the guard blocks them. That
  turns my fixtures into the estate's, and it is a corpus build rather than a patch.
- **The DUPLICATE path has only ever been exercised by fixtures.** Open, and nothing closes it but a real candidate:
  no folder holds one we know is a duplicate, so the first real test of that path will be the first time it says
  DUPLICATE about something real.
- **Four chain links declare no artifact, so they are judged on exit code.** `queue`, `hunt`, `report` and `dupe` - the
  one rule the runner exists to refuse. Open: each of the four has to write its own verdict line to a file the runner
  can hash. That is four scripts and four selftests, and faking an artifact would be worse than the gap.
- **The `report` link's rule is unproven by artifact.** It refuses a candidate whose proof does not replay, and it
  writes nothing, so the run records exit 0 and no evidence. Same fix as above, and it is the single most valuable one
  in this list: it is the rule that decides whether a report survives triage.
- **Two gates have no seeded refusal.** `knowledge-catalogue` and `pushed-ref-clean`, of 43 gates; 41 carry one. Open:
  `pushed-ref-clean` would have to push a broken commit to prove itself, and `knowledge-catalogue` needs a case that
  plants a catalogue row with no file. Named rather than counted as green.
- **`scope-gate` is advisory and reads FAIL on a clean tree.** `litellm` has no scope page (its own
  `SCOPE-REFUSED-2026-12-09.md` records why: no programme page is served under that slug), and the gate's own line also
  carries `tiktok` and `theperfumeshop` host-not-in-scope rows. Open, and not this lane's data: it is a programme
  record question, and the gate is right to say so on every run.

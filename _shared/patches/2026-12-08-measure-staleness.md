# Patch: MEASURE.md's opening claim is false against the tree, 2026-12-08

I wrote this file and then promised main I would either substantiate a staleness I suspected in it or withdraw the claim.
This substantiates it. The opening paragraph says nothing in the table has been observed, and that no lane has worked a class
against a target we hold since the files were written on 2026-12-08. Two class rows in `PRIMITIVES.md` are runs of ours
against targets we hold, and both landed before this file did:

- **C61**, SSRF, from our own run: a caller-named host reached `169.254.169.254`, the service was built, and the row records
  reach proven with exfiltration not shown because the two runs shared a host network.
- **C62**, authz on a merchant admin API, from our own run on a Shopify dev store: `Tested against` and `Result` are both
  populated, and the result is refusals at zero permissions and 403/401 from a non-member org owner.

The absolute claim is wrong in the direction that matters for this file: it tells a lane there is nothing on the tree to
compare an attempt file against, when two classes already have a run with a recorded outcome. The correction keeps the point
of the table, which is that no attempt file exists and the third column is what one would have to show, and moves two `Today`
cells from `nothing yet` to what is actually there. Neither C61 nor C62 is an attempt file in this directory's sense, and I
say so rather than counting them as the measure having moved.

The first block's anchor is three lines as they appear in the file, line breaks included, because the sentence wraps there.

Read at HEAD on 2026-12-08, 23:40 EET. Not applied by the lane that wrote it.

```
file:      _knowledge/classes/knowledge/MEASURE.md
anchor:    Nothing in this table has been observed yet. No lane has worked a class against a target we hold since these files were
written on 2026-12-08, so every row's answer to "how would we know" is **nothing yet** until an attempt file exists. The
third column is what that file would have to show.
replace:   No attempt file exists under this directory yet, so seven of the nine rows in the `Today` column read **nothing
yet**. Two rows are not blank, because runs of ours landed in `PRIMITIVES.md` before this table was written. C61 is an SSRF
run against a managed data service where a caller-named host reached `169.254.169.254`, and the row records reach proven
with exfiltration not shown: that is the destination named with its outcome, and the listener is still unrun. C62 is an
authz run against a merchant admin API where both surfaces refused at zero permissions: that is the owner-side half of the
IDOR row, and nothing crossed. Neither is an attempt file, so the shape of this table has not changed. What changed is that
two rows point at where their evidence is instead of at nothing. The third column is still what an attempt file would have
to show.
why:       two rows in this table have an observation on the tree from our own runs, and a claim that nothing has been
           observed reads as permission to skip comparing an attempt file against them.
```

```
file:      _knowledge/classes/knowledge/MEASURE.md
anchor:    | SSRF | A listener on the fetch parameter before any internal address, so a report never rests on a refused destination | The attempt file carries the listener hit, or a uniform refusal with the destination and both encodings named | nothing yet |
replace:   | SSRF | A listener on the fetch parameter before any internal address, so a report never rests on a refused destination | The attempt file carries the listener hit, or a uniform refusal with the destination and both encodings named | C61: destination reached, exfiltration not shown, no listener |
why:       C61 is an SSRF run of ours with the destination and its outcome recorded; the listener half is still unrun, which
           the cell now says instead of claiming nothing exists.
```

```
file:      _knowledge/classes/knowledge/MEASURE.md
anchor:    | IDOR and admin panels | Two accounts and one object, both requests in the same minute, before any enumeration | The `Result` names the owner-side control and the second account's refusal, with both request ids | nothing yet |
replace:   | IDOR and admin panels | Two accounts and one object, both requests in the same minute, before any enumeration | The `Result` names the owner-side control and the second account's refusal, with both request ids | C62: refusals only, nothing crossed |
why:       C62 is an authz run of ours that produced the owner-side refusals; nothing crossed, so it is the refusal half of
           the row and not a finding.
```

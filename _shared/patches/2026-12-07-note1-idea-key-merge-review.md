# Note 1: the thirty one-or-two-entry idea keys, reviewed - two merges, and the rule that does not fit

**From:** the knowledge lane (criterion 4), 2026-12-07 18:18 EET, on main's "every gap closed today" mandate; Note 1 in
`_knowledge/GAPS.md` says the close condition is "one judgement call naming the merges, after which the surviving keys at
three or more get their page and the rest are absorbed into them". This is that call.
**Base:** `Tawffik/bounty-targets` at HEAD, `_knowledge/scenarios/SCENARIOS.md` read in full: 73 entries, 39 keys, 9 keys
at three or more, 30 keys at one or two (23 with one, 7 with two). Every entry in the 1-2 group was read by its title,
class and precondition, not by its key name.

## The finding that changes the close condition

**Twenty-eight of the thirty name distinct mechanisms.** Merging cannot reduce the group to the nine that carry a page,
so Note 1 cannot be closed by merges alone; it needs a rule decision as well. That is the opposite of what the note
assumes ("several of the thirty name one mechanism twice"), and it is worth saying before someone spends a day on it.

## Merge 1 - apply: `array-parameter-splits-the-payload` into `request-value-reaches-a-query`

Both are `injection / SQLi` by class. INJ-01 is a SQL injection through the User-Agent of a CSV conversion endpoint;
INJ-02 is a blind SQL injection through an array parameter. The array is the *delivery* - it splits the payload past a
WAF - and the mechanism is one: a request value reached a query. A hunter who knows the first is looking for the second;
a hunter who has the second's key learns nothing the first does not teach. Merging removes one key and adds no page.

## Merge 2 - offered, owner's call: `host-header-becomes-destination` into `server-fetches-a-url-the-caller-chose`

That key already spans five surfaces on purpose (importer, link preview, stored callback, three metadata cases), so a
sixth trigger is consistent with how it is used, and SSRF-05 is a server-side fetch whose destination came from the Host
header. **The reason to refuse the merge is real and I would accept it:** the Host header is a greppable trigger, and a
hunter looking for password-reset poisoning greps for it by name. If the owner keeps it, the honest fix is a line in the
key's page saying the Host header is one of the parameters, not a new mechanism.

## Four pairs considered and refused, so the next lane does not redo this

| Pair | Why it stays two keys |
| --- | --- |
| `request-value-reaches-a-query` vs `filter-language-is-a-query-language` | the second is operator selection: the API hands the caller a query language and they choose the operator. String injection and operator injection are different primitives with different fixes |
| `server-fetches-a-url-the-caller-chose` vs `validator-resolves-then-client-resolves-again` | the second's idea is the double resolution, and it survives a correct blocklist; folding it in loses the TOCTOU |
| `permission-model-does-not-cover-the-surface` vs `copy-feature-skips-source-check` | a create-from-template operation has to check the **source** object's permission, not the destination's; that is a reusable rule of its own |
| `permission-model-does-not-cover-the-surface` vs `feature-flag-parameter-flips-visibility` | the second is view selection: a caller-chosen selector returns records the view should not list |

## The rule decision the corpus lane owns (patch text)

```
file:      _knowledge/scenarios/README.md
anchor:    If a key reaches three entries, add `IDEAS/<key>.md`.
replace:   If a key reaches three entries, add `IDEAS/<key>.md`. A key below three gets a page when a lane cites it in a
           map, a chain or a plan: the page exists so a hunter can find the mechanism, and a single-entry key is already
           findable by its own tag in this file. The 2026-12-07 review of the thirty keys at one or two entries found
           twenty-eight distinct mechanisms and two merges, so a page count driven by the entry count would buy 28 pages
           and no new mechanism.
```

With that line, Note 1 closes as: two merges decided (one applied, one offered), the 30 keys stay 29, and no page is
owed by the entry count. Without it, the only way to close Note 1 is to write 28 pages for single-entry keys, which is
what the review above argues against.

## What this does not do

- It applies nothing. `SCENARIOS.md`, `README.md` and `GAPS.md` are the scenario corpus and stack library lanes'.
- It does not re-tag an entry. If merge 1 is accepted, the two entries' `idea:` tags change to
  `request-value-reaches-a-query` and the count table at the top of `CVES.md`/`README.md` is unaffected because this is
  the scenario layer, not the CVE layer.
- It does not claim the review is exhaustive: it read title, class and precondition for each of the 37 entries in the
  1-2 group, and the four refused pairs are the ones close enough to need a reason.

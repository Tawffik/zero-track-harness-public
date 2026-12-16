# Scope-name sweep, 2026-12-15

## Read this first: the mechanism, not the correction

**One bulk patch copied one programme's `STATE.md` text into about thirty of them, and nobody has written that sentence
since.** Commit 05a7b5ce9 on 2026-12-10 at 00:05, labelled "Instinct Agent", 169 files, the sentence added 30 times in
that single commit, under a patch-base message that names blob hashes rather than intent. Nothing in `scripts/`,
`.github/`, `_shared/` or `_knowledge/` has ever contained it, so no regeneration will bring it back and no regeneration
can fix it.

That is the thing to carry forward. The correction below is a one-off; the mechanism recurs every time a lane cuts a
patch against one programme and lands it across many. A lane about to do that should ask which of the strings it is
copying are claims about a particular programme, because a claim copied into a folder that has different facts in it
becomes a false statement that reads like a record.

The rest of this file is the evidence for one such claim, and the record of the fix.

**What this is.** Main asked for a sweep after one incident on Cloudinary: every surface in this tree that says a
programme's scope page was never read, or that a record does not exist, checked against the filesystem case-insensitively
before it is believed. This file changes no programme's record and closes no debt row. It names what is wrong and whose
row each one is.

**The incident that prompted it.** `programmes/cloudinary/scope.md` has held the five in-scope hosts, both tiers, the
four reward bands, the two out-of-scope hosts and the catch-all clause since a live read on 2026-12-07. Three surfaces
said it had never been read: `programmes/cloudinary/STATE.md` line 5 ("No host is named for this programme yet"),
`_knowledge/LANES.md` line 82 ("the scope page was never read"), and `programmes/cloudinary/CLASS-FIT.md` line 15 ("I
have not read this programme's scope page in this run"). Each of them looked for `SCOPE.md`. The record is `scope.md`.

## 1. What the filesystem says

55 directories under `programmes/`. **52 of them hold a scope-named file.** The three that do not are `_archive`,
`_shared` and `candidates`, which are not programmes.

| name | directories holding it |
| --- | --- |
| `scope.md` | 34 |
| `scope.json` | 51 |
| `SCOPE.md` | 11 |
| any scope-named file | 52 |

Every one of the 52 carries a date inside it. **There is no undated scope record in this tree**, so "no dated read" and
"no scope page" cannot both be true of any programme here. The per-programme variants are `SCOPE-VERDICTS.json`
(aswatson, hubstaff, marionnaud), `SCOPE-PROSE.json` (rowi), `SCOPE-REFUSED-2026-12-09.md` (litellm), `SCOPE-rules.md`
(standoff-365), `SCOPE-BOUNDARY.md` (superdrug), and cloudinary's `SCOPE-ARGUMENT-*` and `SCOPE-BREACHES-*`.

## 2. The template line, in 24 programmes at once

One sentence appears verbatim in 24 `STATE.md` files: "**Coverage: nothing judged yet.** No host is named for this
programme yet, so no coverage cell can be judged; it returns to open when a host is named for it." **Every one of those
24 folders holds a scope file that names hosts.** Host counts are a regex over the file, so read them as approximate:

| programme | STATE.md line | scope file | hosts named |
| --- | --- | --- | --- |
| ably | 5 | `scope.md` | 5 |
| ankr | 5 | `scope.json` | 3 |
| aswatson | 5 | `scope.json` | 7 |
| automattic | 5 | `scope.json` | 24 |
| bitwarden | 3 | `scope.json` | 7 |
| capital | 5 | `scope.json` | 6 |
| gitlab | 5 | `scope.json` | 4 |
| google-vrp | 3 | `scope.json` | 11 |
| hookdeck | 5 | `SCOPE.md` | 1 |
| hubstaff | 6 | `scope.json` | 3 |
| iciparisxl | 5 | `scope.json` | 3 |
| intigriti | 5 | `scope.json` | 5 |
| litellm | 5 | `SCOPE.md` | 4 |
| make-com | 5 | `scope.json` | 2 |
| marionnaud | 5 | `scope.json` | 3 |
| mattermost | 3 | `scope.json` | 3 |
| mcp-use | 5 | `scope.json` | 1 |
| ovhcloud | 3 | `SCOPE.md` | 4 |
| ssv | 5 | `scope.json` | 2 |
| tiktok | 5 | `scope.md` | 13 |
| vercel | 3 | `SCOPE.md` | 8 |
| vinted | 5 | `scope.json` | 5 |
| volkis | 5 | `scope.json` | 3 |
| wordpress-plugins | 5 | `scope.json` | 1 |

This is one defect copied 24 times, not 24 mistakes. The first clause may be true in each case ("nothing judged yet" is
a claim about verdicts). The second clause is false in all 24, and it is the one that stops the grid being enumerated.

## 3. Index and knowledge pages that repeat it

- `programmes/_INDEX.md` line 144, the cloudinary row: "Coverage unknown, not zero: the scope page was never read". False
  since 2026-12-07, and the pipeline table for the same programme in the same file records the read.
- `programmes/_INDEX.md`, the aswatson row: "no `SCOPE.md` of its own". The folder holds `scope.md` (7 hosts),
  `scope.json` and `SCOPE-VERDICTS.json`.
- `_knowledge/targets/README.md` line 45: "`ably`, `doctolib`, `capital`, `rowi`, `ssv`, `tiktok`, `volkis` ... recon
  sheets exist and the scope page was never read". All seven hold a scope file: ably 5 hosts, doctolib 17, capital 6,
  rowi 2, ssv 2, tiktok 13, volkis 3.
- `_knowledge/targets/README.md`, the litellm row: "the VDP page was never read". `programmes/litellm/SCOPE.md` has
  existed since 2026-12-09, and `programmes/_INDEX.md` itself says "Scope `programmes/litellm/SCOPE.md`, reinstated
  2026-12-09".
- `_knowledge/LANES.md` line 82, the cloudinary row: "Coverage unknown, not zero: the scope page was never read".
- `programmes/cloudinary/CLASS-FIT.md` line 15, and the same text in `_inbox/2026-12-12/`: "I have not read this
  programme's scope page in this run". True when it was written, and it is the sentence the downstream claims were built
  on.

Note that `_knowledge/targets/README.md` lines 24 to 28 already record the cloudinary pair being caught once, on
2026-12-11, and corrected in that file. The same false line is still in `programmes/_INDEX.md`, which is why it keeps
coming back: the correction was made in one copy of a claim that exists in two files.

## 4. The debt rows

- `_shared/GATE-DEBT-2026-12-10.md`, programme-files row: "reddit, soundcloud, temu-2fa, zoho carry no `SCOPE.md`". Each
  holds `scope.json`, naming 8, 7, 1 and 3 hosts, and zoho also holds `scope.md`. True only in the uppercase sense.
- `_shared/GATE-DEBT-2026-12-10.md`, attempt-gate row: "14 programmes carry no read date in `STATE.md`". This is a
  different claim and may still be true, because in these programmes the read date lives in the scope file rather than in
  `STATE.md`. Every scope file carries a date, so for those rows the fix is to carry that date into `STATE.md`, not to
  re-read a page that has already been read.
- `programmes/_SCOPE-MANIFEST-2026-12-09.md` line 61: there is "no `scope.md` or `SCOPE.md` under `programmes/hubstaff/`
  at cd8380f, on main, or on any of the five other remote branches". `programmes/hubstaff/scope.md` now exists and names
  3 hosts. True when written on 2026-12-09, false now, and nothing in the file marks the change.

## 5. What this sweep does not say

- It does not say any coverage number is wrong. It says the reason given for "unknown" is usually wrong, and that a
  programme cannot be called unread on the strength of a filename.
- It does not check whether the scope files agree with the live programme pages, and it does not compare `scope.json`
  against `scope.md` inside a programme. Both are the right refusals: this sweep asks whether a record exists and is
  dated, not whether it is accurate. Conflating the two would turn one clean finding into a muddled one, and a scope
  file that exists, is dated, and is wrong is a different defect with a different owner.
- Host counts come from a regex over the file, not from the programme's own asset table.

## 6. Where the sentence came from, and why fixing 24 files may not be enough

Main's instruction was to find what writes the sentence before anyone edits a STATE.md. The answer is: **nothing writes
it.** The sentence exists in no script, no template and no generated file in this tree. `git log -S` over `scripts/`,
`.github/`, `_shared/` and `_knowledge/` returns no commit before this sweep file, and a grep of every `.py` and `.sh`
for "nothing judged yet" returns nothing.

What the history does show is one commit: **05a7b5ce9, 2026-12-10 00:05, committed under the label "Instinct Agent", 169
files changed, and the sentence added 30 times in that single commit, 24 of which still carry it today.** Its message is the estate's patch-base form,
`Base: 3127e6b6` followed by `Base-blob: <path> <sha>` for every `STATE.md` and for `scripts/zt_gate.py`, which is a
patch landing rather than a hand edit. So the sentence is not regenerated; it arrived once, in bulk, copied into about
thirty programme state files from one text.

That changes the fix in one direction and not the other. Correcting the 24 files will not be undone by a regeneration,
because there is no generator to undo it. But correcting only those 24 will not fix the claim either, because the same
claim also lives in `programmes/_INDEX.md` and `_knowledge/targets/README.md`, and the 2026-12-11 correction of the
second one left the first in place. **A sentence with no author, in three kinds of file, corrected once in one of them,
is how this comes back.**

## 7. One owner, three stale claims: zt-ledger

`zt-ledger` is not in this tree, and it holds three claims that no lane able to see them can edit:

1. `programmes/cloudinary/LEDGER.json` line 224 carries `"blocked_on": "Coverage **unknown**, not zero: the scope page was
   never read"`, which is false and is the string the index row inherited.
2. `programmes/cloudinary/EXHAUSTION.md` counts the three classes the programme's own out-of-scope list closes as never
   touched, because the compiler has no verdict shape for "out of scope, with the reason".
3. The same compiler is what regenerates both files, so a hand edit to either is a copy that will be overwritten, which
   is the mistake this whole file is about.

One owner, three stale claims, none of them fixable from inside the tree. That is a routing fact rather than a task.

## 8. What closes each, without doing it here

| finding | whose row |
| --- | --- |
| the 24 template lines | each programme's own lane, or whoever owns the STATE.md template, once |
| `programmes/_INDEX.md` lines 144 and the aswatson row | the lane that generates the index |
| `_knowledge/targets/README.md` line 45 and the litellm row | the lane that owns the pipeline table |
| `_knowledge/LANES.md` line 82 | the lane that owns the map |
| the two `_shared/GATE-DEBT-2026-12-10.md` rows | already reassigned for cloudinary and aiven; the rest are an open assignment recorded in that file |
| `programmes/_SCOPE-MANIFEST-2026-12-09.md` line 61 | the lane that wrote the manifest, by one dated line saying the page landed |

Nothing in this file was fixed by widening a rule, and none of it is a pass.

# Operating rules

**Entry point.** `AGENTS.md` is the file this one sends you to; `_shared/START-HERE.md` carries the read order.


His words, 2026-12-09 04:13:42, `audio-c4011398.ogg`:

> «ولازم الكلام ده يتحط في الذاكرة اليومية أو في الذاكرة نفسها عشان ما بيتنسيش، وعشان ولما بيتنسي والذاكرة بتتصفر بتقعد تشتغل عشوائي وتلقائي وبتسيب الشغل الأساسي.»

These seven directives are the rules that stop the work going random. They live in this repository rather than in a memory that can be wiped, every lane brief has to name this file, and a brief that does not is red.

Each rule carries his own words, with the message id or the note it came from. Three of the seven (rules 4, 5 and 7) were first written here as main's wording because their quotes had not been found; rules 4 and 5 are now quoted from his own voice notes of 2026-12-09, and rule 7 is still marked as main's. A gloss is marked as a gloss: the quote is the authority, the paraphrase is not.

## 1. Two paths, or three at most, worked to the end

> «هيختاروا بقى مسار مسارين أو ثلاثة بالكتير، وكملوا فيهم للآخر»

`audio-649f7bf2.ogg`, 2026-12-09 04:13:26.

In this estate: a lane works one path, or two, until each closes. A third is the ceiling, not a target.

## 2. Twelve to twenty-four hours of depth on a path before moving

> «هيتبنوا لهم خطة يتحللوا كويس، يعني يقعدوا ساعات 12 ل 24 ساعة مش كل شوية، أنت ما بتكملش في التارجت دقيقتين.»

Same note, `audio-649f7bf2.ogg`, 2026-12-09 04:13:26.

In this estate: depth is measured in hours on one target, not in requests sent across many. A plan that reaches twelve hours of work on one path is the shape he asked for.

## 3. No side paths, and nothing opened that will not be closed

> «اختار أفضل مسارات وكمل عليهم للآخر طول اليوم، ما تقعدش تفتح مسارات جانبية كل شوية وتسيب اللي أنت شغال عليه.»

`audio-5730b51e.ogg`, 2026-12-09 04:12:07.

In this estate: a lane opens nothing it does not intend to close, and does not leave a half-worked path for a new one.

## 4. No number, status or permission unless it was read from a file or a source

> «بقول لك شوف وما تجاوبش من دماغك يعني شوف وما تجاوبش من دماغك»

Telegram voice `82384843`, 2026-12-09 04:10:27 EET. Said twice in seven seconds, which is why it is a rule and not a footnote.

In this estate: every number in a report names the file or the command that produced it, and a permission is read from the account or the vault before it is reported absent - on 2026-12-09 03:36 a push token was reported missing that he had already given (`audio-68d69150.ogg`).

## 5. A published policy is the authorisation to test inside its scope

> «طب ما انا كل زمايلي بيشتغلوا من غير حوار ان هم يقدموا على موافقة... انت اللي بتخترع حاجات كده»

Telegram voice `82348664`, 2026-12-09 03:53:29 EET (abridged at the ellipsis). His correction of us for demanding a written approval before testing inside a published programme.

In this estate: the policy page and `scope.json` are the authorisation, read live and dated. A lane does not wait for a permission the programme never asked for; it reads the policy and stays inside the scope it states.

## 6. A path closes with a written report or a written clean negative, never a coverage number

The report half is his:

> «عاوز تقرير بل شغل وصل فين»

`01M98JEKC0H78F7J5PEWG8ZP7D`, 2026-12-07 17:37:39, in `_shared/OWNER-WORDS-2026-12-07.md`.

"Never a coverage number" is the estate's gloss of that, not a quote. In this estate: a path ends in a report with a result, or in a written clean negative with the control that closed it. A percentage of a target covered is not a closure.

## 7. Every request carries the user agent the programme's rules require

Ruling by main, not the owner: 2026-12-09 09:17, written after the Superdrug sweep was found to have run without the user-agent token its own rules name - the programme page's Rules of engagement require a user agent containing `intigriti`, and `programmes/superdrug/POLICY.md` carries the same requirement.

In this estate: every request any lane sends carries the user agent the programme's rules require, and where a lane cannot set it, the attempt says so in the row before the requests go out rather than in the record afterwards. The gap is stated before the request, not explained after it.

## 8. A scratch copy under a worktree shares the real repository

A proof run in a copy made with `git worktree add` or under a worktree shares the real repository's object store and
refs. A commit made there lands on the branch it is proving. Prove in a clone, or do not commit. Beside it, the staging
trap: `scripts/gen_start_here.py --write` reads `git ls-files`, so run it only after `git add -A`.

## 9. A check and the action it guards are chained, or the check is decoration

Ruling by main, 2026-12-10 04:16, after a refused claim shipped. In this estate a validating command and the command it
guards sit in the same line joined by `&&`, so a failure stops the action, and never in one call as two statements where
the second runs regardless. `land.py` already enforces this for the push it owns; the rule exists because everything
outside `land.py` is composed by hand and a hand-composed chain is exactly where this goes wrong.

Three instances from one night, named so the shape is recognised rather than the incident:

1. `message-claim ; git push` - a `;` where `&&` belonged. The claim was refused and the push went out anyway.
2. A gate run and a push as two statements in one call. The gate set reported 0 of 78 and the push ran regardless.
3. `message-claim` refused 6381ad5f and the push ran in the same call. The claim literal had been taken from the wrong
   file in the same commit, so the commit names a file that does not contain its claim.

4. `message-claim ... | tail -2 && git push` - the pipe, not the chain. `tail` exits 0 whatever the checker said, so the `&&`
   guarded nothing and a refused claim (a literal of `None`) shipped as 75955fe7. A check is not chained if its status is
   swallowed by a pipe: use `set -o pipefail`, or test the checker's exit code directly, before the action runs.

**Correction to 75955fe7.** That commit's Claims line carries the literal `None`, which is not a literal at all. The correct
claim for it is: `claim: programmes/superdrug/02-findings/F17-candidate-private-wishlist-cached-publicly.md :: ## Third principal and the paired cache test (attempt 48, 2026-12-10)`. The file's content is as
the message describes; only the claim line is wrong, and it is corrected here rather than rewritten.

**Correction to 6381ad5f, kept in the record rather than rewritten.** That commit's Claims line names
`programmes/superdrug/attempts/2026-12-10-47-the-cart-delivery-write-is-a-dto-echo-not-a-resolved-object.md` with a literal
that is in `programmes/iciparisxl/sessions/2026-12-10-row-1-precondition-api-host-and-base-site.md` instead. The correct
claim for that commit is: `claim: programmes/superdrug/attempts/2026-12-10-47-the-cart-delivery-write-is-a-dto-echo-not-a-resolved-object.md :: # Attempt: the cart delivery write is a DTO echo, not a resolved object`.
The commit was not amended: it is the tip on both refs, and a force-push to `main` to fix a sentence is a worse trade than
an append-only correction.

## 10. Pushing goes through `scripts/push.sh`, and a push report carries its line

Ruling by main, 2026-12-10 04:19, after four instances of one rule in one night. Writing a rule down did not fix it because the
rule was enforced by the same hand-composed shell line that kept failing, so the enforcement moved into a git pre-push hook that
runs `message-claim` over exactly the range being pushed and exits non-zero on a refusal.

`scripts/push.sh` is the only documented way to push. It is `git -c core.hooksPath=<repo hooks dir> push "$@"`, and on success it
prints one fixed line: `pre-push: message-claim passed <range>`. Every push report carries that line. A push that happened without
it was a bare `git push` and did not run the claim check - which cannot be forbidden, only detected.

**And a commit message that asserts is refused.** `claim: none` means no assertion verbs - "adds", "landed", "now says", "now carries" - because `message-claim` reads them as a claim the diff has to carry, and refuses the commit when it cannot find it. Write the title as a noun phrase and let the body say what the change is. It refused two of the landing lane's messages on 2026-12-10 for the words "now carries", both times correctly.

**Why the hook needed a wrapper at all.** This environment sets `GIT_CONFIG_PARAMETERS='core.hookspath'='/dev/null'` on every git
invocation, and that parameter overrides both the repo config and the global config: setting `core.hooksPath` in the repo leaves
`git config --get core.hooksPath` still returning `/dev/null`. Hooks are therefore off by default here, and only a `-c` on the
command line turns them back on. Written down so nobody spends an hour rediscovering it.

## 11. A page fetch carries cookies unless it is told not to, so "anonymous" is a claim that needs `credentials: "omit"`

`fetch()` defaults to `credentials: "same-origin"`, so a request fired from a signed-in page is authenticated even
when the caller never asked for a session. An auth-line test names its credentials mode in the write-up, an
"anonymous" request carries `credentials: "omit"`, and the same request with the session is the control beside it.

**Worked example, 2026-12-10.** `POST /api/v3/clinics/photo-upload-retargeting` on `app.pharmacy.superdrug.com`
with JSON `{"clinicConditionId":"<fabricated uuid>"}`, from a signed-in page with no `credentials` option,
answered `202` with an empty body - which reads as an unauthenticated write path. The same request with
`credentials: "omit"` answered `401 {"type":"Unauthorized","message":"Authentication required"}`, 98 bytes, and
`/api/v4/patients` with `credentials: "omit"` answered the same `401`. The 202 was authenticated all along.
`[attempt:programmes/superdrug/07-dossier/endpoints/pharmacy-and-clinical.md]`

**Why the citation moved.** This rule first named `programmes/superdrug/attempts/2026-12-10-clinical-handlers.md`, which is not in the tree - 404, checked 2026-12-10 - so the bracket now names the file that holds the measurement. That file records the `POST /api/v3/clinics/photo-upload-retargeting` row, with `401 anonymous` beside the `202` on a JSON body and that `202` carried as an **ANOMALY, unclaimed** in its note. The rule and the record agree.

## 12. A stale token in browser storage is not a dead session - mint a fresh one before asking anyone for a code

When a stored `access_token` answers "session expired", that answers for the copy in storage, not for the session
behind it. If the session cookie still authenticates a caller-scoped route, the token can be re-minted from it.

**Worked example, 2026-12-10.** On `app.pharmacy.superdrug.com` the `access_token` in `localStorage` returned
`401 4000 "Your session has expired"` on our own user id, while `/api/v4/patients` answered `200` with the cookie
session. `GET /api/v4/auth/token` with that cookie returned a fresh RS256 JWT, 847 characters, same `kid`, and
`GET /api/users/{our own id}` with it answered `200` with the record. No OTP was needed, and treating the stored
token as authoritative would have recorded a false negative on a live account.
`[attempt:programmes/superdrug/findings/healthera-session-outlives-signout/REPORT.md]`

**Why the citation moved.** This rule first named `programmes/superdrug/attempts/2026-12-10-d22-dependant-handler-remeasured.md`, which is not in the tree - 404, checked 2026-12-10 - so the bracket now names the file that holds the measurement. That report records the `__Secure-healthera.session_token` cookie and `GET /api/v4/auth/token` re-minting the API JWT, RS256, 847 characters, on that cookie pair.

## 13. A lane's first action is to prove it can reach the remote, because a lane that cannot push looks exactly like a lane that is working

Ruling by main, 2026-12-10 14:47, after the content pipeline lane spent the day producing ten commits that never left
its clone: no credential on its box, no netrc, no token, and `git fetch` asking for a username. Nothing warned anybody,
because the lane never reported a failure - it never pushed. The landing lane read `e526213` as "not our ref" on the
remote and stopped, which is the only reason the gap surfaced at all.

The rule: the first thing a lane does in a run that will produce a commit is prove it can reach the remote with the
credential it will push with, and say in its report that it did. A lane that cannot reach the remote reports that in the
same run, not at the end of the day. Work is not done until it is on the remote or in the landing lane's hands as a
patch whose base is named; a commit in a clone is a draft.

**Why it is a rule and not a note.** Nothing in the estate measures work that never left the box. The gates measure the
tree, and a tree that was never pushed is not in the tree. The check therefore has to be the lane's own first action,
because no gate will ever ask the question.

## 14. A toolchain blocker names the box it was checked on, with the command and its output

Ruling by main, 2026-12-12 12:33, after a lane reported its own container as a property of a row. The toolchain is not
the same in every container: one lane had java 11 and no `mvn` anywhere on the box, while another built klaw this
morning with JDK 17.0.21.1 and Maven 3.9.16. So "the workspace has JDK 17" was true of the lane that wrote it and false
of the next one, and a row was blocked for a day on an environment fact nobody could check.

The rule: a blocker that names a missing or wrong tool names the box it was checked on, the command that checked it, and
that command's output. "No `mvn` here" is a claim about one container until the command is beside it. When a lane reports
a toolchain as absent or as a version, it writes the same three things it would write for a request: where, what was run,
and what came back.

**Why it is a rule and not a note.** It is the same class as an absence reported without a sha: the reader cannot tell
whether the fact is about the work or about the box, and the cheap reading - that the row is blocked - is the wrong one.
A lane in a different container has to be able to reproduce or refute the check from the line itself, and a toolchain
claim with no command cannot be either.

## 15. Closing a queue row registers its attempt in the same commit, and a missing attempt is never backfilled

Ruling by main, 2026-12-12 13:33, after the queue check reported that **0 of the estate's 23 done rows in Cloudinary and
Aiven had a register in `_knowledge/RUNS.md`**. That is not a queue defect. `_knowledge/RUNS.md` is what the ledger and the
learning loop read, and it is generated from the attempt files under `programmes/<slug>/attempts/`. With no attempt file
written, nothing that happens on a programme reaches the record the loop reads, so the loop has only ever learned from lab
runs.

The rule: a lane that flips a queue row to `done` writes the attempt file in the same commit - the requests it sent, the
count, and its verdict - and runs `python3 scripts/run_register.py --repo . --write` so the register carries the row. A row
that cannot produce an attempt file is not `done`: it is `closed-negative` with the reason, or it stays open.

**Do not backfill.** The 26 done rows that predate this rule stay unregistered. A backfilled attempt is a reconstruction,
and a loop that learns from our memory of the work learns the wrong thing twice: once from the reconstruction and once from
the confidence it gives. The count of registered programme attempts starts at zero today and grows forward; that count, not
the number of done rows, is the honest measure of whether this system learns from anything but the lab.

## 16. A cross-account read is not a result until it is run cache-free in two profiles, and the header is read before the body

Ruling by main, 2026-12-12 14:35, after the browser cache took the same endpoint family twice in one estate.

The rule: a cross-account read counts only when it has been re-run with `cache: 'no-store'` on every call, a unique
cache-busting parameter on the URL, and **two separate browser profiles**, with `cache-control`, `age`, `x-cache` and `via`
recorded on every response. A read taken by switching accounts inside one browser proves nothing: a private object served with
a public cache header hands the next account the previous account's body, and the token in the request never gets a say.

The second half is the part that makes it useful rather than merely cautious: **any response that is private per customer and
carries a public cache directive is itself the thing to look at.** Read the header before the body on every object route. The
public header is a fact about the refusal path as often as it is a disclosure, and it is a header defect in its own right when
it is not.

**The worked example, because the instruction is worth less than the two times it cost us.**

- **F16, 2026-12-10.** "A private wishlist is served to any signed-in customer who has its code" rested on a `200` that was a
  browser cache hit: the response carried `Cache-Control: public, max-age=3600`, so the browser was entitled to serve the
  first account's body to the second. Re-run with `cache: 'no-store'` and a cache-busting parameter, the by-code route answered
  `400 Only owner has access`. Withdrawn the same night.
- **The wishlist default resolver, 2026-12-12.** The same family, a different route, and the same artefact: two tokens in one
  profile both resolved to one wishlist object, which read as a session-keyed fallback. The cache-free repeat in two profiles
  gave every caller its own list. Withdrawn at 12:32Z, and the surviving fact was the header, not the read.

Both withdrawals are in the tree with their reasons (`programmes/superdrug/02-findings/F16-...`,
`programmes/superdrug/findings/PREPARED-wishlist-idor-2026-12-12.md`), and the header fact now has its own row in
`_knowledge/classes/state/CACHE-DESYNC.md`. A lane that meets the instruction here should meet the evidence there.

## 17. A route has more than one shape, and the shape is a thing to vary

The published spec documents the Aiven SQL optimiser **account-scoped**: `/account/{account_id}/pg/query/optimize`. The
console bundle calls it **service-scoped**: `/project/{}/service/{}/pg/query/optimize`. The form that answers `200` to a
caller carrying no credential at all is the **unscoped** `/pg/query/optimize`, and it appears in neither source -
published research found it, not the crawl (`programmes/aiven/sessions/2026-12-12-optimiser-unscoped-anonymous.md`).

In this estate: for any route carrying an identifier in the path, ask it in the shapes the spec and the bundle disagree
about, and record which shapes were asked. A disagreement about *where* the identifier sits is where an unscoped form
lives. "The route answers 401" is coverage of one shape of the route, not coverage of the route, and a lane that asks
only the documented shape has asked one of three.

The measurement behind the rule is `programmes/aiven/ROUTE-RECUT-2026-12-12.md`: the list the estate cut was 151
routes, the two records together hold 185, 42 had never been asked, and 19 of those 42 answer `404` at the path the
bundle names - a call site is not a route either.

## 18. A check proves only the surface it read - name the surface

Four times on 2026-12-12 a check that read one surface was reported as a fact about a wider one. Each is the same
sentence in a different costume, and each cost a lane a sitting.

| the check | what it actually read | what it was reported as | the one clause that fixes it |
| --- | --- | --- | --- |
| a direct read of a path, plus a filename search inside the repository | the file at the default branch tip, and files indexed at branch tips | "the repository does not carry it" - while the row being checked said object graph, reachable from 172 `refs/pull/*/head` off a commit no tip carries | **name the ref.** "Not at that path on `main`" is a fact; "not in the repository" needs the object graph, the history, the refs and a search index |
| a route list cut from the console's JavaScript | one crawl of one source | "151 undocumented routes", quoted in three files as the surface | **name the source.** The spec and the crawl together hold 185, 18 of them are console paths and not routes at all, and 42 had never been asked |
| a sweep of 96 routes reported as a table of totals | the attempt file that wrote the totals | "88 x 401, 4 x 200, 4 x 400", unauditable per route | **name the record.** A count whose only source is the file it is written in is not a source (`_shared/EVIDENCE-RULE.md` E-1); the re-run reproduced every total and left a row per request |
| the queue's own checker | the claim column of one row | refused the lane that landed the row's out file and registered the attempt proving it, because closing a row required a claim and the claim made the attempt a refusal | **name the rule the checker applies.** A done row whose register names the attempt that names the row is consistent whoever holds the claim |

In this estate: before reporting an absence, a count, or a clean result, say which surface was read, in the sentence
that carries the claim. If the sentence needs a wider surface than the check read, either narrow the sentence or run the
check that reads the wider one.

The four, in the record: `_shared/DEAD-PATH-FIXES-2026-12-12.md` (the tip-versus-object-graph withdrawal),
`programmes/aiven/ROUTE-RECUT-2026-12-12.md` and `programmes/aiven/sessions/2026-12-12-nineteen-404s-read-in-the-bundle.md`
(the route list), `programmes/aiven/attempts/2026-12-12-second-pass-143-answers.md` (the totals), and
`scripts/zt_queue.py` with `programmes/superdrug/sessions/2026-12-12-paths-q02.md` (the checker).

## What this file is not

It is not the whole record. `_shared/OWNER-RULES.md` is the long numbered file, one rule per heading, and it stays the place a rule is looked up in full. This page is the six that decide how a day is worked, kept short enough to be read before the first request.

It is not a gate by itself. The gate is the refusal: `python3 scripts/operating-rules.py --repo .` is red when a lane brief does not name this file, and the loop runs it on every push. The rule is the text above; the refusal is what keeps it read.

# The thinking model

**What a lane is doing when it is not running a check.**

Version 0.2, 7 December 2026. Written against the live repos (`bounty-targets`, `hunt-method-layer` v1.2, `zero-track-harness`) and against the hunters' own write-ups, not against summaries of them.

0.2 adds three checks, two in 2.4 and one in 2.5, all taken from the Aiven console-routes walk of 2026-12-06 because that walk produced the failure each check prevents. Everything else is 0.1 unchanged.

---

## The model on one page

A finding is a false belief the system holds about itself. The work is to find where its behaviour and its own description of itself diverge, and be the first to notice. Six questions follow from that, and one rule about stopping.

| Move | The question | The row it leaves |
| --- | --- | --- |
| Choose | What changed here in the last thirty days that nobody has had time to reason about? | `entry`: what changed, date, source, the cheapest test that would prove the target dead |
| Map | What are the objects, who owns them, and how many doors reach each one? | `object`: doors, owning identity, where the check lives, readable locally |
| Choose what to test | Which single mutation buys the most knowledge per minute? | `experiment`: hypothesis, baseline, one mutation, expected-secure line, what it discriminates |
| Notice | What did it just do that nothing in its own design says it should? | `anomaly`: the pair, what should have matched, what differed, the cheapest test |
| Prove | What is the smallest true sentence I can write, and what would make it false? | `evidence`: a control that could have shown it, test run, read-back, the falsifier you actually ran |
| Stop | What can my model of this system still not explain? | `closing`: `unexplained`, `next_question` |

Three rules carry most of the weight. A difference needs a pair, so no anomaly without one. A claim without a falsifier is a comment, not a record. A target closes on beliefs, not cells: every open anomaly needs a verdict or a named reason it cannot be proven here.

**Reading it in thirty minutes.** Read this page, then section 2 (the six cards), then 3.1. That is the model and the derivation of the flow-pair axis, about three thousand words. Sections 1, 3.2, 4, 5 and 6 are reference: the evidence behind each rule, the worked target, the lanes mechanism, the sources, and what would change my mind. A lane that reads only the first three parts can still work; a lane that reads all of it can argue with me, which is better.

---

## 0. Where this sits

Three documents already exist and none of them is this one.

`hunt-method-layer-v1.2.md` is the order of work: ten stages, a negative index, an abandonment rule, yield accounting. `programmes/_INDEX.md` is the state of every target. The harness code is the gate that decides what may be called confirmed.

All three answer "what do I do next". None of them answers "what am I trying to find out". A lane can follow v1.2 perfectly, run every stage in order, and still produce nothing, because the stages tell you where to stand and not what to look at. That gap is what this document fills.

So: not a twenty-fourth methodology, and not a replacement for v1.2. It is the layer that decides which question a stage is asking. Stage D of v1.2 gives a lane an ordered list of checks; this tells the lane what it is looking for while it runs them, and what to write down when it sees something the list did not predict.

Two rules about this document itself, borrowed from how v1.2 treats its own claims:

- Every rule here traces to a named source in section 5, or to a file in the repo. Where I am giving an opinion rather than reporting a source, I say so.
- It is version 0.1 because it has not been used yet. The first target that runs it end to end should change it. Nothing in it should survive evidence that contradicts it, including the parts I like.

---

## 1. What the sources actually say

I read five bodies of work closely enough to take something specific from each: Kettle's two essays and the Nullcon slides, Sam Curry's null-byte write-up, the Apple three-month write-up, and Frans Rosén's CloudKit post. The question I asked of each was the one that matters: what did this person believe about the system that turned out to be false, and how did they come to believe it?

### 1.1 Five findings, read backwards

**Sam Curry, the null byte, $40,000.** He believed the registration flow treated a string the same way at every layer. He was already probing the boundary on purpose: he registered `victim%00@domain.com` hoping the null would be stripped somewhere downstream and leave him holding the victim's account. It did not work. What came back was `victimL@domain.com`. The server had replaced `%00` with `L`, and he wrote: "I thought this was strange". He sent three nulls, got `victimIdL@domain.com`, sent as many as the POST body allowed, and got server memory back.

The belief that turned out false was not "there is a bug here". It was "this field is normalised once". The front end counted four bytes for `abc%00`; the C function it called received `abc` and was told the length was four. Nobody wrote that down anywhere, because nobody knew both halves.

How he came to believe it: a one-character difference in an echo. Not a scanner, not a payload list. He was looking at what the application *did* rather than what it *matched*, and the thing it did made no sense.

**Sam Curry and four others, Apple, three months, 55 findings.** Two beliefs fell here. The first was his own: he had understood Apple's bounty to cover physical products, and a tweet about a $100k Sign in with Apple bounty told him otherwise, so he read the programme page and found it paid for "significant impact to users" whether or not the asset was listed. A rule had changed under him and he noticed.

The second is in the Apple Distinguished Educators write-up. They believed the application form submitted what it displayed. It did not. The form carried a hidden `password` input with the value `###INvALID#%!3`, which was submitted with the application and then bound to the account the applicant was creating. That is an authentication bypass that exists only because the browser sends fields the human never sees.

How they came to believe it: they read the HTML of a form they were already using. No fuzzing, no payload. View source.

**Frans Rosén, CloudKit, three bugs including deleting Apple Shortcuts.** He believed, at the start, that the thing was too big and already picked over. His own words: "I felt that I sucked, that I could not find anything interesting. Ben and the team had already found all the bugs, right?" Three days of proxying every Apple app through a jailbroken iPad and "modifying things cluelessly and expecting miracles" produced nothing. Then: "On the third day, I started to connect the dots, realized how certain assets connected to other assets". The belief that broke was "these are separate services". They were one store with several front doors.

The finding that proves the point: Apple's own apps reached CloudKit through at least four different APIs (`api.apple-cloudkit.com`, `gateway.icloud.com` over protobuf, `p55-ckdatabasews.icloud.com`, `p25-ckdatabasews.icloud.apple.com`). One of them wanted an API token. Another accepted his ordinary `www.icloud.com` session cookie and let him read the same container. He wrote the sentence that is the whole idea: "But remember that I mentioned different APIs talked with CloudKit differently?" The token was a property of a door, not of the data.

**James Kettle, host header and cache.** Two essays, one slide deck, and a habit that shows up in all of them. In "So you want to be a web security researcher" he describes following a host-header hunch across three separate encounters before it became a technique, and then states the rule plainly: "treat as a lead anything that makes you say 'this makes no sense'". In the Nullcon slides the same idea appears as a question in the opening slide: "Why does \n come back as a newline?" and "Why does the application 'block' requests containing ' but nothing else?" Those are not vulnerability classes. They are observations that do not fit.

The other half of his argument is about what hides bugs. The slides name five ways a vulnerability stays invisible: the visible defence (a site protected by `X-Frame-Options: SAMEORIGIN, SAMEORIGIN` where the duplicate header is itself the tell), the unfashionable flaw, the corrupted concept (request smuggling remembered as "WAF bypass" when the mechanism is a desync), the fear (a technique everyone agrees is cool and nobody runs), and the implausible idea (CSV injection, dismissed as "that will never work unless"). Every one of those is a belief about what is worth looking at, and every one of them is wrong in the same direction: it closes a question before it is asked.

**James Kettle, race conditions.** He believed, along with most of the field, that race conditions were limit-overrun bugs on coupons and withdrawals. The class had been reduced to the handful of scenarios the tooling made easy. He chose it because it scared him, built tooling that made the question cheap to ask, and found new classes of race condition in under a week. His account of choosing it is the most useful thing in the essay: "I think the hardest part of research is knowing when to bail, and when to push on." He had already abandoned two concepts that year, one of them after six weeks.

**Jason Haddix, TBHM.** Not a finding, an order. The repository's structure is the argument: reconnaissance, then application analysis, and inside application analysis, mapping before authorization and sessions before tactical fuzzing (XSS, SQLi, file inclusion, CSRF), then privilege, transport and logic, then web services, then mobile. I read the structure and the section list, not the talk, and I am not going to pretend otherwise. What it supplies is a default order for the first hours on a target, which is exactly what a lane with thirty minutes needs and what Kettle's essays deliberately do not give.

### 1.2 Where they disagree, and what I would follow

Three real disagreements, not manufactured ones.

**Breadth or depth first.** Haddix's order says cover the surface before you go deep on anything. Kettle says the value is in the topic nobody wants to touch, and that a hunter who spreads across the surface will meet everyone else doing the same. They are answering different questions: Haddix is answering "where do I start", Kettle is answering "where do I stop being average".

I would follow Haddix for a lane's first pass and Kettle for its second. The reason is in this repo's own record, not in either essay: vercel was closed as `dead` with 8 of 247 cells carrying a verdict. That is not a depth failure, it is coverage debt, and coverage debt is what a lane produces when it goes deep on the first interesting thing it sees. Breadth first is a defence against the failure this team actually commits. Depth second is a defence against the opposite one, which this team has not committed yet.

**What scanning is for.** Curry's Apple write-up credits automated work with real results: 22 instances of CVE-2020-3452 on VPN servers, and a leaked Spotify token in an error page. Kettle says "look for behaviour, not technology" and "don't look for defences". Read carelessly, those contradict.

I do not think they do. A scanner answers "does this match a shape I already know", and on a large fresh scope that is worth doing once, cheaply, because a known shape that nobody patched is a real finding. What it cannot do is tell you anything about *this* system. So the two belong in different rows of the record: a scanner hit is a known-class finding with a date and a patch reference, and it must not be allowed to consume the reasoning budget. On a mature programme most scanner hits are duplicate checks wearing a finding's clothes.

**When to stop.** Kettle bails on a *belief*: after a week, the concept looked unrealistic, so he dropped it. v1.2's abandonment policy bails on *coverage*: a branch is exhausted when its interfaces, identities, states and representations have been tested, ruled out, blocked or marked not applicable, and `bypasses_attempted` is complete. Those two rules will disagree in practice, and the disagreement matters because one of them closes targets.

I would keep both, on different objects. Beliefs get bailed on quickly, because a belief that has stopped producing discriminating tests is dead weight whatever the coverage says. Cells get closed on coverage, because "I no longer believe in this" is how vercel got closed at 3.2%. The unit matters: bail on the question, not on the target.

### 1.3 The one sentence

All of it reduces to this: **a finding is a false belief the system holds about itself, and the job is to find the place where the system's behaviour and its own description of itself diverge, then be the first to notice.**

Kettle's anomalies, Curry's `%00` to `L`, the hidden password field, the second API to the same CloudKit container, the duplicate `X-Frame-Options` header. None of them is a class. Each is a place where two things that were supposed to be identical were not.

That sentence is the whole model. The rest of this document is how to make it operational in thirty minutes.

---

## 2. The model

Six moves. Each has one question, the thing it replaces, a way to notice you are not doing it, and what it leaves in the record. They are not strictly sequential: mapping feeds noticing, and noticing sends you back to mapping. But a lane that cannot say which move it is in is not thinking, it is working.

### 2.1 Choose the target

**The question:** what changed here in the last thirty days that nobody has had time to reason about?

Changed covers more than shipped code. A new asset, a new endpoint, a new subdomain, a new API version, a new client app, a newly published programme rule, a scope that widened, a payout that moved. Curry entered Apple because a programme page said it paid for impact regardless of listing. That is a rule change, and it was worth more than any scan he ran afterwards.

**Why it beats the alternative.** The alternative is choosing by familiarity or by headline payout. Both put you where everyone else is, which is the one place this team cannot win: rule zero in `_shared/OWNER-RULES.md` is "hunt where nobody is looking", and the duplicate rule is the same rule seen from the other side. New surface is not valuable because it is new. It is valuable because the people who built it have not yet reconciled it with the assumptions the rest of the system makes, and that reconciliation is where the divergences are.

**How you know you are not doing it.** You cannot say in one sentence what changed and when it changed. "It is a big programme" is not an answer. "Next.js 16.5.0 shipped the matcher change on this date" is.

**What it leaves in the record.** An entry row with four fields: what changed, the date, the source that says so, and the cheapest test that would tell you the target is dead. That last one is Kettle's fast-failure rule applied at the door: before committing a lane, spend an hour finding out whether there is anything here at all. If the answer is no, that hour is the whole cost.

### 2.2 Map the surface

**The question:** what are the objects, who owns them, and how many doors reach each one?

An object is a thing with an owner: an invoice, a project, a record, a deployment, a container, a file, a channel. A door is any way to reach it: a route, an API version, a client, a batch endpoint, an export, an SSR payload, a websocket, a job.

**Why it beats endpoint enumeration.** An endpoint is transport. The decision that matters is always about an object, and the decision is made somewhere specific: a handler, a policy, a middleware, a database rule. Frans spent three days learning "how certain assets connected to other assets", and the moment he had that, the bugs appeared. Curry's team built a dashboard of 25,000 servers before they "began targeting individual web servers that felt instinctively more likely to be vulnerable". The instinct came after the map, and it was an instinct about functionality, not about hosts.

**How you know you are not doing it.** You have a host list and no object list. You cannot name the object the next request you are about to send touches. You are testing transport.

**What it leaves in the record.** One row per object, in the shape v1.2 stage C already uses, with one addition:

```
object | doors (count, and what each one is) | identity that must own it | where the check lives (file:line or request) | readable locally?
```

The `doors` column is the one this document adds, because move 4 and section 3.1 both read it. A door count of one is a dead end for pair thinking. A door count of four is a lead.

**What to ignore, deliberately.** Marketing pages, hosts with no authentication, anything already carrying a verdict in the ledger (the lane brief's "do not re-walk" table exists for this), and any asset whose code you cannot read when the programme requires local reproduction. v1.2's readability gate is right and this document does not soften it.

### 2.3 Choose what to test

**The question:** which single mutation buys the most knowledge per minute?

Not "which check is next". The ledger already ranks cells by cost and score, and that ranking is the right answer to "which cell", not to "what do I do inside it". Inside a cell the choice is between hypotheses, and hypotheses are ranked by how much they would change your model if they came back either way.

**Why it beats running the class list.** A class list is a set of questions someone else already asked. Kettle's rule for automation is "make asking questions cheap", and his rule for noise is "specific > broad". Both point the same way: spend the mutation on the question that discriminates, not on the payload that covers.

**How you know you are not doing it.** The test cannot distinguish two beliefs. If both outcomes leave you thinking the same thing about the system, it was a scan with extra steps.

**What it leaves in the record.** The experiment contract v1.2 stage E already specifies, with the belief it discriminates written in the same row: hypothesis, baseline, one mutation, the expected-secure line, cost, and `discriminates: belief A vs belief B`. A test with no `discriminates` field is not an experiment.

### 2.4 Notice the inconsistency

**The question:** what did this just do that nothing in its own design says it should?

This is the move the whole model exists for, and it has one mechanical requirement: a difference needs a pair. You cannot see an inconsistency in one thing. So the work is to hold two things that should be identical and look at where they are not.

The pairs that have produced the findings in section 1:

| Pair | What should be identical | What the sources found |
| --- | --- | --- |
| UI vs API | the fields the client sends and the fields the server accepts | a hidden `password` input bound to the account (Curry, Apple) |
| Route A vs route B | the access decision for the same object | a PDF route with no ownership check next to a JSON route that had one (the invoice case already in `tawffik.github.io/reports/cross-tenant-invoice`) |
| API A vs API B | the protection of the same store | one CloudKit API needed a token, another took a session cookie (Rosén) |
| Documentation vs behaviour | what the spec says the input means | `%00` counted as four bytes then passed as three (Curry) |
| Version N vs N-1 | the fix covers the class, not the instance | the patch-first route, v1.2 stage D2 |
| Tenant A vs tenant B | the same viewer sees the same fields | the standard multi-tenant comparison |
| Single vs batch | the same checks run on both | batch endpoints are where per-item checks get skipped |
| Detail vs export | the gated field stays gated | v1.2 stage D check 5 |
| SSR payload vs API response | the same viewer gets the same fields | the framework case in section 3.2 |
| Control vs flow | the control's stated scope covers the flow | `X-Frame-Options: SAMEORIGIN, SAMEORIGIN` (Kettle) |
| Error vs success | the same authorisation runs on both paths | error handlers that skip the guard |
| Stated reason vs own state | the reason a tool gives for refusing, and what the tool's own state says | a draft reported "expired or was already deployed" while the console showed the agent deployed and Active (the Aiven console walk, 2026-12-06) |
| Same identity, two dates | a read that succeeded on a stated date, and a later refusal from the same identity against the same object | the agent credential named and read project bugcrowdninja-b0e3 on 2026-12-06, then reported zero projects and "Not a project member" on 2026-12-07 while the console account that owns the project was looking at a running service in it (the Aiven control run) |
| Two copies of a header, two spellings of a parameter | one of them is the one being checked | parameter pollution, header duplication |

**Why it beats pattern matching.** Pattern matching asks "does this look like a known bug". The anomaly asks "does this look like the system's own description of itself". The second question is the only one whose answer is specific to this target, which is also why it survives the duplicate check: a duplicate is a known bug on a known surface, and an anomaly is a new fact.

**How you know you are not doing it.** You have no pair. "It looked weird" is not an entry; "these two responses for the same object differ in this field, and nothing in the docs explains why" is.

**Check: a stated reason is a claim about the tool's own state, so read the state.** When a tool refuses with a reason - "not ready", "expired", "not a member", "already deployed", "cannot be created yet" - that reason is a statement about the tool's own state, and that state is usually readable on the same screen. Where the two disagree you have a pair, and the pair is an `anomaly` row in `programmes/<slug>/ANOMALIES.md`, not a sentence in a walk narrative. Prose does not survive the walk: nobody re-reads it, nothing counts it, and the compiler cannot see it. A row needs the two cells the compiler requires, what was seen and where it was seen, and it is the only form the next lane is guaranteed to read. The Aiven console walk is the case this check was written from: the draft answered "The agent draft has expired or was already deployed" while the agent existed as `service-status-reporter`, status Active. Both statements were on the same screen, they disagree, and the observation went into a paragraph. It is a row now, and the reason it needed a check is that the model already said a difference needs a pair, and the walk still wrote prose.

**What it leaves in the record.** An `anomaly` row, which is a new row type and the only structural addition this document makes:

```
anomaly | pair compared | what should have been identical | what differed | cheapest discriminating test | the belief it threatens | evidence ref
```

An anomaly is not a lead. A lead is a place you intend to look. An anomaly is something you have already seen and cannot explain. The difference matters for the ledger: an anomaly with no explanation is the most valuable thing a lane can leave behind, because it is the only row that tells the next lane something it could not have got from the index.

### 2.5 Prove it

**The question:** what is the smallest true sentence I can write, and what would make it false?

**Why it beats "I got a 200".** Because a 200 says the server answered. The repo already knows this: the BFLA write-up says it, the evidence bench says it ("an attack counts only when the canary or a read-back state change is observed"), and `gate.py` refuses to confirm without a run. What this move adds is the word *smallest*. Curry's impact proof was not "memory disclosure"; it was megabytes of memory grepped for RSA keys and plaintext passwords, which is a sentence a triager can check. Kettle's advice for sharing research is the same rule from the other side: show at least one example on a real application.

**How you know you are not doing it.** A chain step you did not run. Impact described in severity words rather than observed state. An alternate explanation you did not name and kill. A negative with no run that could have returned a row if the behaviour were there.

**Check: a successful read is a dated baseline.** Record the date with the read. A later refusal from the same identity against the same object is an anomaly carrying both observations, not a fresh negative. What it is for: an identity that loses access it held is either a platform change or a boundary the walk never noticed, and both are worth a row, and neither may be quietly recorded as a clean refusal. It is an integrity check on our own evidence, not a vulnerability class, and it never by itself becomes a finding.

**Check: a negative needs a control that could have shown the thing.** A negative - "the identity is scoped to its project", "the check rejects it", "the endpoint refuses the other tenant" - counts only when the same call, from the same identity, would have returned a row if the behaviour were present. When the object you are reading holds nothing, a refusal and an empty answer are the same observation, and the negative proves only that this tool reads nothing for this identity. The Aiven console walk is the case this check was written from: project A held zero services, so `aiven_service_list` never returned a row, and the 403 on project B could not be told apart from an identity that reads nothing anywhere. The control - one service in project A, the same prompt, the same tool - ran on 2026-12-07 and answered 403 on project A as well, which withdrew the negative: the walk's 403 had proved only that the tool reads nothing. Both the run and the withdrawal are in `programmes/aiven/console/FLOWS.md`, and the credential's loss of the access it held a day earlier is an anomaly row. Name the control before the test, the way the pair is named before the test: a control invented after the result is a story about the result.

**What it leaves in the record.** The evidence capsule v1.2 stage E and the gate already require, plus one line that is easy to skip and expensive to skip: the falsifier you actually attempted. Not the one you could imagine. The one you ran.

### 2.6 Know when to stop

**The question:** what can my model of this system still not explain?

Two stop conditions, and confusing them is how targets die early.

- A **cell** stops when it carries a verdict someone can read: tested clean, tested negative, candidate held, closed dead, or not applicable with a reason. That is v1.2's rule and it is correct.
- A **belief** stops when it stops producing discriminating tests. Kettle's bail rule. Also correct, and much faster.

A **target** stops only when every open anomaly has either a verdict or a named reason it cannot be proven here. Not when the lane's own surfaces are done.

**Why it beats coverage percentage.** Coverage is a count of cells, and cells are a grid someone drew before they knew the system. Vercel at 3.2% is the honest version of the failure: the lane walked four surfaces, found nothing, and the index recorded `dead`. The grid was not the target. The target was a set of systems with doors and objects, and nobody had finished explaining them.

**How you know you are not doing it.** You are closing because you are bored, because the surfaces you chose are done, or because the last three tests were negative. All three are signals about the lane, not about the target. The tell is a closing note with no `unexplained` list.

**What it leaves in the record.** The closing note, with two fields the current lane briefs do not have: `unexplained` (what the model still cannot account for) and `next_question` (the one question that would reopen this target, with the evidence that would answer it). A negative with no next question is a dead end that will be re-walked in a month by someone who does not know it was walked.

### 2.7 The scanner question, side by side

Kettle's slide puts it in four lines, and it is worth copying into the lane brief because it is the shortest statement of the difference I have found:

| A scanner asks | This model asks |
| --- | --- |
| Is this input embedded in a single-quoted string in a Twig template with no filtering? | If I send `\\`, does it come back as `'\'`? Does the response to `null` differ from the response to `hull`? |
| Does this response contain a stack trace? | Why does `\n` come back as a newline? |
| Is there a WAF in front of this? | Which requests does it block, and which ones does it let through that look the same to me? |
| Does this asset match a known vulnerable version? | What did the last three releases change, and did the fix reach the sibling? |

The left column is not wrong. It is cheap, and it belongs in the record. The right column is the only one that produces a fact about this target that nobody else has.

---

## 3. Applying it

### 3.1 Deriving the flow-pair axis

The reel that started this describes two hunters on the same target. One tested each endpoint alone. The other tested the relationship between flows. The reel calls the second one the intelligence layer.

I want to be precise about what is new here and what is not, because the temptation is to treat the idea as an insight when it is mostly a consequence.

**What is not new.** The repo already has this as stage D check 2, "sibling routes for the same object", with the invoice finding as its proof: `A` requests its own invoice as PDF and gets 200; `B` requests the same invoice as JSON and gets 403; `B` requests it as PDF and gets 200, same byte count. That is a flow pair, found by hand, before the reel existed. The general shape is also published: broken access control guidance has said for years that authorization must be enforced per object per request, and the whole class exists because implementations enforce it in some places and not others.

**What the model adds.** Two things.

First, the pair is not only two routes. Run move 2 and move 4 together and the axis falls out mechanically: for every object, list the doors. For every door, find the check. Any two doors with different checks are a pair. That generalises the reel's version, which is stuck on routes, to every case in the table in 2.4: two APIs (CloudKit), two representations (PDF vs JSON), two clients (web vs mobile), two renderers (SSR payload vs API), two parsers (the matcher and the handler), two versions in time (fixed vs unfixed).

Second, the axis has a direction. A pair is worth testing when the gap is *structural*, not accidental: when one door was added later, by a different team, for a different client, or under a different assumption about who the caller is. Frans's finding is the clean case. The token-protected API and the cookie-protected API were built for different callers, and the second one inherited a weaker idea of what "authenticated" means. The gap was not a mistake in one line of code. It was two designs meeting at the same data.

So the question a lane asks is not "which endpoint enforces less". It is:

> Which doors reach this object, which of them were built under a different assumption about the caller, and what does the weakest one check?

That question is derivable. Nobody has to be told it. That is the test the reel fails and this model has to pass: given the object list and the door list, the question appears on its own.

**What it leaves in the record.** A `flow_pair` row, which is an anomaly with the pair filled in:

```
flow_pair | object | door A + its check | door B + its check | the assumption that differs | the differential test | evidence
```

The `assumption that differs` column is what makes the row useful later. "Route B has no ownership check" is a finding. "Route B was built for the mobile client, which the team assumed was already authenticated" is a finding plus a reason, and the reason transfers to the next target with a mobile client.

### 3.2 Vercel, walked

`programmes/vercel/` is the right target to walk because it is the repo's own cautionary tale: 20 assets, 13 classes, 247 cells, 8 verdicts, and an index that called it dead. Its constraints are also unusually strict, which makes it a good test of whether the model survives contact with a real programme. No production testing, open source only, local reproduction, 5 QPS on scanners, working PoC with a complete chain required, and scanner output without a chain explicitly not eligible.

A lane has thirty minutes. Here is what it does, in order, with the record entries.

**Minute 0-5, read the record.** The lane brief, the ledger, `STATE.md`. It learns three things: the cache cell on Next.js is the cheapest open cell at score 3.5; there is already an untested lead saying "the cache key trusts `href` alone"; and the routing surface titled "what a request path is, matcher versus handler" carries a negative verdict.

The lane does not open a terminal yet. It reads `CLAIMS.md` (section 4) and finds nothing, because this is the first lane to write one.

**Minute 5-10, choose.** What changed: Next.js 16.5.0, and the matcher. The lane's entry row:

```
entry | next-js | what changed: 16.5.0 shipped, matcher semantics | date: from the release notes | source: release page | fast-failure test: can the matcher's grammar and the handler's routing be enumerated from the published source in under an hour | time box: 60 min
```

**Minute 10-20, map.** The object is a *request path*: the thing the middleware matches and the thing the handler routes. Two doors: the matcher, and the handler. The check that matters is whether the matcher's decision and the handler's decision agree about what the path is. The row:

```
object: request path | doors: 2 (matcher, handler) | owner: the deployment | check location: matcher config + route table, file:line | readable locally: yes
```

Now the lane reads the routing surface properly, and this is the move that matters. That surface carries a negative verdict, and its closing note says exactly what was tested: `/%61dmin` against a matcher that names `/admin`, on the theory that the matcher decodes once and the handler does not. It was closed because the matcher applies the same normalisation as the rest of the router, and because the whole family is a published advisory (GHSA-2mvv-9g7g-pfcg, with GHSA-492v-c6pp-mqqv and GHSA-26hh-7cqf-hhc6 as nearest relatives).

That is a good negative and the lane must not re-walk it. What it must notice is that the negative answers one belief: *the matcher and the handler decode a path the same way*. The surface is titled "what a request path is", which is broader than decoding. Encoding is one of maybe six ways two parsers can disagree about a path: trailing slash, case, dot segments, rewrite order, locale prefix, route group. The record has a verdict on one of them and calls the cell negative. That is the difference between a cell closing and a belief closing, and it is the exact shape of the vercel failure at a smaller scale.

**Minute 20-28, the questions.** Five of them, each with the record entry it would produce. This is what a lane actually asks:

**Q1. Which matcher shapes still differ from handler routing, beyond the encoding one already closed?** The pair is a request the matcher excludes and the handler serves. The expected-secure line: the set of paths the matcher skips and the set of paths the handler answers must not intersect, except where the handler does its own check. The lane does not start from a payload. It starts by enumerating the matcher's grammar and the router's grammar side by side and listing where they can disagree: trailing slash, case folding, dot segments, rewrite and redirect order, locale prefix, route groups, catch-all boundaries. Then it picks the shape with the largest structural gap, which is the one where the two grammars were written by different code.

Prior art to read before any test: GHSA-2mvv-9g7g-pfcg (the encoded-path family), GHSA-492v-c6pp-mqqv and GHSA-26hh-7cqf-hhc6 (the nearest relatives, one of them an incomplete fix), and the older `x-middleware-subrequest` bypass (GHSA-f82v-jwr5-mffw) which established that the middleware can be skipped entirely. The lane writes the dupecheck verdict before it writes the test:

```
dupecheck | routing | class has three published instances: header bypass (GHSA-f82v-jwr5-mffw), encoded path (GHSA-2mvv-9g7g-pfcg), incomplete fix on segment-prefetch routes (GHSA-26hh-7cqf-hhc6) | our version: 16.5.0 | verdict: class known, several instances fixed | what would still be new: a matcher shape not among the three, shown to reach a handler that does its own check nowhere | evidence: matcher grammar enumerated, gaps listed
```

**Q2. The cache lead says the cache key trusts `href` alone. What is the pair?** Two upstream responses for one `href`, or two requesters of one entry. The expected-secure line is Kettle's cache ladder in one sentence: an entry must not be readable by someone who could not have fetched it themselves. The cheapest mutation is local: one allowed host, two different responses behind the same path, two requesters. The record entry:

```
anomaly | pair: same href, two upstream bodies | should be identical: the entry a second requester receives | differed: (to be observed) | discriminating test: local repro, two hosts, one allowed href | belief threatened: "the cache key identifies the resource" | evidence: -
```

**Q3. Two parsers, one path: what does the AI SDK allowlist compare, and what does the transport use?** There is already a surface for the MCP prototype-name bypass, so the pair exists in the record. The question is whether the name that is checked and the name that is used are the same string after normalisation. This is the `%00` shape in a different costume, and the expected-secure line writes itself: the string compared must be the string used.

**Q4. Two renderers of one object: does the SSR payload carry a field the API gates?** For Nuxt, the pair is the data embedded in the server-rendered HTML and the same object fetched from the API by the same viewer. This is the hidden-field pattern from the Apple write-up, moved into a framework. It is a question, not a claim: the lane has to find whether Nuxt's payload serialisation applies the same field selection as the API response.

**Q5. What does the ledger still not explain?** At the end of the pass, this is the stop question, and the honest answer for vercel today is: one open anomaly (the cache lead), zero flow pairs, and 239 untouched cells that the model says not to walk. The next action is Q2, not cell 2.

**What the walk produces.** Four rows and one dupecheck verdict in twenty-eight minutes, and a next action that is a question rather than a cell. Compare with the lane brief's current start-here row, which sends the lane to the same cell but not to the same question: "a lead the record already wrote down and nobody ran" is a good instruction, and it is still an instruction. The model turns it into the pair, the expected-secure line and the dupecheck, which is the difference between a lane that runs a test and a lane that knows what the test is for.

One thing the walk exposes: the ledger has no place for `anomaly` or `flow_pair`. Both are rows a lane needs to leave behind, and neither fits `leads[]` as it stands. Section 4 proposes the smallest change that fixes it.

---

## 4. The lanes think together

He has asked for this repeatedly and the system has not done it. The reason is structural, not cultural: lanes are separate agents with separate transcripts. They cannot see each other's reasoning, and the only channel they have is their parent. A chat room would be a fourth thing nobody reads. So the mechanism has to work through the two things lanes already share: the repo, and the compiler.

### 4.1 The medium

One append-only file per programme: `programmes/<slug>/CLAIMS.md`. Not a document, a ledger of beliefs. Every lane reads it before it starts and writes to it before it stops. The lane brief gains one line at the top: *read CLAIMS.md; cite every claim you rely on, and every claim you contradict.*

That is the whole exchange mechanism. It needs no one to be awake at the same time, no shared session, and no message routing.

### 4.2 The write shape

One line per claim, seven fields:

```
claim-id | cell | belief | evidence ref | falsifier | status | lane + date
```

Example, two lanes on vercel:

```
C-001 | next-js/cache | the cache key identifies the resource, so two requesters of one href get the same entry only if they asked for the same thing | STATE.md:149 | fetch the same href from two identities with different upstream bodies | open | lane-a 06-12
C-002 | next-js/routing | the matcher and the handler parse the same path grammar, so a path the matcher skips is a path the handler refuses | advisory GHSA-f82v-jwr5-mffw | enumerate matcher grammar vs route table for one excluded shape | open | lane-b 06-12
```

Two rules make the file worth reading.

**A claim with no falsifier is a comment.** The compiler rejects it, or marks it `grade: comment` and excludes it from the board. This is the same discipline as v1.2's "a negative without a named check is not a record", applied to beliefs.

**A claim must name the cell it belongs to.** Otherwise it cannot be compared with anything, and comparison is the only thing this file is for.

### 4.3 Disagreement, and how it gets resolved

Two claims conflict when they make incompatible statements about the same cell and both are `open`. The compiler emits a dispute row:

```
dispute | cell | claim A | claim B | the observation that distinguishes them | cost of each test | owner
```

Resolution is by test, never by seniority, confidence, or who wrote first. The lane that owns the cheaper environment runs the discriminating test. The result is appended as a new claim that supersedes both, with a status drawn from the vocabulary v1.2 already uses: `hardened`, `documented_behaviour`, `duplicate`, `unprovable_here`.

A worked exchange, which is what he means by thinking together:

1. Lane A writes C-001: the cache key identifies the resource.
2. Lane B, on the routing surface, finds that the optimizer's internal fetch resolves a path differently from the external fetch, and writes C-003: the href is not the only input that determines the body.
3. The compiler sees C-001 and C-003 conflict on `next-js/cache` and emits a dispute with the distinguishing observation: fetch the same href twice, once with an internal-path-shaped input and once with a normal one, and compare the bodies.
4. Lane A runs it, because it holds the local repro. It writes C-004: the key does not distinguish the two, status `hardened` if the bodies match, or a new anomaly if they do not.
5. C-001 closes as superseded. C-003 closes as confirmed or killed.

Nobody had to be in a room. Lane B never knew lane A existed, and the compiler made the introduction.

### 4.4 What the compiler enforces

The ledger compiler already detects one class of contradiction: index versus ledger, which is how vercel's `dead` was caught. Extend it with three checks, in this order:

1. **Open claim versus terminal cell.** A cell cannot carry a terminal verdict while a claim on it is `open`. This is the rule that stops the 3.2% failure from happening again, because it makes "I finished" a claim the record can contradict.
2. **Two open claims, incompatible.** Emit the dispute row, and mark the cell `disputed`. A disputed cell is not terminal and cannot be closed by either lane alone.
3. **A claim with no falsifier.** Excluded from the board and reported in the compile output, the way the ledger already reports a stale input hash.

The board (`_INDEX.md` and the Notion view) then carries one new column: `claims`, showing open, disputed and settled counts. A target with three open claims and no dispute is a target two lanes are working on productively. A target with a dispute older than a week is a target where the cheapest test has not been run, and that is a fact worth seeing on the index.

### 4.5 What it costs, and what it does not do

The cost is one file read per lane and one compiler pass. The file is small: seven fields per line, and a mature target will have tens of lines, not thousands.

It does not do three things, and pretending otherwise would make it useless:

- It does not make lanes aware of each other in real time. That would need a chat room, and a chat room is the thing that does not get read.
- It does not resolve disagreements that need a person. Scope, licence, whether to spend a day on a bet: those go to main and then to him, with both claims and the test that would settle it, so the decision is one question rather than a debate.
- It does not replace the lane brief. The brief is the inbox; the claims file is the conversation; the compiler is the referee.

One failure mode to watch: lanes writing claims to look busy. The falsifier field is the defence. A claim that cannot be falsified cheaply is either already known or not worth writing, and the compiler should say so out loud rather than silently accepting it.

---

## 5. Sources

Primary sources only, read at the URLs below on 6 December 2026.

| Source | URL | What I took from it |
| --- | --- | --- |
| Kettle, "So you want to be a web security researcher?" | https://portswigger.net/research/so-you-want-to-be-a-web-security-researcher | The anomaly as a lead ("anything that makes you say 'this makes no sense'"); read the whole archive; abandon comfort; no idea is too stupid |
| Kettle, "How I choose a security research topic" | https://portswigger.net/research/how-i-choose-a-security-research-topic | Fast failure; fear as an indicator of the unknown; the hardest part is knowing when to bail and when to push |
| Kettle, "Hunting evasive vulnerabilities" (slides PDF, Nullcon Berlin 2022) | https://portswigger.net/research/hunting-evasive-vulnerabilities and https://portswigger.net/kb/papers/huntingevasivevulnerabilitiesslides.pdf | Why bugs stay hidden: visible defence, corrupted concept, fear, implausible idea, invisible chain-link; "look for behaviour, not technology"; the cache question ladder; "make asking questions cheap"; "specific > broad" |
| Curry, "Filling in the Blanks: Exploiting Null Byte Buffer Overflow for a $40,000 Bounty" | https://samcurry.net/filling-in-the-blanks-exploiting-null-byte-buffer-overflow-for-a-40000-bounty | The one-character echo as the cheapest oracle; a belief about normalisation falsified by behaviour |
| Curry, Buerhaus, Sadeghipour, Erb, Barnes, "We Hacked Apple for 3 Months" | https://samcurry.net/hacking-apple | Map before instinct; the hidden `password` field; team roles split by skill; a rule change as an entry reason |
| Rosén, "Hacking CloudKit" | https://labs.detectify.com/writeups/hacking-cloudkit-how-i-accidentally-deleted-your-apple-shortcuts/ | Three days of noise before the map; four APIs to one store; the token as a property of a door, not the data |
| Haddix, "The Bug Hunter's Methodology" repository | https://github.com/jhaddix/tbhm | The default order: recon, then mapping, then authorization and sessions, then tactical classes |
| Next.js advisory GHSA-f82v-jwr5-mffw | https://github.com/vercel/next.js/security/advisories/GHSA-f82v-jwr5-mffw | The header-based middleware bypass, the published instance that made matcher-versus-handler a known class |
| Next.js advisory family, as recorded in the repo | `programmes/vercel/LEDGER.json`, routing surface closing note: GHSA-2mvv-9g7g-pfcg (encoded path), GHSA-492v-c6pp-mqqv, GHSA-26hh-7cqf-hhc6 | The nearest relatives for Q1, and the reason the encoding shape must not be re-walked. Cited from the ledger, not fetched separately |
| Vercel, postmortem on the middleware bypass | https://vercel.com/blog/postmortem-on-next-js-middleware-bypass | What the fix covered, which is what a new question has to sit outside of |

Repo sources used for structure and constraints: `programmes/_INDEX.md`, `programmes/vercel/LANE-BRIEF.md`, `EXHAUSTION.md`, `LEDGER.json`, `_shared/OWNER-RULES.md`, and `hunt-method-layer-v1.2.md`.

---

## 6. What I could not verify, and what would change my mind

**Haddix's reasoning, beyond his order.** I read the TBHM repository structure and section list. I did not read or listen to the talks, so the only claim I make about him is that his published order puts mapping and authorization before tactical classes. If his talks say something that contradicts the order, section 1.2's first disagreement is weaker than I have made it.

**Kettle's talk audio.** The evasive-vulnerabilities page is an introduction and the slides are marked as supplementary. I used the slides, which are his, and I did not infer anything from the recording I have not read.

**The reel.** I have not watched it. I worked from its caption and from what main reported of the frames: two hunters, same target, one testing endpoints alone and one testing the relationship between flows. Everything I say about the flow-pair axis stands on the repo's own invoice finding and on Rosén's CloudKit post, which is a stronger footing than a reel, so the argument does not depend on the reel being described perfectly.

**Whether this improves yield.** Nobody knows. The claim that a reasoning layer beats a check list is a bet, and the only honest way to test it is the measurement v1.2 already specifies: actionable findings per ten hours, split by whether the check carried a belief and a falsifier. If two targets run this model and produce no more actionable rows than the same lanes did without it, the model is decoration and should be cut back to the anomaly row and the stop rule, which are the two parts with the strongest evidence behind them.

**The one thing I would fight for.** Of everything here, the rule I would keep if the rest were deleted is the one that closes targets on beliefs rather than cells, with an `unexplained` list in the closing note. Vercel was closed at 3.2% and the index believed it. That is not a methodology problem. It is a record that was allowed to say "finished" without saying what it could not explain, and no amount of coverage counting fixes a sentence nobody was required to write.

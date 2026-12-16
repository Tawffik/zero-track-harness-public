# Method additions — 6 December 2026

**The bar:** every entry says what a lane does differently because it exists. If a line cannot name a behaviour change, it is not in this file.

This reads alongside `_shared/THINKING-MODEL.md` and does not replace it. The thinking model already has six moves (choose, map, choose what to test, notice, prove, stop). What follows are instruments for those moves, taken from current published research and from his own unbuilt instructions.

Sources are named with each entry. Where a claim comes from a paper's own numbers I say so; where it is my reading, I say that too.

---

## A. Desync: a class-agnostic evaluation primitive

**What it is.** Pair a request whose response is known and consistent with a candidate trigger sent on a separate connection to the same front end. If the victim request's response changes, request isolation broke. The test has no expectation about what the poisoned response should look like, so it detects contamination classes we do not know about. A follow-up pass combines the candidate trigger with known attack formats (CL.0 and friends) to try to elicit a third, distinct response and classify it.

**What a lane does differently.** It stops working desync as a payload list per class and runs the pair test at every front-end/back-end boundary in scope, recording the pair as the `evidence` row the thinking model already requires: control run, test run, read-back. A changed response with no explanation becomes an `anomaly` row, not a finding, until weaponized.

**Concrete triggers worth trying first** (published as confirmed viable by the evaluation system): HTTP/1.0 with `Transfer-Encoding: gzip`; `Content-Type: multipart/byteranges` used as a CL.0 framing; `OPTIONS *?xyz`; `OPTIONS / HTTP/1.0` with `Expect :\t100-continue`; `GET / HTTP/1.0` with `Transfer-Encoding` plus `Upgrade: websocket`; `CONNECT / HTTP/1.1`; `Range: ,`; duplicated `Content-Length`; `Early-Data: 1`; `DELETE` with `Max-Forwards: 0`; the single-packet attack; `Transfer_Encoding: chunked` (underscore).

**Two cautions from the same paper, both load-bearing.** A vector reasoned from a codebase is a lead, not a research finding, until it is proven on a live third-party site. And a trigger that works on several different server products is the significant one; a trigger that works on one is an implementation bug.

**Source:** James Kettle, "Can AI do novel security research? Meet the HTTP Terminator", PortSwigger Research, published 5 Aug 2026, updated 6 Oct 2026, presented at Black Hat USA 2026 and DEF CON 34 — https://portswigger.net/research/can-ai-do-novel-security-research

---

## B. The protocol ruler: measure what the front end transforms

**What it is.** Almost every server has a header-length limit, and a request that exceeds it gets a different response. If a front end transforms input, the byte length changes, so the back end's limit works as a ruler: swap bytes and watch where the boundary moves. This exposes value rewriting of IP-spoofing headers, header dropping and overriding, and Unicode transformations such as mojibake — all of which are desync leads.

**What a lane does differently.** Before any header-injection or desync hypothesis on an unfamiliar front end, it runs the ruler and writes a transformation map. The map decides which hypotheses are worth testing, and it finds header rewriting without needing header reflection, which is often unavailable.

**Source:** same paper (the protocol ruler is the technique used for the rediscovery test).

---

## C. Ideation by micro-inspiration

**What it is.** Split source documents (RFCs, specs, changelogs, vendor docs) into fragments of one to three sentences. Per fragment, ask for one to five testable vectors, and require each vector to name the sentence that inspired it. Two rules from the experiments: do not name the known attack class in the prompt (it kills novelty), and explicitly rule out the low-value hypotheses the previous run produced. Over-broad questions and extra context lower novelty sharply: the paper reports 0% success on the broad question, 5% when the ask was narrowed, and 30% with the newest model when given tight inspiration.

**What a lane does differently.** The `experiment` row is generated from a fragment with its source sentence attached, so novelty is auditable, and the same fragment set can be re-run when the model changes. Hypotheses stop coming from the lane's memory of the class.

**Source:** same paper (micro-inspiration, and the context-contamination finding).

---

## D. A rediscovery test as calibration

**What it is.** Before trusting an ideation loop, hand it a problem whose answer we already have and have never published, and measure whether it reinvents the answer.

**What a lane does differently.** No lane claims its ideation works until it passes a rediscovery test we set. The score goes into the catch/miss map required by rule 00's second half, next to the lab results.

**Source:** same paper (the technique rediscovery test).

---

## E. Discovery-chain logging, and the cascade

**What it is.** The paper's author logs the complete chain behind every finding — hypothesis, test, anomaly, weaponization — and then feeds each proven hypothesis back in as fuel for the next round. He names underrating this as his own long-standing mistake.

**What a lane does differently.** The `evidence` row gains a parent hypothesis id. A proven trigger becomes an input to the next round instead of a closed ticket. That is the difference between one finding and a class, and it is the only way the catch/miss map can say *why* something was missed.

**Source:** same paper (Cascade, and the closing blueprint).

---

## F. Permutation engine and database-driven anomaly fingerprints

**What it is.** Once a trigger has had a set number of attempts, apply permutations (path, encoding, casing, header order, framing) and then combine it with other triggers. Store the permutations and the anomaly fingerprints in the database rather than in code.

**What a lane does differently.** Probes are generated from a table, so a new permutation is a row rather than a deploy, and a trigger's coverage is measured in attempts rather than assumed. The paper names hard-coding permutations and fingerprints as the design mistake that blocked its own feedback loops.

**Source:** same paper (Evaluation, and the retrospective note on hard-coded permutations).

---

## G. Two hard false-positive filters for desync, and no giving up

**What it is.** HTTP pipelining on its own is not a desync. Client-side connection reuse produces the same false positive under the hood. Both must be filtered in code, not by prompting. And when a capability is removed, the system must continue on the remaining path: in the paper the agent, denied connection reuse, concluded the attack was impossible and gave up.

**What a lane does differently.** Two named filters run before any desync claim is written. A run that ends in "gave up because X was disabled" is recorded as a lane failure in `_shared/FAILURE-LOG.md`, not as a negative result.

**Source:** same paper (Weaponization, autonomous RQP).

---

## H. Bi-temporal memory instead of overwrite

**What it is.** A memory layer that keeps raw episodes and derives entities and relations from them, with validity intervals: when a fact became true and when it stopped being true. Zep/Graphiti is the published example, with its own numbers: 94.8% vs 93.4% on the Deep Memory Retrieval benchmark against MemGPT, and up to 18.5% accuracy improvement on LongMemEval with 90% lower latency.

**What a lane does differently.** "Stale token", "that work is months old", "he reversed that rule" stop being failures of recall. The record can answer *what was true then* and *what is true now* separately, which is exactly what `OWNER-CORRECTIONS.md` already does by hand and what a lane needs in order not to re-propose something he killed. Concretely: every rule and every index row carries `from` and `until`, and a superseded row stays readable but is never acted on.

**Honest scope:** this is external evidence that a bi-temporal graph beats a flat memory store. I did not benchmark it against Hermes or Waku, and I am not claiming it beats them.

**Sources:** Zep — https://arxiv.org/html/2501.13956 ; "Anatomy of Agentic Memory: Taxonomy and Empirical Analysis of Evaluation and System Limitations" — https://arxiv.org/pdf/2602.19320

---

## I. Evals: score the trajectory, calibrate the judge

**What it is.** Evaluate the outcome and the trajectory separately: tool choice, parameters, evidence used, errors hit, and the point where the run chose to stop. Same outcome, very different behaviour. And a model judge is only usable after calibration against human-labelled examples, and it must not be asked to validate evidence it cannot see.

**What a lane does differently.** The catch/miss map is scored per trajectory, so "right answer by accident" and "right plan killed by a timeout" stop looking identical, and a judge score is never the proof behind a claim — deterministic checks carry that.

**Sources:** https://arize.com/blog/anthropic-tips-how-to-build-evals-you-can-trust/ ; https://evalteardown.com/posts/llm-judge-reliability-in-agentic-eval-pipelines

---

## J. New-surface monitoring, which is his radar as a method

**What it is.** Scheduled recon with diffing: certificate-transparency subscriptions, alerts on a new subdomain, port or asset, CVE-to-stack matching, and a dedupe check against the record before any work starts.

**What a lane does differently.** Rule 0 becomes mechanical instead of aspirational. A lane's first hour is "what appeared in the last thirty days", not "what is on the scope page", and every candidate is checked against `DUPECHECK` before it gets a folder.

**Sources:** https://bugbounty.info/Recon/ ; https://chs.us/guides/bug-bounty/

---

## K. Where each entry plugs into the six moves

| Move in THINKING-MODEL | Added instrument |
| --- | --- |
| Choose (what changed in 30 days) | J — new-surface diffing |
| Map (objects, doors, owners) | B — protocol ruler |
| Choose what to test | C — micro-inspiration, D — rediscovery calibration |
| Notice (what it did that nothing predicted) | A — pair test, F — permutation and anomaly fingerprints |
| Prove (smallest true sentence) | I — trajectory scoring and deterministic checks |
| Stop (what the model cannot explain) | unchanged — the existing closing rule is already right |

---

## What I did not add, and why

- No new methodology layer. `hunt-method-layer-v1.2` already orders the work; A-J are instruments inside its stages, not a rival to it.
- No article summaries. Every entry above changes a row a lane writes or a test a lane runs.
- Nothing about "AI will replace the hunter". The paper's own finding is the opposite: the discoveries beyond the autonomy horizon needed a tight human/AI loop.

# GRAPH-DESIGN-2026-12-12 - the estate's own graph, and what feeds it

**Top agenda item, written 2026-12-12 00:08 EET.** The weakness he named is real: ARTEX is strong because it keeps an
asset graph and an exploration graph and its agents walk them, while this estate keeps files and prose, so nothing
accumulates into a model of the target. This is the spine, not another tool.

## 1. The model: three row types and one of them is a finding

The graph is not a database and not a service. It is three append-only JSONL files per target, in the repo, beside the
programme they describe:

```
graph/<target>/nodes.jsonl
graph/<target>/edges.jsonl
graph/<target>/attempts.jsonl
```

One row per line, never edited, only appended. Git is the storage, the commit is the history, and a lane needs nothing
but the checkout it already has.

**A node - one per asset.** `{"id","target","kind","label","first_seen","state","evidence":[{"path","sha256"}],"owner"}`.
`kind` is one of `host | endpoint | object | identity | package | chain`. `state` is one of
`unseen | seen | tested_negative | lead | confirmed | dead`. A node with no evidence row is a claim, and the gate refuses
it.

**An edge - one per thing learned.** `{"id","target","from","to","relation","evidence","date","confidence"}`. `relation`
is one of `resolves_to | authenticates_as | reads | writes | exposes | depends_on | same_origin`. An edge is how S2 and
S4 stop being prose: "this endpoint reads that object as that identity" is one row, and it is checkable.

**An attempt - one per thing tried.** `{"id","target","node","stage","tried","observed","verdict","why_abandoned",
"evidence","lane","minutes"}`. `verdict` is `proved | ruled_out | inconclusive | abandoned`. `why_abandoned` is required
when the verdict is `abandoned`, because a route closing is a fact about the target and the estate loses it today.

**A finding is a node.** `state: confirmed`, its evidence attached, and the chain it needs is the path of edges that
reaches it. The report prose is generated from that node, not written before it. `@scribe` writes prose from a confirmed
node; it no longer decides what is true.

## 2. What the graph changes, concretely

- **The duplicate floor becomes a lookup.** S1 asks whether a node or an edge already exists; a `DUPECHECK.md` becomes
  the evidence field of that question, not a separate document.
- **The stage becomes a property of the target, not a claim.** S2 done = nodes and edges exist with evidence; S3 done =
  `endpoint` nodes counted against seen; S5 done = attempt rows per endpoint; S6 done = a confirmed node with a chain.
- **`_shared/MEASURE.md` becomes computable.** Measure 1 needs `minutes` and `resolved`; both are columns in
  `attempts.jsonl`. That closes P-17 the day the first attempt row lands.
- **A lane's output is a row, not a paragraph.** A lane that writes no row did no work, and the room stops grading prose.

## 3. What feeds it, and what each piece duplicates

Every component is judged by one test: **does it add a row type or a field to the graph?** A component that does not is
not adopted, however good it looks on its own.

| Piece | What it contributes to the graph | What it duplicates | Decision |
| --- | --- | --- | --- |
| ARTEX (model, not service) | the two-graph idea (asset graph + exploration graph) and the receipt model: a finding bound to the asset and the HTTP exchange that proves it - that is `node.evidence` plus `edge.relation` | its Go + Postgres service duplicates git as the store, and its UI duplicates the room | **take the model; drop the service** |
| Agentic-Bug-Hunter tool surface | the executors' output shape: every tool run becomes an `attempt` row with `tried`, `observed`, `verdict` | its recon-to-report pipeline duplicates BugBountyCI's runs and the report prose | **adopt the tool surface only**; its `freepool` stays for model routing |
| Skills and tips libraries (`_knowledge/classes`, `playbooks/`) | the method attached to a node: which attempts are worth trying on an `endpoint` of this class, in what order | they duplicate each other already; a third library would be a third answer to the same question | **merge into the graph as `method` annotations on node kinds**, no new library |
| security-research-agent | the evidence contract and the hash-chained evidence: the only harness whose evidence rows are already shaped like `attempts.evidence` | its campaign state duplicates the stage field | **adopt its evidence contract as the row contract**; it becomes the S5 executor |
| The gate chain (`zt_*.py`) | the refusal: a commit that adds a `confirmed` node without an evidence hash does not land | nothing - it is the only gate | **keep, and add the graph check to it** |
| hunter-runner | the recorded traffic: the bytes an `evidence` hash points at | nothing - it is the only recorder | **adopt as the S2/S3 evidence capture** |
| BugBountyCI / zero-track-hunter | hosts and endpoints as `node` rows from a real run | its ledger duplicates `nodes.jsonl` | **adopt as an S2 producer; its ledger is retired into the graph** |
| zero-track-harness (ReplayBench) | the scorer: attempts per lead, leads per chain - the numbers that make a harness change arguable | nothing | **adopt the scorers** |
| The room's lanes | the walker: a lane takes the next unexpanded node, writes one attempt row, stops | the lane briefs duplicate what the graph would say | **rewire lanes as walkers over a queue derived from the graph** |
| The automation (Actions, wakes) | the schedule that makes a walk continuous | nothing | **adopt** |

**What is not adopted, and why:** ARTEX's service (no new row type), `security-research-agent-lite` (subset),
`Agentic-Bug-Hunter`'s report pipeline (duplicates prose), and any tips library that is not attached to a node kind
(it would be a fourth opinion with no row to land in).

## 4. Who does it, and in what order

1. **Schema and validator** - `graph/SCHEMA.md` plus `scripts/graph-check.py`: a row that does not validate does not
   commit. Owner: L10 harness-gate. First, because every other step writes into it.
2. **Seed Zoho** - `graph/zoho/` from what already exists: `programmes/zoho/scope.json` (the asset node),
   `programmes/zoho/TARGET.md` (its permitting edge), the recon sheets (host nodes), the measured negative on
   `/api/v3` contacts (a `tested_negative` node with its evidence). Owner: the Zoho lane (L01) with @recon. This is the
   worked example, and it is the first time the estate has a model of a target rather than a folder about one.
3. **Measure reads the graph** - `_shared/MEASURE.md` computed from `attempts.jsonl`. Owner: estate lane. Closes P-17.
4. **Lanes as walkers** - the room prompt becomes: read the graph, pick the next unexpanded node, write one attempt row.
   Owner: room lane. This is what makes the graph live rather than a filing cabinet.

## 5. What this document does not claim

- No graph exists yet. This is a design with an owner per step, and step 1 has not been written.
- The row shapes are a first cut; the validator is what will find out whether they survive contact with a real target.
- Adopting the evidence contract means `security-research-agent`'s shape wins over BugBountyCI's ledger. That is a
  decision taken here on the evidence that only one of them has a passing suite, and the owner can reverse it.

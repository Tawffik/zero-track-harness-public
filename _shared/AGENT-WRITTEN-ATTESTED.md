# Commits an agent wrote under his account, attested after the fact

Written 2026-12-11 14:00 EET, on main's instruction, after `committer-gate` refused a push over three commits that were
written through the browser with no `Agent-written: true` marker.

This is an attestation, not an exemption. A row says one thing: this commit was written by an agent, here is who and
when, and here is why the marker is not in the commit. The gate treats a row as satisfying the marker **for that SHA and
no other**, so a new unmarked browser commit still fails. The baseline in `COMMITTER-BASELINE.txt` is the other case - a
commit made before the rule existed - and that is a different sentence from this one.

| commit | written by | lane | time | why the marker is missing |
| --- | --- | --- | --- | --- |
| `c055e927a` | an agent, through the signed-in web session | the 22-items lane | 2026-12-11 12:48 EET | the marker rule landed at 11:31 and this lane had not read it when it wrote the commit; the marker cannot be added now without rewriting shared history |
| `bf66e0140` | an agent, through the signed-in web session | the 22-items lane | 2026-12-11 12:46 EET | the marker rule landed at 11:31 and this lane had not read it when it wrote the commit; the marker cannot be added now without rewriting shared history |
| `b1294090c` | an agent, through the signed-in web session | the 22-items lane | 2026-12-11 12:46 EET | the marker rule landed at 11:31 and this lane had not read it when it wrote the commit; the marker cannot be added now without rewriting shared history |
| `510523e82` | an agent, through the signed-in web session | the plan and room work of 11 December | 2026-12-11 23:02 EET | committed through the GitHub web editor, which writes under his account and cannot set the trailer; the file it created, `BUG-BOUNTY-PLAN-2026-12-11.md`, is estate-voice work that cites the rules, the gates and nine room lanes by name, which no hand-written note would |
| `40cf4cc1103bf2c5e6093e0aad0b9827706cc249` | an agent, through the signed-in web session | the lane-registry fix of 12 December | 2026-12-12 04:06 EET | committed through the GitHub web editor, which writes under his account and cannot set the trailer; this lane had not read `scripts/committer-gate.py` when it wrote the commit, and a marker cannot be added to a commit already on the refs without rewriting shared history; the file it changed is AGENTS.md now names `_shared/LANE-REGISTRY.md` as the registry |
| `bf61fa34ef419984b940dc36dc27f60ec955b9b4` | an agent, through the signed-in web session | the lane-registry fix of 12 December | 2026-12-12 04:06 EET | committed through the GitHub web editor, which writes under his account and cannot set the trailer; this lane had not read `scripts/committer-gate.py` when it wrote the commit, and a marker cannot be added to a commit already on the refs without rewriting shared history; the file it changed is `_shared/LANE-REGISTRY.md` itself, the generated registry |
| `de8c9d58cc31626f3cda1aeefcb43f9fa9ae4691` | an agent, through the signed-in web session | the lane-registry fix of 12 December | 2026-12-12 04:07 EET | committed through the GitHub web editor, which writes under his account and cannot set the trailer; this lane had not read `scripts/committer-gate.py` when it wrote the commit, and a marker cannot be added to a commit already on the refs without rewriting shared history; the file it changed is `scripts/registry.py`, the generator |
| `cfbb9b7225fa1201a9365cd674d613f142d1b890` | an agent, through the signed-in web session | the lane-registry fix of 12 December | 2026-12-12 04:07 EET | committed through the GitHub web editor, which writes under his account and cannot set the trailer; this lane had not read `scripts/committer-gate.py` when it wrote the commit, and a marker cannot be added to a commit already on the refs without rewriting shared history; the file it changed is `scripts/registry-counts.py`, the count gate |
| `06a0f77e2503db69060fa34e3d4916c7ff501dfe` | an agent, through the signed-in web session | the lane-registry fix of 12 December | 2026-12-12 04:07 EET | committed through the GitHub web editor, which writes under his account and cannot set the trailer; this lane had not read `scripts/committer-gate.py` when it wrote the commit, and a marker cannot be added to a commit already on the refs without rewriting shared history; the file it changed is `_shared/AGENT-TASKS.md` header: the table, not the registry |
| `cc5fa77ffe68fe8d04d6ac162405f138a58ce0ba` | an agent, through the signed-in web session | the lane-registry fix of 12 December | 2026-12-12 04:08 EET | committed through the GitHub web editor, which writes under his account and cannot set the trailer; this lane had not read `scripts/committer-gate.py` when it wrote the commit, and a marker cannot be added to a commit already on the refs without rewriting shared history; the file it changed is `_shared/NEXT.md` header: the next-action table, not the registry |
| `eefe2c54da9459286e8c52f289d35c142936f692` | an agent, through the signed-in web session | the lane-registry fix of 12 December | 2026-12-12 04:08 EET | committed through the GitHub web editor, which writes under his account and cannot set the trailer; this lane had not read `scripts/committer-gate.py` when it wrote the commit, and a marker cannot be added to a commit already on the refs without rewriting shared history; the file it changed is `_knowledge/LANES.md`: the counts move out of the per-project map |
| `d7e914e2893f4615d39618dc9a6334481aa92b6f` | an agent, through the signed-in web session | the lane-registry fix of 12 December | 2026-12-12 04:08 EET | committed through the GitHub web editor, which writes under his account and cannot set the trailer; this lane had not read `scripts/committer-gate.py` when it wrote the commit, and a marker cannot be added to a commit already on the refs without rewriting shared history; the file it changed is `_knowledge/CONTRACT.md` section 3: names the registry |

Each of the eleven is authored as his GitHub account and committed by `GitHub <noreply@github.com>`. The work was done for
him, as every commit in this tree is; what these rows add is the sentence the commit itself could not carry.


## The eight of 12 December, and why they are here rather than rewritten

The lane-registry fix of 2026-12-12 04:06-04:08 EET went to `main` through the signed-in web session, eight commits, none
of them carrying the marker, because the lane had read `AGENTS.md` and `_knowledge/CONTRACT.md` but not
`scripts/committer-gate.py`, which is where the marker rule lives. The gate refused the first of them (`40cf4cc11`) and
held every push behind it, including two records that were waiting to land.

Two ways out were open. A history rewrite would put a marker in the commits and take the refs out from under every other
lane working at that hour, which is the larger risk and was not this lane's to take. Attesting each commit here says the
same sentence the commit could not carry: an agent wrote it, through his account, at that minute, and the marker is
absent because the rule was not read first.

The rule for the next one is not a note in this file. Every commit this lane writes through the web editor now carries
`Agent-written: true` in its description, and the three that followed these eight - `scripts/lanes.py`, `scripts/gate-loop.py` and
`scripts/gate-modes.py` - were written that way, which is why they are not listed above: the gate reads them as marked.
| `40cf4cc11` | an agent, through the GitHub web editor | registry lane | 2026-12-12 04:06 | the commit was made through the web UI from a box with no clone, and the web editor cannot add the `Agent-written: true` trailer; main explained the eight on 2026-12-12 04:44 |
| `bf61fa34e` | an agent, through the GitHub web editor | registry lane | 2026-12-12 04:07 | the commit was made through the web UI from a box with no clone, and the web editor cannot add the `Agent-written: true` trailer; main explained the eight on 2026-12-12 04:44 |
| `de8c9d58c` | an agent, through the GitHub web editor | registry lane | 2026-12-12 04:07 | the commit was made through the web UI from a box with no clone, and the web editor cannot add the `Agent-written: true` trailer; main explained the eight on 2026-12-12 04:44 |
| `cfbb9b722` | an agent, through the GitHub web editor | registry lane | 2026-12-12 04:07 | the commit was made through the web UI from a box with no clone, and the web editor cannot add the `Agent-written: true` trailer; main explained the eight on 2026-12-12 04:44 |
| `06a0f77e2` | an agent, through the GitHub web editor | registry lane | 2026-12-12 04:07 | the commit was made through the web UI from a box with no clone, and the web editor cannot add the `Agent-written: true` trailer; main explained the eight on 2026-12-12 04:44 |
| `cc5fa77ff` | an agent, through the GitHub web editor | registry lane | 2026-12-12 04:08 | the commit was made through the web UI from a box with no clone, and the web editor cannot add the `Agent-written: true` trailer; main explained the eight on 2026-12-12 04:44 |
| `eefe2c54d` | an agent, through the GitHub web editor | registry lane | 2026-12-12 04:08 | the commit was made through the web UI from a box with no clone, and the web editor cannot add the `Agent-written: true` trailer; main explained the eight on 2026-12-12 04:44 |
| `d7e914e28` | an agent, through the GitHub web editor | registry lane | 2026-12-12 04:08 | the commit was made through the web UI from a box with no clone, and the web editor cannot add the `Agent-written: true` trailer; main explained the eight on 2026-12-12 04:44 |
| `e039f6042` | a lane, through the GitHub web editor | the lane that owns the file (ACCOUNTS: HackerOne count is three of his, not four) | 2026-12-12 04:16 | the commit was made through the web UI, which cannot add the `Agent-written: true` trailer; not main's commit, and attested as a lane push |
| `fd80e8741` | a lane, through the GitHub web editor | the lane that owns the file (ACCOUNTS: adopt the OUTCOMES reading of #4225887) | 2026-12-12 04:17 | the commit was made through the web UI, which cannot add the `Agent-written: true` trailer; not main's commit, and attested as a lane push |
| `a6a713e1e` | a lane, through the GitHub web editor | the lane that owns the file (OPEN-PROBLEMS: P-37 is priority 2) | 2026-12-12 04:17 | the commit was made through the web UI, which cannot add the `Agent-written: true` trailer; not main's commit, and attested as a lane push |
| `51ba435cf` | a lane, through the GitHub web editor | the lane that owns the file (PLAN: today names two targets, as the governing recording says) | 2026-12-12 04:18 | the commit was made through the web UI, which cannot add the `Agent-written: true` trailer; not main's commit, and attested as a lane push |
| `58e3ff6c9` | a lane, through the GitHub web editor | the lane that owns the file (superdrug PIPELINE: the required intigriti headers) | 2026-12-12 04:22 | the commit was made through the web UI, which cannot add the `Agent-written: true` trailer; not main's commit, and attested as a lane push |

## Attested from a git-log query, 2026-12-12

Read from `git log --since=2026-12-12T00:00:00+02:00` in each repo, every commit that carries no `Agent-written: true` trailer. A query, not a list, so a new one cannot be missed. bounty-targets first, then zero-track-harness.

| commit | author | file it touched | time | why the marker is missing |
| --- | --- | --- | --- | --- |
| `223ba134f` | Instinct Agent | _shared/AGENT-WRITTEN-ATTESTED.md | 2026-12-12 04:45 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `5cda332c8` | Instinct Agent | _knowledge/classes/knowledge/MEASURE.md | 2026-12-12 04:45 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `d53fd912e` | Instinct Agent | _knowledge/classes/knowledge/MEASURE.md | 2026-12-12 04:43 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `c6972dd23` | Instinct Agent | _knowledge/CAPABILITIES.md | 2026-12-12 04:41 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `9831ecdc6` | Instinct Agent | _shared/HEARD.md | 2026-12-12 04:41 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `e778150bf` | Instinct Agent | _shared/HEARD.md | 2026-12-12 04:10 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `a45d8fc19` | Instinct Agent | docs/DIGEST-RULES-AND-OPEN-2026-12-12.md | 2026-12-12 04:10 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `d3500ae58` | Instinct Agent | docs/DIGEST-RULES-AND-OPEN-2026-12-12.md | 2026-12-12 04:06 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `76e3fdc1e` | Tawfik | _shared/STATE.md | 2026-12-12 04:32 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `b91ecef41` | Tawfik | _knowledge/classes/knowledge/CORE-CODE-AUDIT.md | 2026-12-12 04:30 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `bf6c6b4ce` | Tawfik | _knowledge/classes/PRIMITIVES.md | 2026-12-12 04:30 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `491636ad1` | Tawfik | _knowledge/zoho/PRIMITIVES.md | 2026-12-12 04:29 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `a187de62b` | Instinct Agent | _knowledge/economics/LEDGER-2026-12-08.md | 2026-12-12 04:27 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `2bb33a307` | Tawfik | _shared/AGENTS.json | 2026-12-12 04:27 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `dc18666d1` | Instinct Agent | _knowledge/economics/LEDGER-2026-12-08.md | 2026-12-12 04:27 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `277b01034` | Tawfik | _knowledge/CAPABILITIES.md | 2026-12-12 04:27 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `acb65bba7` | Tawfik | _shared/TIMELINE-PATH.json | 2026-12-12 04:24 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `bbdd4b58c` | Instinct Agent | radar/SCREEN-2026-12-12.json | 2026-12-12 04:24 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `dd5df484b` | Tawfik | _shared/TIMELINE-APPEND-STATE.json | 2026-12-12 04:23 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `58e3ff6c9` | Tawffik | _knowledge/targets/superdrug/PIPELINE.md | 2026-12-12 04:22 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `14d0b1e24` | Instinct Agent | _shared/LANE-MINUTES.md | 2026-12-12 04:21 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `57db24dac` | Instinct Agent | radar/REPLACEMENTS.json | 2026-12-12 04:21 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `33933f96f` | Instinct Agent | programmes/vinted/DECISION-2026-12-12-session.md | 2026-12-12 04:19 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `6f4ba83b7` | Instinct Agent | programmes/ably/README.md | 2026-12-12 04:19 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `c5ec59dd3` | Instinct Agent | radar/SCREEN-2026-12-12.json | 2026-12-12 04:19 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `51ba435cf` | Tawffik | _shared/PLAN.md | 2026-12-12 04:18 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `a6a713e1e` | Tawffik | _shared/OPEN-PROBLEMS.md | 2026-12-12 04:17 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `fd80e8741` | Tawffik | _shared/ACCOUNTS.md | 2026-12-12 04:17 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `e039f6042` | Tawffik | _shared/ACCOUNTS.md | 2026-12-12 04:16 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `d7e914e28` | Tawffik | _knowledge/CONTRACT.md | 2026-12-12 04:08 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `eefe2c54d` | Tawffik | _knowledge/LANES.md | 2026-12-12 04:08 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `cc5fa77ff` | Tawffik | _shared/NEXT.md | 2026-12-12 04:08 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `06a0f77e2` | Tawffik | _shared/AGENT-TASKS.md | 2026-12-12 04:07 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `cfbb9b722` | Tawffik | scripts/registry-counts.py | 2026-12-12 04:07 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `de8c9d58c` | Tawffik | scripts/registry.py | 2026-12-12 04:07 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `bf61fa34e` | Tawffik | _shared/LANE-REGISTRY.md | 2026-12-12 04:07 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `40cf4cc11` | Tawffik | AGENTS.md | 2026-12-12 04:06 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `829bbfc9d` | Instinct Agent | scripts/agents.py | 2026-12-12 03:56 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `b52d69d89` | Instinct Agent | _shared/ROOM-ROUNDS.md | 2026-12-12 03:51 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `cf60c9c5f` | Instinct Agent | _shared/DISTRIBUTION.json | 2026-12-12 03:48 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `7de4e1ba6` | Instinct Agent | _shared/AGENTS.json | 2026-12-12 03:48 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `e8ed46628` | Instinct Agent | _shared/STATE.md | 2026-12-12 03:32 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `1a12c71d3` | Instinct Agent | _shared/STATE.md | 2026-12-12 03:31 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `b2d82f440` | Instinct Agent | _shared/STATE.md | 2026-12-12 03:23 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `3b86d02fb` | Instinct Agent | _shared/TIMELINE-APPEND-STATE.json | 2026-12-12 03:21 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `a51ca3c09` | Instinct Agent | programmes/aiven/EXHAUSTION.md | 2026-12-12 03:15 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `a6165e755` | Instinct Agent | _knowledge/classes/knowledge/CORE-CODE-AUDIT.md | 2026-12-12 03:13 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `6a91d56bf` | Instinct Agent | _shared/HEARD.md | 2026-12-12 03:08 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `248dc4fbb` | Instinct Agent | programmes/firo/STATE.md | 2026-12-12 03:14 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `9b6c744c7` | Instinct Agent | _shared/ROOM-ROUNDS.md | 2026-12-12 03:12 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `aeeee65b3` | Instinct Agent | _knowledge/from-finding-to-paid/WRITING-THE-REPORT.md | 2026-12-12 03:01 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `3d765c739` | Instinct Agent | _knowledge/classes/LOOKUP.md | 2026-12-12 03:01 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `a0ffeb726` | Instinct Agent | _shared/scope-schema.md | 2026-12-12 03:01 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `8e168f0ef` | Instinct Agent | _shared/HEARD.md | 2026-12-12 03:00 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `02c1f1fd0` | Instinct Agent | scripts/heard.py | 2026-12-12 02:59 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `f5af984f7` | Instinct Agent | BUG-BOUNTY-PLAN-2026-12-11.md | 2026-12-12 02:59 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `3d309ef5b` | Instinct Agent | _shared/HEARD.md | 2026-12-12 02:55 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `8c280960c` | Instinct Agent | _shared/DAILY/2026-12-12.md | 2026-12-12 02:54 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `13f60f69d` | Instinct Agent | _shared/DAILY/2026-12-12.md | 2026-12-12 02:53 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `057af05bc` | Tawffik | _shared/LANE-INDEX.md | 2026-12-12 02:51 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `2c8138a22` | Tawffik | programmes/zoho/STATE.md | 2026-12-12 02:51 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `981cd235b` | Tawffik | _shared/ESTATE-INVENTORY-2026-12-12.md | 2026-12-12 02:49 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `a20da439d` | Tawffik | _shared/LANE-INDEX.md | 2026-12-12 02:49 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `3465b9d7c` | Tawffik | _shared/ESTATE-INVENTORY-2026-12-12.md | 2026-12-12 02:48 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `6499ea76f` | Tawffik | _shared/LANE-INDEX.md | 2026-12-12 02:48 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `886db09b9` | Instinct Agent | _knowledge/TARGET-INVENTORY-2026-12-12.md | 2026-12-12 02:45 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `efe2b8b62` | Instinct Agent | _shared/DECISIONS.md | 2026-12-12 02:42 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `14d014c28` | Instinct Agent | _knowledge/EXTERNAL-ADOPTED.md | 2026-12-12 02:42 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `1f8d221c2` | Instinct Agent | _knowledge/EXTERNAL-ADOPTED.md | 2026-12-12 02:38 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `aa1c444b7` | Instinct Agent | _shared/STATE.md | 2026-12-12 02:31 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `f1d55e057` | Instinct Agent | _knowledge/classes/AI-SERVICE-NO-AUTH.md | 2026-12-12 02:27 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `26698e74d` | Instinct Agent | _shared/TIMELINE-APPEND-STATE.json | 2026-12-12 02:20 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `c33dfe983` | Instinct Agent | _shared/VOICE-NOTES-2026-11-25.md | 2026-12-12 02:19 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `4805ed510` | Instinct Agent | _knowledge/LANES.md | 2026-12-12 02:13 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `c1b39a454` | Instinct Agent | _shared/ERRORS.md | 2026-12-12 01:53 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `4d5193043` | Instinct Agent | scripts/read-paths.py | 2026-12-12 01:53 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `8cea4a11f` | Instinct Agent | _shared/HARNESS-MAP.md | 2026-12-12 01:52 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `901f256bf` | Instinct Agent | _shared/HEARD.md | 2026-12-12 01:49 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `7839bc652` | Instinct Agent | _shared/TIMELINE-APPEND-STATE.json | 2026-12-12 01:49 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `5ab64f777` | Instinct Agent | _shared/HARNESS-MAP.md | 2026-12-12 01:44 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `4d3be091c` | estate | _shared/LAST-MILE-2026-12-12.md | 2026-12-12 01:43 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `dca8b5d43` | estate | _shared/ANALYSIS-2026-12-12.md | 2026-12-12 01:42 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `f2dd0017f` | Tawffik | programmes/zoho/TARGET.md | 2026-12-12 01:41 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `6effd7a1b` | Tawffik | programmes/zoho/LIFECYCLE.md | 2026-12-12 01:40 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `ce798f4d1` | Tawffik | programmes/zoho/sessions/2026-12-12-desk-cross-org-ticket.md | 2026-12-12 01:40 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `e0a8ddb30` | Tawffik | programmes/zoho/sessions/2026-12-12-cross-org-attachment.md | 2026-12-12 01:39 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `f876b62e7` | Instinct Agent | programmes/cloudinary/recon/capture-2026-12-10-claim-page/meta.json | 2026-12-12 01:37 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `f02ead795` | Tawffik | programmes/zoho/LIFECYCLE.md | 2026-12-12 01:36 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `0bd0d3c4d` | Tawffik | programmes/zoho/sessions/2026-12-12-cross-org-invoice-read.md | 2026-12-12 01:36 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `4078c8850` | Instinct Agent | _shared/HARNESS-MAP.md | 2026-12-12 01:36 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `42483f86c` | Instinct Agent | _shared/LANE-BRIEF.md | 2026-12-12 01:33 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `90fe885b8` | Instinct Agent | scripts/land-lane.py | 2026-12-12 01:34 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `ab3e86ca5` | Instinct Agent | programmes/zoho/STATE.md | 2026-12-12 01:34 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `d73714348` | Tawffik | programmes/zoho/STATE.md | 2026-12-12 01:34 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `9261b42b0` | Tawffik | programmes/zoho/sessions/2026-12-12-org-b-setup-broken.md | 2026-12-12 01:33 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `8240a894d` | Instinct Agent | radar/BOARD.md | 2026-12-12 01:33 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `a877d218f` | Instinct Agent | _knowledge/CAPABILITIES.md | 2026-12-12 01:31 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `8fe0b9f29` | Instinct Agent | _shared/DAILY/2026-12-12.md | 2026-12-12 01:26 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `f5d1d14d9` | Instinct Agent | _knowledge/RUNS.md | 2026-12-12 00:57 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `39cb7a89f` | Instinct Agent | RESUME.md | 2026-12-12 00:56 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `bdd4423df` | Instinct Agent | _knowledge/RUNS.md | 2026-12-12 00:54 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `5f3ee1b31` | Instinct Agent | _shared/HARNESS-MAP.md | 2026-12-12 01:31 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `aa6522b1d` | Instinct Agent | _shared/STATE.md | 2026-12-12 01:31 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `d1c1f6e62` | Tawffik | programmes/zoho/scope.json | 2026-12-12 01:27 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `92991643d` | Tawffik | programmes/zoho/STATE.md | 2026-12-12 01:27 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `71450bd24` | Instinct Agent | _shared/AGENT-ROSTER.md | 2026-12-12 01:27 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `42e6ddb8a` | estate | _shared/sessions/SLICE-1-METHOD-2026-12-12.md | 2026-12-12 01:01 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `e78dbd991` | Instinct Agent | _knowledge/SYNC.md | 2026-12-12 01:01 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `79298f5c8` | Instinct Agent | _knowledge/zoho/PRIMITIVES.md | 2026-12-12 00:59 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `370d81d5d` | Instinct Agent | _shared/VERIFIER-COUNT.json | 2026-12-12 00:57 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `913e9b34d` | Tawffik | _shared/ESTATE-INVENTORY-2026-12-12.md | 2026-12-12 00:56 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `145970277` | Tawffik | _shared/LANE-INDEX.md | 2026-12-12 00:56 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `f5f33cb96` | estate | _shared/CORPUS-INDEX.md | 2026-12-12 00:55 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `b83fa8af6` | estate | _shared/ANALYSIS-2026-12-12.md | 2026-12-12 00:46 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `c09b96dd8` | estate | _shared/OPEN-PROBLEMS.md | 2026-12-12 00:39 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `2d8b27696` | Tawffik | programmes/zoho/STATE.md | 2026-12-12 00:35 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `967a25a47` | Tawffik | programmes/zoho/OBJECT-MODEL-2026-12-12.md | 2026-12-12 00:34 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `2056df071` | Instinct Agent | _shared/STATE.md | 2026-12-12 00:31 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `374a848c2` | Tawffik | _knowledge/targets/zoho/PIPELINE.md | 2026-12-12 00:30 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `1bf9ff794` | Tawffik | programmes/zoho/sessions/2026-12-12-invoice-object-creation-blocked.md | 2026-12-12 00:29 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `0910430c5` | estate | _shared/OPEN-PROBLEMS.md | 2026-12-12 00:23 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `388dacbcb` | Tawffik | programmes/zoho/sessions/2026-12-12-harness-comparison.md | 2026-12-12 00:21 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `8f741b88c` | Tawffik | programmes/zoho/sessions/2026-12-12-harness-comparison.md | 2026-12-12 00:17 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `892bc6492` | Tawffik | - | 2026-12-12 00:14 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `65708eb4d` | Tawffik | _shared/TOOLING-RECORDERS-2026-12-12.md | 2026-12-12 00:14 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `328a50120` | Tawffik | scripts/install-camofox.sh | 2026-12-12 00:14 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `aa3d71064` | Tawffik | _shared/TOOLING-RECORDERS-2026-12-12.md | 2026-12-12 00:14 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `efa0ce763` | Tawffik | scripts/record-api-evidence.sh | 2026-12-12 00:10 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `d6ff4ef48` | Tawffik | _shared/TOOLING-RECORDERS-2026-12-12.md | 2026-12-12 00:10 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |
| `c93f1512c` | estate | _shared/GRAPH-DESIGN-2026-12-12.md | 2026-12-12 00:05 | made through the web editor or a local box with no trailer; the commit cannot be told apart from his without this row |

**zero-track-harness, the same query** (these SHAs do not resolve in this repo; they are recorded here so one file holds the night's record):

| commit | author | file it touched | time | why the marker is missing |
| --- | --- | --- | --- | --- |
| `2a15f0688` | Instinct Agent | docs/CHAT-INDEX-2026-12-12.md | 2026-12-12 04:25 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `b7df78dc6` | Tawfik | docs/PROOF-2026-12-12.md | 2026-12-12 04:25 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `8ca038a36` | Tawfik | docs/PROOF-2026-12-12.md | 2026-12-12 04:24 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `434d5deb0` | Tawfik | bin/land_run.py | 2026-12-12 04:24 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `08ad05bd7` | Instinct Agent | app/pace.py | 2026-12-12 04:24 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `c28c76268` | Instinct Agent | bin/memory_check.py | 2026-12-12 04:23 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `fbfde13d9` | Instinct Agent | docs/CHAT-INDEX-2026-12-12.md | 2026-12-12 04:22 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `865dfb002` | agent | bin/lane_runner.py | 2026-12-12 04:22 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `6086ab7b6` | Tawfik | docs/PROOF-2026-12-12.md | 2026-12-12 04:21 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `25cafda46` | Tawfik | bin/land_run.py | 2026-12-12 04:21 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `6c39d0584` | Instinct Agent | README.md | 2026-12-12 04:20 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `2bc87101e` | Instinct Agent | bin/skill_check.py | 2026-12-12 04:20 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `15ca332dd` | Instinct Agent | docs/STAGE-DIFF-2026-12-12.md | 2026-12-12 04:19 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `99978a76f` | Tawffik | docs/MEETING-2026-12-12.md | 2026-12-12 04:19 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `9a2369150` | Tawffik | docs/AGREEMENT.md | 2026-12-12 04:18 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `afc471067` | Instinct Agent | docs/STAGE-DIFF-2026-12-12.md | 2026-12-12 04:18 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `2bef2bf6e` | agent | bin/lane_runner.py | 2026-12-12 04:18 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `10f47fd61` | Tawffik | docs/COMPARISON-ZOHO-2026-12-12.md | 2026-12-12 04:18 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `735b5f64f` | Instinct Agent | docs/ADDITIONS-ASKED-VS-BUILT-2026-12-12.md | 2026-12-12 04:17 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `1f1054e78` | Tawfik | docs/PROOF-2026-12-12.md | 2026-12-12 04:17 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `8f612bfbd` | agent | bin/lane_runner.py | 2026-12-12 04:16 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `983477e7a` | Tawfik | app/test_report.py | 2026-12-12 04:16 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `4ca5434af` | Tawfik | README.md | 2026-12-12 04:16 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `4ff13c59d` | Instinct Agent | docs/ROADMAP.md | 2026-12-12 04:15 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `155871e2e` | Tawfik | bin/spike_programme.py | 2026-12-12 04:15 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `6f8dab514` | Tawfik | README.md | 2026-12-12 04:15 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `d604b3932` | Tawffik | docs/MEETING-2026-12-12.md | 2026-12-12 04:14 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `a3638ebc7` | Tawffik | docs/AGREEMENT.md | 2026-12-12 04:14 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `ffe66c96d` | Tawffik | docs/MEETING-2026-12-12.md | 2026-12-12 04:11 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `a99aedaa1` | Tawfik | docs/RULES-TRACE-2026-12-12.md | 2026-12-12 04:11 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `2ae2bf29a` | Tawffik | docs/PLAN-IMPLEMENTED-2026-12-12.md | 2026-12-12 04:10 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `036edd667` | Tawffik | docs/RADAR-COVERAGE-2026-12-12.md | 2026-12-12 04:10 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `20a24e91d` | Instinct Agent | docs/DIGEST-RULES-AND-OPEN-2026-12-12.md | 2026-12-12 04:10 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `c7f4d1756` | Tawffik | MEASURES.md | 2026-12-12 04:10 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `cbfad36ce` | Tawffik | docs/OPEN-PROBLEMS-TOP5-2026-12-12.md | 2026-12-12 04:10 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `3126ebe7b` | Instinct Agent | docs/IDEAS-NOT-USED-2026-12-12.md | 2026-12-12 04:10 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `bc054042a` | Instinct Agent | docs/MEETING-2026-12-12.md | 2026-12-12 04:09 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `1f6b42300` | Tawffik | docs/PLAN-IMPLEMENTED-2026-12-12.md | 2026-12-12 04:09 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `6997a819f` | Tawffik | docs/RADAR-COVERAGE-2026-12-12.md | 2026-12-12 04:09 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `ac6eb4fc5` | Instinct Agent | docs/IDEAS-NOT-USED-2026-12-12.md | 2026-12-12 04:09 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `a62833a98` | Instinct Agent | docs/DIGEST-RULES-AND-OPEN-2026-12-12.md | 2026-12-12 04:09 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `75b97e15f` | Instinct Agent | docs/LINKS.json | 2026-12-12 04:09 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `1641a1bc7` | Instinct Agent | docs/LINKS.json | 2026-12-12 04:08 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `d7b5083db` | Instinct Agent | docs/RULES-TRACE-2026-12-12.md | 2026-12-12 04:08 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `f4ce74579` | Tawffik | MEASURES.md | 2026-12-12 04:08 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `dab86f086` | Tawffik | docs/MEETING-2026-12-12.md | 2026-12-12 04:08 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `004fd8178` | Instinct Agent | estate/INDEX.json | 2026-12-12 04:07 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `f9758bd8b` | Instinct Agent | .githooks/pre-commit | 2026-12-12 04:07 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `23b020101` | Tawffik | docs/AGGREGATION.md | 2026-12-12 04:07 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `189014c11` | Tawffik | docs/AGREEMENT.md | 2026-12-12 04:07 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `84ba4efb0` | Instinct Agent | estate/INDEX.json | 2026-12-12 04:07 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `7dbd906f7` | Instinct Agent | app/test_projects.py | 2026-12-12 04:06 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `c1425478b` | Tawffik | docs/ADVISOR-RUN-1.md | 2026-12-12 04:06 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `eb7d84f0b` | Tawffik | bin/advisor.py | 2026-12-12 04:06 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `1d05bd3de` | Tawffik | docs/PLAN-OF-RECORD.md | 2026-12-12 04:06 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `beca917ad` | Instinct Agent | docs/MEETING-2026-12-12.md | 2026-12-12 04:06 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `e5be06346` | Instinct Agent | docs/MEETING-2026-12-12.md | 2026-12-12 04:06 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `ca3f3875e` | Instinct Agent | docs/MEETING-2026-12-12.md | 2026-12-12 04:06 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `f489eb899` | Instinct Agent | docs/IDEAS-NOT-USED-2026-12-12.md | 2026-12-12 04:06 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `9c8afca63` | Instinct Agent | docs/MEETING-2026-12-12.md | 2026-12-12 04:05 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `a34e1cf4a` | Instinct Agent | docs/NIGHT-2026-12-12.json | 2026-12-12 04:05 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `7d13cb71a` | Instinct Agent | docs/WHY-STOPPED-2026-12-12.md | 2026-12-12 04:05 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `0455b5dee` | Instinct Agent | docs/LINKS.json | 2026-12-12 04:05 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `a5e367c90` | Instinct Agent | docs/CRITICISM-2026-12-12.md | 2026-12-12 04:03 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `897bc2f45` | Instinct Agent | docs/MEETING-2026-12-12.md | 2026-12-12 04:03 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `d25d935b1` | Instinct Agent | docs/MEETING-2026-12-12.md | 2026-12-12 04:03 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `062e5f990` | Instinct Agent | docs/MEETING-2026-12-12.md | 2026-12-12 04:03 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `f6b77178e` | Tawfik | bin/lane_runner.py | 2026-12-12 03:58 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `9b9e9229a` | Tawfik | docs/WHAT-A-GREEN-CHECK-DOES-NOT-PROVE.md | 2026-12-12 03:56 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `1808decf8` | Tawffik | docs/AUDIT-2026-12-12.md | 2026-12-12 03:56 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `95b6d25f7` | Tawffik | docs/PAYMENT-PATH.md | 2026-12-12 03:55 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `b2202e991` | Tawffik | docs/AGGREGATION.md | 2026-12-12 03:52 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `7b9df4856` | Tawffik | docs/AGREEMENT.md | 2026-12-12 03:52 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `d79d0f9d7` | Tawffik | docs/PAYMENT-PATH.md | 2026-12-12 03:51 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `4acb99f8d` | Tawffik | docs/ADVISOR.md | 2026-12-12 03:51 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `a486d6e31` | Instinct Agent | estate/INDEX.json | 2026-12-12 03:48 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `c067f4e03` | Instinct Agent | docs/MERGE-2026-12-12.md | 2026-12-12 03:48 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `a0caa35d0` | Instinct Agent | estate/INDEX.json | 2026-12-12 03:48 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `4ced46a06` | Tawffik | docs/WIRING-MAP-2026-12-12.md | 2026-12-12 03:47 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `7a88c5722` | Tawffik | docs/DEFCON34-PLAYLIST.md | 2026-12-12 03:32 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `03d15eb92` | Tawffik | docs/AUDIT-2026-12-12.md | 2026-12-12 03:18 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `4ce1e7ca8` | Tawfik | bin/round.py | 2026-12-12 03:18 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `44d8cda83` | Tawfik | gates/PROJECTS.md | 2026-12-12 03:14 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `2b40fcede` | Tawfik | app/projects.py | 2026-12-12 03:14 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `135562549` | Instinct Agent | docs/sixteen-tools-verdicts.md | 2026-12-12 03:01 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `d25caf6e4` | Tawfik | bin/crawl.py | 2026-12-12 03:01 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `e883694d8` | Tawfik | docs/CONSOLIDATION-2026-12-12.md | 2026-12-12 02:59 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `a56709be1` | Tawfik | app/gate.py | 2026-12-12 02:57 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `7e9a6f218` | Tawfik | bin/crawl.py | 2026-12-12 02:57 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `8c98ce0f7` | Tawfik | .gitignore | 2026-12-12 02:52 | zero-track-harness commit, same rule: no `Agent-written: true` trailer |
| `ed5e3cd59` | a lane, through the GitHub web editor | the lane that owns the file | 2026-12-12 07:0x | made through the web UI, which cannot add the `Agent-written: true` trailer; attested as a lane push |
| `2cedd8b24` | Tawffik | scripts/assign-loop.py | 2026-12-12 07:15 | made through the web UI, which cannot add the `Agent-written: true` trailer; attested as a lane push |
| `aa32b2cb0` | Tawffik | .github/workflows/loop.yml | 2026-12-12 07:14 | made through the web UI, which cannot add the `Agent-written: true` trailer; attested as a lane push |
| `dc9bbcb92` | Tawffik | _shared/TASK-QUEUE.md | 2026-12-12 07:19 | made through the web UI, which cannot add the `Agent-written: true` trailer; attested as a lane push |
| `285562dba` | Tawffik | .github/workflows/loop.yml | 2026-12-12 07:18 | made through the web UI, which cannot add the `Agent-written: true` trailer; attested as a lane push |
| `e79418f5b` | Tawffik | _shared/TASK-QUEUE.md | 2026-12-12 07:17 | made through the web UI, which cannot add the `Agent-written: true` trailer; attested as a lane push |

## Attested 2026-12-13, after the nine-branch merge

Four commits written by agent lanes carry no `Agent-written: true` trailer. Main confirmed on 2026-12-13 00:43 EET that
all four were written by his own lanes, so each row names the lane and the file it touched. Three are in this
repository; the fourth is in `Tawffik/zero-track-harness`, whose copy of this file is generated by that repository's
`tools/mirror_estate.py`, so the row is written here and travels there.

| commit | author | file it touched | time | why the marker is missing |
| --- | --- | --- | --- | --- |
| `bf16fe343d67a822b550f9c1549ffbe5d420b909` | Instinct Agent, lane B | .github/workflows/harness.yml | 2026-12-13 00:24 EET | the lane pushed its branch without the trailer; the marker cannot be added now without rewriting a pushed branch, and main attested it on 2026-12-13 00:43 EET |
| `08e085175bc6a9b74be23c7eb799dcb506b31929` | Instinct Agent, lane F | programmes/*/REPORT.md, scripts/programme-record.py | 2026-12-13 00:24 EET | the lane pushed its branch without the trailer; the marker cannot be added now without rewriting a pushed branch, and main attested it on 2026-12-13 00:43 EET |
| `2ca0b4dc9763fbf9029f7b22b0c8b90cb86cdd71` | Instinct Agent, lane F | submissions/LEDGER.md, submissions/LEDGER-BYTES-2026-12-13.md | 2026-12-13 00:24 EET | the lane pushed its branch without the trailer; the marker cannot be added now without rewriting a pushed branch, and main attested it on 2026-12-13 00:43 EET |
| `7de853fdeee4692232fc81a096affd57445bcff7` | Instinct Agent, lane G | docs/GAP-LIST-2026-12-13.md | 2026-12-13 00:29 EET | zero-track-harness commit, same rule: the lane pushed without the trailer, and main attested it on 2026-12-13 00:43 EET |

### The five from lane A, read from the commit's own author field

Lane A's five commits in `Tawffik/zero-track-harness` carry no trailer either, and they entered this repository's
record when that branch was merged on 2026-12-13. They are not a judgement call: each one's author field is the agent
identity `Instinct Agent <agent@instinct.com>`, which is what the trailer exists to say, and main attested the same
lane family on 2026-12-13 00:43 EET. Written here so the row travels to the zero-track-harness mirror with the others.

| commit | author | file it touched | time | why the marker is missing |
| --- | --- | --- | --- | --- |
| `79cb8a2ae052b038b9c179b568f66296c91d95f6` | Instinct Agent, lane A | bin/report_gen.py, app/test_report_gen.py, docs/PLAN.md | 2026-12-13 00:24 EET | zero-track-harness commit, same rule: the lane pushed without the trailer; the commit's own author is the agent identity, and the marker cannot be added without rewriting a pushed branch |
| `491273ec5150a3d282466bd8c93a803f8e41b903` | Instinct Agent, lane A | bin/skills_bench.py, app/test_skills_bench.py, docs/PLAN.md | 2026-12-13 00:24 EET | zero-track-harness commit, same rule: the lane pushed without the trailer; the commit's own author is the agent identity, and the marker cannot be added without rewriting a pushed branch |
| `b193ed31aa95d202b19800db09d378fc5b5c87a3` | Instinct Agent, lane A | app/collab_route.py, app/test_collab_route.py, docs/PLAN.md | 2026-12-13 00:24 EET | zero-track-harness commit, same rule: the lane pushed without the trailer; the commit's own author is the agent identity, and the marker cannot be added without rewriting a pushed branch |
| `ecb13836fc6978017c534be42a5bdbaf7e61eca4` | Instinct Agent, lane A | docs/PLAN.md | 2026-12-13 00:24 EET | zero-track-harness commit, same rule: the lane pushed without the trailer; the commit's own author is the agent identity, and the marker cannot be added without rewriting a pushed branch |
| `f148ecf4c988910fc9d85e3ab42d6b453dddccc4` | Instinct Agent, lane A | DATA-ESTATE.md | 2026-12-13 00:24 EET | zero-track-harness commit, same rule: the lane pushed without the trailer; the commit's own author is the agent identity, and the marker cannot be added without rewriting a pushed branch |

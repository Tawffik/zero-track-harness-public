# Patch: the harness chain runner, and the agent task table with its benchmark and alarms

**Lane that wrote it:** harness build, 2026-12-08, handed up by main. This lane has the GitHub
integration read side only (no commit, no branch, no credential) and no clone, so it did not land
these files. Every path below is the exact target path. The harness lane owns `scripts/` and
`_shared/` gate files, so the files land under its row in `_knowledge/LANES.md`, and the commit
message should name it.

**What he asked for, in his words, 2026-12-07:** at 00:34 "الهارنس مقصدش شغل بس اقصد المشورع نفسه نفسه
يكمل كله"; at 00:29 "لازم في جدول مهمام ليهم ومفيش حد يبطل غير لما يخلص ماهمه وفي بنش مارك يقيس بيه نجاح
المهمه من خلال نتيجه"; at 00:30 "اي هيربط كل ايجنت بجداول مهام دائم يرجع لي لما يقف وميقوفش خالص ولو عطل
ررجع لينا". Source: `_shared/OWNER-WORDS-2026-12-07.md`, rule 70 and rules 45/46.

## Why the harness itself was not built

`_shared/BUILD.md` section 1 states the harness as one chain, and `.github/workflows/loop.yml` is
that chain. Since 2026-12-07 16:38Z this repository has no Actions runner, so the workflow cannot
run: the chain existed only as a file that no process executed, and the accepted gate is the local
loop. There was also nothing that ran the links in order on a machine and left behind where it
stopped, which is why the harness read as work around it rather than the thing itself.

## Files, with their target paths

| target path | what it is |
| --- | --- |
| `scripts/harness-run.py` | the chain runner: the nine links in order, each one's result checked, the state written |
| `_shared/harness-links.json` | the chain as data: the command per link and the artifacts it must produce |
| `scripts/target-structure.py` | the structure link he named in voice note 08: what the repo holds of a target's scope, endpoints, JavaScript, flows, services and attempts |
| `scripts/harness-run-selftest.py` | proves the runner refuses: exit 0 with nothing written, exit 2, a missing script |
| `scripts/agent-table.py` | reads the task table, refuses a row it cannot measure or cannot return, measures every benchmark, writes the benchmark page and the alarm page |
| `_shared/AGENT-TASKS.md` | the permanent table: one row per lane, its agent, its result, its benchmark, its alarm, where it returns to |
| `scripts/agent-table-selftest.py` | proves the table gate refuses: no benchmark, an activity benchmark, an agent with no row, a stalled row, a lane nobody works, a false "done", a blocked row that cannot return |
| `_shared/HARNESS-CHAIN.md` | one page for a fresh agent after a reset: what the chain is, how to run it, where the state is |

## The rule the runner enforces, and why

A link that declares artifacts passes only when the run created or changed one of them. Exit zero
with nothing written is `EMPTY`, the chain stops, and the run is red. That is the shape of the
estate's own recurring failure: a fetch that returns nothing looks exactly like a quiet day, and a
compiler that parses zero rows is confident and empty.

## What runs, and the command that proves each one

Run on 2026-12-08 by this lane, in a scratch tree, because it had no clone of the estate.

1. **The runner refuses a link that produced nothing.**
   `python3 scripts/harness-run-selftest.py` -> `all cases behaved`, exit 0. Five cases:
   `A every link produces its result`, `B exit 0 and nothing written is EMPTY, not a pass`,
   `C a link that exits 2 stops the chain`, `D a link whose script is absent is MISSING and nothing
   runs`, `E --print reads the state back after the run`.

2. **A real link, end to end, from a live source.**
   `python3 scripts/harness-run.py --repo .` over a tree holding the estate's own
   `scripts/zt_cve.py` ->
   `harness-run: cve PASS - produced 1 artifact(s): _shared/CVE-LEDGER.md`, exit 0, and
   `_shared/CVE-LEDGER.md` written at 2026-12-08T16:01:31Z with **60 advisories, 30 critical and 30
   high**, read from `api.github.com/advisories`. This is the link `_shared/BUILD.md` still calls
   missing, run for real by the runner.

3. **The table gate refuses what it says it refuses.**
   `python3 scripts/agent-table-selftest.py` -> `all cases behaved`, exit 0. Ten cases, including
   `C a benchmark that counts commits` (refused: activity is not a result) and
   `D an agent in the registry with no row` (refused).

4. **The table joins against the real lane registry.**
   `python3 scripts/agent-table.py --repo . --write` with the real `_knowledge/LANES.md` (41 table
   rows, 15 distinct agent ids) ->
   `agent-table: 18 row(s), 18 measured, 0 refused, 2 alarm(s)`.
   Zero refused means every agent id in the real registry has a row, and no row names an agent the
   registry does not carry. The two alarms are the two lanes the registry itself says nobody works:
   `AT-10 Chain runner` and `AT-14 Radar board`, each printed with the channel it returns to.

5. **The structure link reports per target, and can say no on demand.**
   `python3 scripts/target-structure.py --repo . --all --write` on a tree with a complete programme
   -> `demo 6 of 6 parts`, exit 0, and `_shared/TARGET-STRUCTURE.md` written part by part with what
   matched. On a bare programme -> `empty 0 of 6 parts - missing: scope, endpoints, js, flows,
   services, attempts`, and `--strict` exits 2. It reports by default on purpose: a structure gate
   that fires because a lane named its file something else teaches lanes to distrust the gate.

6. **The alarm page is written.**
   `_shared/ALARMS.md` after that run carries both rows with `no agent is working this lane` and
   `returns to main agent-01M80KM63GD47E9MXKG17X0HB3`. `_shared/AGENT-BENCHMARK.md` carries the
   number each benchmark gives, per lane.

**Caveat kept with the numbers.** Case 4 ran against a partial tree: the real `_knowledge/LANES.md`,
`AGENTS.md` and both owner-word files, and nothing else. Lanes whose benchmark globs point at files
that are not in that tree read `0 of N` there, which is an artefact of the partial tree and not a
statement about the estate. `AT-03 Harness gate` reads `0 of 1` for a real reason: no run of the
chain has ever written `_shared/HARNESS-STATE.json` in the estate. The first full run on a real
checkout is what settles the rest.

## The wiring, which is a patch to two files this lane does not own

1. `scripts/gate-loop.py`, in `GATES`, after the `gate-modes` row:

```python
    ("harness-run", [sys.executable, "scripts/harness-run.py", "--repo", ".", "--print"], True,
     "the chain that turns a fetch into a report: a link that exits zero and produces nothing is red"),
    ("agent-table", [sys.executable, "scripts/agent-table.py", "--repo", ".", "--strict"], True,
     "no agent without a task row, no row without a benchmark, and no lane that stalls in silence"),
```

`--print` and not a full run on purpose: the chain is a run, not a gate, and gate-loop must not
spend the estate's requests. `--print` gates the *stored* state, and exits non-zero when the last
run was red or when no run exists, which is the honest answer today.

2. `.github/workflows/harness.yml` is deferred and cannot run; when a runner exists again, add
`python3 scripts/harness-run.py --repo . --from data` and `python3 scripts/agent-table.py --repo .
--strict` as steps, and add `_shared/HARNESS-STATE.json`, `_shared/HARNESS-STATE.md`,
`_shared/harness-evidence/`, `_shared/AGENT-BENCHMARK.md` and `_shared/ALARMS.md` to the files the
commit step stages.

   **Do not apply this step as `harness-run.py --repo .` with no `--from`, and this paragraph exists
   because the earlier text said exactly that.** With no start point the chain begins at the `fetch`
   link, which reads the recon registry and sends requests at up to 25 third-party hosts, one per
   endpoint. On the first fire of a workflow that would start scanning hosts a registry row named,
   and which targets are in scope is the owner's to name, not a file's. The chain was run for real
   on 2026-12-08 with `--from data` and `fetch` held back for that reason; the state file records
   `fetch` as held back rather than leaving it out, so a green verdict cannot read as the whole
   chain. If the workflow is ever wanted with `fetch` in it, that is the owner's decision and it is
   asked for, not switched on by a patch note.

## What is still missing

- **The chain has now run in the real tree, from the second link on.** `python3 scripts/harness-run.py
  --repo . --from data --timeout 45` on 2026-12-08, run `20261208T160900Z`, `PASS - 8 of 8 attempted
  links passed`, exit 0; `fetch` held back on the owner's boundary. `_shared/HARNESS-STATE.md` and
  `_shared/HARNESS-STATE.json` are the record.
- **The alarms reach him through main, not through the repo.** `_shared/ALARMS.md` is the mechanism
  and main reads it; nothing in the repository sends a message, and no agent in this estate has a
  channel of its own.
- **`last` starts at the table's creation time for every row**, because no per-lane progress
  timestamp existed to read. That is the honest starting point, and it means the first alarms that
  fire are the ones the lanes earn after this lands, not a history.
- **Two lanes have no agent at all** and are alarms from the first run: the chain runner and the
  radar board. Creating those agents is main's call, not a file's.

## Amendment, 2026-12-08 18:12, after the first real run

- `AT-10` and `AT-14` read `unmanned` in cases 4 and 6 because their rows carried `none` in the
  agent column. Both lanes have an agent: `AT-10 Chain runner` is
  `agent-01M9B620F8090R4ZMD9R7KFPHY` and `AT-14 Radar board` is
  `agent-01M93WV7Z96BEDXTV7FH3ZVY9A`, both given by main from the live agent list.
- `AT-14`'s benchmark glob was `_shared/RADAR-BOARD.md`, a path no lane writes; it is now
  `radar/BOARD.md`, the file the radar lane owns. The two files were regenerated after the change.
- The `harness.yml` step above is corrected: as first written it started at `fetch`.

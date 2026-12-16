#!/usr/bin/env python3
"""Does each gate actually refuse a known-bad input?

A gate nobody has seen refuse anything is a gate whose green means nothing. This seeds one defect per
gate into a throwaway copy of the files that gate reads, and asserts the gate refuses it - with a
control run first, so a gate that fails on everything is not mistaken for a strict one.

Temp copies only. A self-test that can leave the real tree in a mess if it is killed halfway is a gate
that creates the failure it exists to catch.

    python3 scripts/zt_selftest.py --repo .            # report
    python3 scripts/zt_selftest.py --repo . --json     # the number, for a workflow summary

The measure is seeded defects refused over seeded defects planted. It starts low and honest: gates
with no case yet are listed as uncovered rather than counted as passing.

**Two rules this harness is built on, both learned the hard way on 2026-12-10.**

1. *A proof case never uses the live tree as its control.* The control run has to pass, or the case cannot tell the
   planted defect from the debt the tree already owes: on 2026-12-10 thirteen of the seventy-eight cases had
   `seeded_exit` equal to `control_exit` for exactly that reason, so six gates read UNPROVEN while the debt they were
   standing on went unmeasured. A case whose stage is a copy of a red tree proves nothing. The `CLEAN` registry below
   is where a case makes its own stage clean before the control run.
2. *A classification never reads proof from a file another run wrote.* `land.py` classified pushes against
   `_shared/GATE-STATE.json`, which the pre-push path deliberately does not write, so every push judged its reds
   against proof six hours old while the same run had just measured different proof. The proof a push is classified
   against is the proof that push's own run measured.
"""
import argparse
import datetime
import glob
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

# The owner-record files `scripts/sync-knowledge.py` refuses to run without: it mirrors the man as well as the
# method, so a stage holding only `_knowledge/` would be refused for a reason this case did not plant.
# A gate that FALLS OVER on the planted defect has not refused it. Until 2026-12-15 the judgement below accepted any
# non-zero exit, so a traceback, an argparse usage error or an unhandled Errno counted as a refusal - the harness's
# failure becoming the case's certificate, the same shape as a fixture whose expectations come from the instrument.
# No case was passing that way when this was written: all 73 refused runs were read by hand on 2026-12-15 and none of
# their last lines was a crash. That is a measurement of one afternoon, not a guarantee, which is why the check is
# here in the judgement rather than in an audit somebody ran once.
FELL_OVER = re.compile(
    r"(?m)^\s*(Traceback \(most recent call last\)|usage: \S+|[A-Za-z_][\w.]*(Error|Exception): )"
    r"|No such file or directory|unrecognized arguments|command not found|is not recognized as an internal")


# The case this guard was first written against - `knowledge-serve-json`, which planted an undefined name and died
# with a NameError - no longer needs naming here: the tool validates its own document and refuses in its own words,
# and the case asserts that refusal. Kept as a note rather than an exemption, because an exemption list is how a
# guard becomes a formality: the next case whose plant crashes gets fixed, not listed.

def fell_over(text):
    """The first line showing the run died rather than refused, or '' when it refused on its own terms."""
    m = FELL_OVER.search(text or "")
    return m.group(0).strip().splitlines()[-1][:200] if m else ""


OWNER_RECORD = ["OWNER-CONTEXT.md", "WORKING-STANDARD.md", "_shared/OWNER-RULES.md",
                "_shared/OWNER-DIRECTIVES.md", "_shared/OWNER-RULES.ADDITIONS.md",
                "_shared/OWNER-CORRECTIONS.md", "_shared/OWNER-HISTORY-REVIEW.md"]

def _front_door():
    """The front-door list, imported from `one-entry.py` rather than restated here.

    It was copied verbatim into two cases below. Identical copies drift silently: the day someone adds a fifteenth file
    to the gate, these cases keep staging fourteen and go on passing. A test that restates the thing it tests is a test
    of its own copy.
    """
    import importlib.util
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location("one_entry", os.path.join(here, "one-entry.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return list(module.FRONT_DOOR), list(module.read_order(os.path.dirname(here)))


FRONT_DOOR, READ_ORDER = _front_door()


STAGE = {
    "rules-index": (["_shared/OWNER-RULES.md"], [sys.executable, "scripts/rules_index.py", "--check"]),
    "handover": (["_shared/NEXT.md"], [sys.executable, "scripts/handover-gate.py", "--repo", "."]),
    "rulings-rows": (["_shared/OWNER-RULES.md", "_shared/HIS-RULINGS.md", "scripts/rulings_rows_allow.txt"],
                    [sys.executable, "scripts/rulings-rows.py", "--repo", "."]),
    "self-claims-manifest": (["scripts/self-claims.py"],
                             [sys.executable, "scripts/self-claims.py", "--repo", ".", "--only", "manifest"]),
    "self-claims-red": (["scripts/self-claims.py", "_shared/GATE-STATE.md", "scripts/gate-loop.py"],
                        [sys.executable, "scripts/self-claims.py", "--repo", ".", "--only", "red"]),
    "self-claims-cap": (["scripts/self-claims.py", "STATE-NOW.md", "scripts/state-now-check.py"],
                        [sys.executable, "scripts/self-claims.py", "--repo", ".", "--only", "cap"]),
    "self-claims-repo": (["scripts/self-claims.py", "STATE-NOW.md", "scripts/self_claims_repos.txt"],
                         [sys.executable, "scripts/self-claims.py", "--repo", ".", "--only", "repo"]),
    "index-lint": (["programmes/_INDEX.md"], [sys.executable, "scripts/index_lint.py"]),
    "knowledge-anchors": (["_knowledge"], [sys.executable, "scripts/knowledge-lint.py", "--gate"]),
    # The same gate, the other shape: an anchor in a paragraph rather than in a Shape cell. Two cases on one gate is
    # the pattern `secret-scan` and `secret-scan-history` already use, and it is needed here because the two shapes
    # fail in different places - a cell anchor was always read, a prose anchor was read by nothing until 2026-12-09.
    "knowledge-anchors-prose": (["_knowledge"], [sys.executable, "scripts/knowledge-lint.py", "--gate"]),
    # A row whose Shape cell states a payload that appears in no capture it cites. The gate returns 0 either way
    # until 2026-12-10, so a case is the only thing that can show it refuses: `payload-presence` was one of the
    # five gates with no seeded case, which the loop printed as NOT-PROVEN on every run.
    "payload-presence": (["_knowledge"], [sys.executable, "scripts/payload-presence-check.py"]),
    # The direct freshness read, the one that does not go through git: a lane in the estate's lane list with no
    # line in the one-page state file. It had no case until 2026-12-10, which is why the loop printed it NOT-PROVEN.
    "state-now-direct": (["STATE-NOW.md", "_knowledge/LANES.md", "DECISIONS.md", "_shared/AGENT-TASKS.md",
                          "_shared/AGENT-ROSTER.md", "_shared/ALARMS.md"],
                         [sys.executable, "scripts/state-now-check.py"]),
    # The guard's refusal is a commit whose whole content is the loop's own state file. Its stage is a git
    # repository (GIT_STAGE): the gate judges commits, and a directory with no history exits 3, which is "cannot
    # tell" rather than a refusal, so a case staged without one would prove nothing either way.
    "state-file-guard": (["README.md"], [sys.executable, "scripts/state-file-guard.py", "--repo", "."]),
    # A programme that holds a plan and no dated run page. The stage is a fixture programme rather than the estate:
    # the real tree's debt lines move as lanes land pages, and a control that reds on somebody else's target proves
    # nothing about the rule. The control holds one dated page, and the plant removes it.
    "target-recon": ([], [sys.executable, "scripts/target-recon.py", "--repo", ".", "--strict"]),
    # The claim wrapper around that lint (`CLAIMS.md`, row `claim-knowledge-counts`). It is not a row in
    # `gate-loop.py`'s GATES table, so the loop has no line to mark it proven on: this case is the only
    # record that the claim has ever refused anything. The stage carries the lint because the claim runs
    # `<repo>/scripts/knowledge-lint.py` rather than the copy beside itself - without it in the staged tree
    # the control run exits non-zero on a missing file, and a red control proves nothing about the gate.
    "claim-knowledge-counts": (["_knowledge", "scripts/knowledge-lint.py"],
                               [sys.executable, "scripts/knowledge-counts.py", "--repo", "."]),
    "queue-ahead": (["submissions/_QUEUE.md", "submissions/_SUBMITTED.md"], [sys.executable, "scripts/ahead.py"]),
    # The queue gates read `programmes/<slug>/QUEUE.md` and the attempts beside it. The stage is built by
    # `stage_queue` rather than copied from a real programme: a control that depends on the live tree's claims would
    # red the moment a lane claimed a step, which is a red control and proves nothing.
    "queue-order": ([], [sys.executable, "scripts/zt_queue.py", "--check", "order"]),
    "queue-claim": ([], [sys.executable, "scripts/zt_queue.py", "--check", "claim"]),
    "queue-handover": ([], [sys.executable, "scripts/zt_queue.py", "--check", "handover"]),
    # The gate reads a real remote, so the stage is a repository with a bare remote beside it and the control is a
    # fast-forward. A control built at the tip would pass for the wrong reason: the planted defect is the remote
    # moving, and a case that cannot tell "nothing to push" from "behind" proves nothing.
    "push-base": ([], [sys.executable, "scripts/push-base.py", "--check"]),
    # The next two are the same check with two different defects planted, because the two shapes that
    # cost us a gate each in one day are not the same shape: a gate in a mode that cannot fail, and a
    # gate's exit code read through a pipe.
    "gate-modes": ([".github/workflows", "scripts/gate-loop.py", "scripts/gate-modes.py"],
                   [sys.executable, "scripts/gate-modes.py"]),
    "gate-capture": ([".github/workflows", "scripts/gate-loop.py", "scripts/gate-modes.py"],
                     [sys.executable, "scripts/gate-modes.py"]),
    # The stage is built, not copied: a case holding the estate's own patch notes resolves their hashes in the real
    # checkout, so its control reads clean only where that checkout carries the full history - a `--depth 1` clone
    # (how CI gets one) holds none of them and the case reds on the depth of the clone instead of on the rule.
    # stage_sha_cite writes one repository with one commit and one note citing it.
    "sha-cite": ([], [sys.executable, "scripts/sha-cite.py"]),
    # Both of these read the tracked file list through git, so the staged copy is made a git repository first.
    "conflict-scan": (["README.md"], [sys.executable, "scripts/conflict_scan.py"]),
    "secret-scan": (["README.md"], [sys.executable, "scripts/secret_scan.py"]),
    # The same gate with the other defect: a credential added in one commit and removed in the next. The tree at HEAD
    # is clean, so the tree scan is right to pass it and the history is not - the shape that leaked on 2026-12-09, a
    # token in this repository's history for 58 seconds that an outside scanner found and this gate did not. A case
    # that only proved the gate sees a secret in the current tree would pass while the gate still missed history.
    "secret-scan-history": ([], [sys.executable, "scripts/secret_scan.py", "--history"]),
    # zt_gate judges a programme folder, so the stage needs a whole one; main() adds the first programme that
    # has a generated LEDGER.json to this list at run time rather than naming one here, because programmes come
    # and go and a selftest that names one goes red when it does.
    # scripts/ and _shared/ are staged with the programme because the brief emits a backticked reference only when the
    # target exists: without them the generator produces a different brief and the control run fails on its own stage
    # rather than on the planted defect, which reads as a gate that cannot refuse.
    "attempt-gate": (["programmes/_INDEX.md", "submissions/_QUEUE.md", "submissions/_SUBMITTED.md", "scripts", "_shared", "_knowledge"],
                     [sys.executable, "scripts/zt_gate.py"]),
    # bind reads map ids, which are file-local, so its stage is two synthetic programmes rather than a copy of a
    # real one: the whole point of the case is that a row id belonging to one programme must not bind in another.
    "bind": (["_knowledge/classes/PRIMITIVES.md"], [sys.executable, "scripts/zt_bind.py", "--strict"]),
    # The register is generated from every attempt header in the estate, so the stage needs all of them plus the
    # register itself; main() adds the attempts directories, which are small.
    "run-register": (["_knowledge/RUNS.md"], [sys.executable, "scripts/run_register.py", "--check"]),
    # The join reads a programme's own two tables, so the stage is one whole programme folder; main() picks
    # the slug at run time from the tree, because programmes come and go and a named one goes red when it does.
    "knowledge-join": ([], [sys.executable, "scripts/knowledge-join-gate.py"]),
    # The join reads a programme's lane files against the registers, so the stage is a whole programme; the plant
    # writes both sides itself, because the real tree has no dated contradiction to copy.
    "lane-register-join": ([], [sys.executable, "scripts/lane-register-join.py"]),
    # The checker judges one map file, so the stage is that file; main() resolves which map at run time.
    # The freshness gate judges another repository, so its stage is a memory built for the case: one lane line
    # per lane the estate table names, all inside their bars. The plant ages one of them.
    "state-now": (["_shared/AGENT-TASKS.md"], [sys.executable, "scripts/state-now-gate.py", "--repo", "."]),
    # The same check with the other defect planted. On 2026-12-08 five lanes - four dormant, one idle - had no
    # line in the file at all and the gate read green over them, because a lane the file does not mention cannot
    # be judged stale. The plant drops one lane line; the coverage rule has to refuse that.
    "state-now-coverage": (["_shared/AGENT-TASKS.md"], [sys.executable, "scripts/state-now-gate.py", "--repo", "."]),
    # And the third: the stamp left behind while the content moved. A fresh file reading stale is the same lie as a
    # stale file reading fresh, and the estate only found it because main read the stamp by hand.
    "state-now-stamp": (["_shared/AGENT-TASKS.md"], [sys.executable, "scripts/state-now-gate.py", "--repo", "."]),
    # The map cites class ids in a foreign space (`C62` in a map of library ids), and the checker resolves that
    # space from the file the line names, so the stage carries that file too. Without it the control run was red
    # on a clean map the moment another lane added a class the map had not yet cited, and a case whose control is
    # red proves nothing about the gate.
    "map-ids": (["_knowledge/classes/PRIMITIVES.md"], [sys.executable, "scripts/check-map-ids.py"]),
    # The table judges the registry, so the stage is the registry itself: the table and the lane map it is checked against.
    # The stage carries the run log as well as the table: a row may record its own instrument in
    # `_shared/LANE-RUNS.jsonl`, and without the log the control run reads two lanes as idle and exits 1,
    # which is a red control proving nothing about the gate.
    # And it carries `_shared/AGENT-ROSTER.md`, the live agents read at a stated time: the gate alarms on a row whose
    # agent the roster does not carry, and the stage has to carry it or the control run names the roster itself and
    # the case proves nothing about the row it planted - the same shape as the run log above.
    # And it carries the checkers the rows name in `brings-back`: the gate refuses a `condition:` or a `parked:`
    # cell whose checker is not in the tree it is judging, so a fixture without them reds its own control and the
    # case proves nothing - 41 of 42 on 2026-12-09 was this, not a gate that stopped refusing.
    # The benchmark page travels with the stage since 2026-12-09: a `moved()` row dates itself from the reading
    # recorded there, and a stage without it reads NOT-MEASURED (exit 6) on every row that carries the metric -
    # which made this case's control run exit 6 and the gate read unproven rather than strict.
    "agent-table": (["_shared/AGENT-TASKS.md", "_knowledge/LANES.md", "_shared/LANE-RUNS.jsonl",
                     "_shared/AGENT-ROSTER.md", "_shared/AGENT-BENCHMARK.md",
                     "scripts/agent-table.py", "scripts/daily-file.py",
                     "scripts/gate-loop.py", "scripts/ahead.py", "scripts/measure.py", "scripts/zt_scope.py", "scripts/ask-register-check.py"],
                    [sys.executable, "scripts/agent-table.py", "--strict"]),
    # The three shapes the table exists to refuse, each its own case so a green run names which one it proved. The
    # stage is agent-table's own: same files, same command, one planted defect each.
    "agent-table-no-row": (["_shared/AGENT-TASKS.md", "_knowledge/LANES.md", "_shared/LANE-RUNS.jsonl",
                            "_shared/AGENT-ROSTER.md", "_shared/AGENT-BENCHMARK.md",
                            "scripts/agent-table.py", "scripts/daily-file.py",
                            "scripts/gate-loop.py", "scripts/ahead.py", "scripts/measure.py", "scripts/zt_scope.py", "scripts/ask-register-check.py"],
                           # a row-less agent is an alarm, not a refusal: this case runs the mode that puts an
                           # alarm in the way, which is the mode a push uses.
                           [sys.executable, "scripts/agent-table.py", "--strict", "--block-on-alarms"]),
    "agent-table-empty-alarm": (["_shared/AGENT-TASKS.md", "_knowledge/LANES.md", "_shared/LANE-RUNS.jsonl",
                                 "_shared/AGENT-ROSTER.md", "_shared/AGENT-BENCHMARK.md",
                                 "scripts/agent-table.py", "scripts/daily-file.py",
                                 "scripts/gate-loop.py", "scripts/ahead.py", "scripts/measure.py",
                                 "scripts/zt_scope.py", "scripts/ask-register-check.py"],
                                [sys.executable, "scripts/agent-table.py", "--strict"]),
    "agent-table-no-benchmark": (["_shared/AGENT-TASKS.md", "_knowledge/LANES.md", "_shared/LANE-RUNS.jsonl",
                                  "_shared/AGENT-ROSTER.md", "_shared/AGENT-BENCHMARK.md",
                                  "scripts/agent-table.py", "scripts/daily-file.py",
                                  "scripts/gate-loop.py", "scripts/ahead.py", "scripts/measure.py",
                                  "scripts/zt_scope.py", "scripts/ask-register-check.py"],
                                 [sys.executable, "scripts/agent-table.py", "--strict"]),
    # The table's own selftest is a gate in its own right, and nothing had ever made it fail. The plant removes
    # the refusal its case I asserts, so a selftest that has stopped noticing a broken gate is caught by this one.
    "agent-table-selftest": (["scripts/agent-table.py", "scripts/agent-table-selftest.py"],
                             [sys.executable, "scripts/agent-table-selftest.py"]),
    # The same table, read the other way: `--alarms-only` exits 1 when a row has stopped moving inside its own
    # alarm. A lane that stops is the one thing this table exists to make visible, so its case plants a stop and
    # asserts the alarm by name, and the control run asserts the words a clean table prints - both directions, the
    # way the moved() cases above are seeded, because a gate whose green has never been seen either way is a guess.
    # The stage carries `_shared/AGENT-BENCHMARK.md` for the same reason the agent-table case does: the rows
    # measured by `moved()` compare against the previous reading on that page, and without it they read
    # NOT-MEASURED - exit 6, a red control that proves nothing about the alarm.
    "agent-alarms": (["_shared/AGENT-TASKS.md", "_knowledge/LANES.md", "_shared/LANE-RUNS.jsonl",
                      "_shared/AGENT-ROSTER.md", "_shared/AGENT-BENCHMARK.md",
                      "scripts/agent-table.py", "scripts/daily-file.py",
                      "scripts/gate-loop.py", "scripts/ahead.py", "scripts/measure.py", "scripts/zt_scope.py", "scripts/ask-register-check.py"],
                     [sys.executable, "scripts/agent-table.py", "--alarms-only"]),
    # A dupe-gate case needs a report folder with a check beside it and a `_SUBMITTED.md` row pointing at a report
    # in the tree. Both are built rather than copied: the real tree's answers are the thing under judgement, and a
    # copy of them would let the case pass on whatever the estate happens to say today.
    "dupe-gate": ([], [sys.executable, "scripts/dupe_gate.py", "--check", "--allow-own-record-gap"]),
    # record-claims reads four records against the files they name, so the stage is the whole _shared tree: a case
    # that staged only the file it plants would pass on a tree where the other three claims have nothing to read.
    "record-claims": (["_shared"], [sys.executable, "scripts/record-claims.py", "--repo", "."]),
    # The committer gate's input is a log, so the case stages a prepared one: four web-editor commits from before the
    # rule (baselined, unmarked) and one written through the browser that says so. Nothing here needs a git repo.
    # The dupecheck shape rule, proved on fixtures rather than on a transcript: each case builds a throwaway git repo,
    # commits one candidate at a chosen instant and runs the gate. The utc case commits at 11:00+00:00, which is
    # 13:00+02 - inside the window, and the instant a text comparison against a +02:00 constant reads as before it.
    # The ahead drift check, proved against a page the case builds: `--write` makes it right, the plant breaks it in
    # the way the fixture names. The number comes from the whole tree; the checker is what is under test.
    "ahead-drift": (["_shared/ahead-case-stale.json"],
                          [sys.executable, "scripts/ahead-case.py", "--fixture", "_shared/ahead-case-stale.json"]),
    "ahead-drift-missing": (["_shared/ahead-case-missing.json"],
                            [sys.executable, "scripts/ahead-case.py", "--fixture",
                             "_shared/ahead-case-missing.json"]),
    # A board a lane reads is only worth its inputs: `radar_board --check` rebuilds from every scope.json and refuses
    # when the committed board differs. The stage carries the scopes and the board, so the control is the estate's own
    # answer and the plant is one scope changing under it.
    # The board's submit state is read from `radar/ACCOUNT-STATE.json`, and from `_shared/ACCOUNTS.md` only while
    # that file is absent. Neither was staged, so the control run refused every row as unreadable - "_shared/ACCOUNTS.md
    # carries no account state" - and the case measured the stage instead of the board. Both travel with it now.
    "radar-board": (["radar/board.json", "radar/BOARD.md", "radar/ACCOUNT-STATE.json", "_shared/ACCOUNTS.md"],
                    [sys.executable, "radar/radar_board.py", "--repo", ".", "--check"]),
    # The stage page a lane reads must match the tree it describes: the gate re-renders it from the knowledge files and
    # refuses when the committed page says something the tree no longer says.
    "stage-knowledge": (["_knowledge/STAGE-KNOWLEDGE.md"],
                        [sys.executable, "scripts/stage-knowledge.py", "--repo", ".", "--check"]),
    "dupe-shape-open": (["_shared/dupe-shape-open.json"],
                        [sys.executable, "scripts/dupe-shape-case.py", "--fixture",
                         "_shared/dupe-shape-open.json"]),
    "dupe-shape-utc": (["_shared/dupe-shape-utc.json"],
                       [sys.executable, "scripts/dupe-shape-case.py", "--fixture",
                        "_shared/dupe-shape-utc.json"]),
    "committer-gate": (["_shared/COMMITTER-BASELINE.txt", "_shared/committer-log-fixture.txt"],
                       [sys.executable, "scripts/committer-gate.py", "--repo", ".",
                        "--log-file", "_shared/committer-log-fixture.txt"]),
    # The index check reads two things only: `git ls-files '*.md'` and `_shared/START-HERE.md` on disk. The
    # UNCOVERED note said a case would need the whole tree; that was wrong, and it left the gate unproven for a
    # day while it was a three-file fixture away. The stage builds that fixture and the plant makes it stale.
    "gen-start-here": ([], [sys.executable, "scripts/gen_start_here.py", "--repo", ".", "--check"]),
    # clock-free regenerates a programme's derived files with the clock pushed forward. Its defect lives in the
    # generator module it imports, so the stage is the gate, the generator and one programme rather than a slice of
    # the tree: a clock read planted in the real scripts/zt_harness.py would be a clock read in the tree the gate is
    # judging, and a case that plants nothing proves nothing. STAGED_GATE runs the gate from the stage for it.
    "clock-free": ([], [sys.executable, "scripts/clock_check.py"]),
    # one-entry reads `git ls-files '*.md'` and the front-door files, so the stage is those files in a repository.
    "one-entry": (FRONT_DOOR + READ_ORDER, [sys.executable, "scripts/one-entry.py"]),
    # The same gate, the other defect: the token rule is what a lane writing a new front-door claim breaks, and the
    # prose rule is what it walks past. One case each, the way gate-modes/gate-capture and state-now/state-now-stamp
    # are one case each, because a plant that trips both nets proves neither.
    "one-entry-token": (FRONT_DOOR + READ_ORDER, [sys.executable, "scripts/one-entry.py"]),
    # The third net: a front-door file that is in the tree and stops sending a lane to the entry point. Nothing
    # watched it until 2026-12-15, when STATE-NOW.md was rewritten as a pointer to _shared/STATE.md and dropped
    # the line naming AGENTS.md - the gate refused it and no case had ever refused that shape.
    "one-entry-pointer": (FRONT_DOOR + READ_ORDER, [sys.executable, "scripts/one-entry.py"]),
    # evidence-header walks every programmes/*/0*-evidence/**.md, so the stage is built for the case: one file with
    # the header Rule 61 asks for, which the control run has to accept before the planted one is worth anything.
    "evidence-header": ([], [sys.executable, "scripts/evidence_header.py"]),
    # The index, one live programme's folder, and a git history: a live row is judged by the newest commit that
    # touched that programme's own folder, so the stage has to be a repository (GIT_STAGE) or the control run reads
    # no commit at all and reds on its own stage. main() picks the programme at run time from the index, because a
    # slug written here goes red when that programme closes.
    # --strict is the only flag that turns the finding into an exit code; without it the gate prints the stale row
    # and exits 0, which is the mode gate-loop runs it in on purpose (rule 66 asks for a visible finding, not a red
    # build). The case has to run the mode a lane runs before it reports a day done.
    "bounty-cadence": ([], [sys.executable, "scripts/bounty-cadence.py", "--strict"]),
    # A record the counter can read, written by the case itself rather than copied from the estate: a stage holding
    # the real attempts would go red the day a lane writes a header this case did not plant.
    "measure": ([], [sys.executable, "scripts/zt_measure.py", "--strict"]),
    # The measurement gate refuses a scoreboard that is absent, undated, past its bar, or that states a count the
    # cells no longer support. Its stage is built rather than copied: the real scoreboard's own date goes stale by
    # design, so a case reading it would start red on a tree where nothing is wrong. One class file carrying one
    # cited capture, and a MEASURE.md dated today stating that same count, which the plant then breaks.
    # The class-axis join refuses a class file whose generated block is missing or stale, and a row neither claimed
    # nor listed. Its stage is built: the real axis is the input the block is generated from, and the twelve class
    # files are written empty and filled by the gate's own --write, so a lane editing a class file cannot turn this
    # control red - only the axis moving without a regeneration can, and that is the defect the case is about.
    "knowledge-class-axis": (["_knowledge/classes/PRIMITIVES.md"],
                             [sys.executable, "scripts/knowledge-class-axis.py", "--repo", ".", "--check"]),
    "knowledge-measure": ([], [sys.executable, "scripts/knowledge-scoreboard.py", "--check"]),
    # The second way the same file goes wrong: every row agrees with its cells and the total above them does not.
    # That is the state this file was in on 2026-12-10 - the total said 32 measurements, 9 of 56 section-1 cells and
    # 79 anchors while the cells held 33, 10 and 105 - and the check was green because it never read the total.
    "knowledge-measure-total": ([], [sys.executable, "scripts/knowledge-scoreboard.py", "--check"]),
    # The third and fourth ways the same file goes wrong, and the two nobody checked until 2026-12-15: the four
    # columns beside the measurements. Nine rows in the live scoreboard had drifted in them - four section-1
    # fractions, three anchor counts, two rows carrying no anchors cell at all and one class file with no row - and
    # the check read green over every one, because it compared the measurements column and the total and nothing else.
    "knowledge-measure-section1": ([], [sys.executable, "scripts/knowledge-scoreboard.py", "--check"]),
    "knowledge-measure-anchors": ([], [sys.executable, "scripts/knowledge-scoreboard.py", "--check"]),
    # The operating-rules gate refuses a lane brief that does not name the rules file. Its stage is built: the rules
    # file and one brief that names it, which is the control, and the plant takes the reference out - the shape a
    # brief built by a generator that was never told about the rules would have.
    "operating-rules": ([], [sys.executable, "scripts/operating-rules.py", "--strict"]),
    # The analysis gate refuses a programme that started testing and never wrote the map. Its stage is built: one
    # attempt file and one complete analysis file with all thirteen sections, the control; the plant takes the
    # analysis file away, which is the shape of every lane that began before the rule existed.
    "target-analysis": ([], [sys.executable, "scripts/target-analysis.py", "--strict"]),
    # The daily gate refuses a day with no decisions file, and a decision line that cites nothing. The day is
    # passed explicitly because a stage is not a git checkout: in the estate it comes from the newest commit.
    "daily-file": ([], [sys.executable, "scripts/daily-file.py", "--strict", "--day", "2026-12-09"]),
    # The programme-files gate refuses a directory that lacks its scope, exclusions or lifecycle file. Its stage
    # is a programme carrying all three, the control; the plant takes SCOPE.md away, which is the shape the
    # external-programmes lane found at programmes/perlego/ on 2026-12-09.
    "programme-files": ([], [sys.executable, "scripts/programme-files.py", "--strict"]),
    # The hop the OVHcloud trace broke on: the stage is one programme with one attempt and the row that names it, so
    # the control run has a named attempt and the plant can add one the table does not name. A copy of the estate
    # would prove nothing here: 39 attempts in the tree carry no row and are debt in the real allow file, which is
    # not staged, so every one of them would be refused in both runs.
    "lifecycle-rows": ([], [sys.executable, "scripts/lifecycle-rows.py"]),
    # The same hop's other half: a programme with a pinned scope object and no STATE.md, which is the state
    # ovhcloud was in when scope-gate printed it as "no programme record yet". The stage holds both files; the plant
    # takes the record away and the gate has to name the programme.
    "programme-records": ([], [sys.executable, "scripts/programme-records.py"]),
    # The other direction of the bind case, and the one the trace found: the stage is a programme and the class
    # library, and the plant deletes the library. `if ids and cited_prim not in ids` meant an absent library bound
    # every C-id, so the gate went quiet instead of red; this case holds it to the refusal.
    "bind-library-absent": ([], [sys.executable, "scripts/zt_bind.py", "--strict"]),
    # The other direction of the queue-order case: `plant_queue_order` runs a step that exists and is not the head;
    # this one cites a step no queue carries at all. Both were proved on real work too, because a gate whose only
    # evidence is its own fixture is the shape that failed all night.
    "queue-order-absent": ([], [sys.executable, "scripts/zt_queue.py", "--check", "order"]),
    # The completion condition of the attempt route: a skeleton the three gates accept is still not an attempt. Two
    # cases, because they are two different refusals - the verdict left as the template, and a measurement section
    # with nothing under it. The control is a filled attempt, so a gate that refused everything cannot pass either.
    "attempt-verdict": ([], [sys.executable, "scripts/target-plan.py", "--check-attempt",
                             "programmes/demo/attempts/a.md"]),
    "attempt-section": ([], [sys.executable, "scripts/target-plan.py", "--check-attempt",
                             "programmes/demo/attempts/a.md"]),
    # The route has to be able to write what the record allows: queue-order accepts a step that is not the head when
    # the attempt's own owner holds the claim, so the generator has to write that attempt too. Control is the claimed
    # step accepted; the plants are the same step unclaimed, and the same step marked finished.
    "attempt-step-claimed": ([], [sys.executable, "scripts/target-plan.py", "--attempt", "demo", "--class", "C7",
                                  "--owner", "agent-b", "--step", "Q-demo-02", "--asset", "demo.example"]),
    "attempt-step-finished": ([], [sys.executable, "scripts/target-plan.py", "--attempt", "demo", "--class", "C7",
                                   "--owner", "agent-b", "--step", "Q-demo-02", "--asset", "demo.example"]),
    # The map's first row is not the attempt's row. `--step` used to write the first row for every attempt whatever it
    # was about, and every gate read it as a citation; the asset now decides, and two rows naming it is a refusal.
    "attempt-map-ambiguous": ([], [sys.executable, "scripts/target-plan.py", "--attempt", "demo", "--class", "C7",
                                  "--owner", "agent-b", "--asset", "demo.example"]),
    # A well-formed file whose verdict says nothing was measured. The shape checks all pass on it - that is the defect
    # the daily-attempts lane found: "Not yet measured." is the sentence the generator writes into the LIFECYCLE row, so
    # it is the sentence a lane is most likely to paste into a verdict.
    "attempt-unmeasured": ([], [sys.executable, "scripts/target-plan.py", "--check-attempt",
                                "programmes/demo/attempts/a.md"]),
    # A refusal is evidence about the host only from the shape the host needs. Same file, same verdict, transport that
    # names a client and a context but nothing the request carried.
    "attempt-transport-shape": ([], [sys.executable, "scripts/target-plan.py", "--check-attempt",
                                     "programmes/demo/attempts/a.md"]),
    # A closure is a statement about a transport: curl answered 403 Access Denied on api.savers.co.uk while the same
    # requests from the cloud browser's page answered 201 and 200. The control is a closed verdict that names its
    # client and its context; the plant leaves the Transport section as the generator's own skeleton sentence.
    "attempt-transport": ([], [sys.executable, "scripts/target-plan.py", "--check-attempt",
                               "programmes/demo/attempts/a.md"]),
    # The drift check compares the library against a mirror checkout, so the stage is the library, the sync it calls,
    # and the owner record that sync refuses to run without. main() builds the mirror by running one real sync into
    # it and hands the check `--mirror`, which is the only seam this check has: with no mirror and no token it
    # exits 2 (not measurable), which is a refusal of the run and not a judgement of the library.
    "knowledge-sync": (["_knowledge", "scripts/sync-knowledge.py"] + OWNER_RECORD,
                       [sys.executable, "scripts/knowledge-sync-check.py"]),
    # The other half of the same record: not a row that has drifted, but a file in the library with no row at all.
    # The record's own rule is that every record file has a row, and on 2026-12-15 two files added after the last
    # comparison were in the library and in no row, so the record did not cover what it claims to cover.
    "knowledge-sync-coverage": (["_knowledge", "scripts/sync-knowledge.py"] + OWNER_RECORD,
                                [sys.executable, "scripts/knowledge-sync-check.py"]),
    # The return edge. A run's outcome lands in the row's `Tested against` cell and the row's `Result` cell is left
    # empty or still asserting the primitive holds, so a refuted class reads as a measured one. Built rather than
    # copied: the real library carries a row this gate refuses today (ANON-1), so a stage holding it would make the
    # control red and prove nothing about the rule.
    "knowledge-sign": ([], [sys.executable, "scripts/knowledge-sign.py", "--repo", ".", "--check"]),
    # The scope gate judges a state the runner wrote against the links file and against the tree it is read in, so
    # its stage is a small repository built for the case rather than a copy of the estate: a links file that declares
    # fetch third_party, and a state in which fetch ran under a named scope. It commits itself rather than going
    # through GIT_STAGE, because the state has to name the commit it sits on and a run time after it; a state that
    # does not is refused as stale before its verdict is ever read, which would prove the staleness rule instead.
    "harness-scope": ([], [sys.executable, "scripts/harness-scope-gate.py"]),
    # The corpus rig scores the duplicate guard against the candidates in the tree, so its stage is a corpus built
    # for the case and not a copy of the estate's: a copy would make the case's result move with other lanes' work.
    # One candidate, and a submitted record holding the same finding in the same words, which the guard must catch
    # in every one of the seven rewordings.
    "corpus-guard": ([], [sys.executable, "scripts/zt_corpus.py", "--repo", "."]),
    # The runner's rule is not "it exited zero" but "it produced its declared result", so the defect is a
    # link that exits 1 while writing its artifact: the run must be recorded FAIL and the chain must stop,
    # never PASS. The loop's own argv for this gate is `--print`, which reads the state the runner wrote, so
    # the case writes a chain, runs it, and reads the refusal through the same door the loop uses.
    "harness-run": (["scripts/harness-run.py"], [sys.executable, "scripts/harness-run.py", "--repo", ".", "--print"]),
    # The map's refusal is a script nothing invokes. Its stage is a four-file fixture rather than the estate:
    # the map reads every script, every workflow, every tracked document and this selftest's own record, so a
    # stage that copied the estate would run this selftest inside itself. main() builds the fixture and writes
    # the map from it with --write before the control run, because the control is a map that is current.
    "harness-map": ([], [sys.executable, "scripts/harness-map.py", "--repo", ".", "--check"]),
    # The ingest register's refusal is a snapshot that has aged past its own cadence. Its stage is a fixture
    # register, not the estate's `_ingest` tree: a case that read the real tree would go red on its own control
    # the day a real snapshot aged, which is the failure the gate exists to report, not a failure of the gate.
    "ingest-fresh": ([], [sys.executable, "_ingest/check.py", "--check"]),
    # The shrink rule reads the two newest snapshots per source and nothing else, so its stage is the same fixture
    # register, holding one snapshot: the control run has nothing to compare and passes, and the plant writes a newer
    # file holding half the rows. A stage with two files in it would make the control red for the wrong reason.
    "snapshot-shrink": ([], [sys.executable, "scripts/snapshot-shrink.py"]),
    # The scope gate judges one programme's ledger against that programme's own scope object. Its stage is built
    # rather than copied: the real tree's scope gate is red on programmes whose scope page the builder refused, and
    # a case whose control run is red proves nothing about the gate. The plant puts one out-of-scope host in the
    # ledger, which is work the estate cannot file.
    "scope-gate": ([], [sys.executable, "scripts/scope-gate.py"]),
    # The reading link has a machine-readable mode, and a mode nothing has ever parsed is a mode nobody knows works:
    # `knowledge-serve --json` exited with a NameError for as long as it existed, because the object's tail named two
    # variables that were never defined. The case stages the whole library because the link runs the return edge, the
    # lint, the wiring and the citation gate over it, and plants that same undefined name back into the staged copy.
    # The stage carries the front-door files and the playbook the wiring gate's entry points name: without them the
    # control run reds on a pointer it cannot follow, which is a red control proving nothing about the mode. The stage
    # is the estate's own tree, so a lane leaving a dangling citation reds this control - that is the link reporting a
    # real defect rather than this case failing, and the FAIL line says which.
    "knowledge-serve-json": (["_knowledge", "scripts", "_shared", "programmes", "playbooks",
                              "AGENTS.md", "BOOT.md", "README.md", "FINISH-LINES.md", "STATE-NOW.md",
                              "_registry.md", "WORKING-STANDARD.md", "ESTATE.md", "OWNER-CONTEXT.md"],
                             [sys.executable, "scripts/knowledge-serve.py", "--repo", ".", "--json",
                              "--no-write"]),
    # The citation gate reads a finding and the library that decides which ids resolve, so the stage is a synthetic
    # finding beside the real library and the real binder. The finding is written by main() and the id it cites is
    # read out of the staged library: a hardcoded row id goes red the day the row is renumbered, and what this case
    # is about is the citation rule, not the row.
    "finding-cite": ([], [sys.executable, "scripts/finding-cite.py", "--strict"]),
}
# The table reads the last commit on the files a benchmark names, so its stage has to be a git repository: in a
# plain directory two rows fall back to their own `last` cells and read 8 hours old against a 6 hour bar, which is
# a red control proving nothing about the gate.
GIT_STAGE = {"conflict-scan", "secret-scan", "agent-table", "agent-alarms", "one-entry", "state-file-guard",
             "agent-table-no-row", "agent-table-empty-alarm", "agent-table-no-benchmark",
            "one-entry-token", "one-entry-pointer", "bounty-cadence"}
# Gates that have to run from the stage rather than from the real repo, because the defect is planted in a file the
# gate imports from its own directory. The staged copy is byte-identical to the tracked one at the moment it is
# copied, so a change to the gate's own comparison still turns its case red.
STAGED_GATE = {"clock-free", "agent-table-selftest", "knowledge-serve-json"}
# What a case asserts in words, not only in exit codes. A control run that exits 0 proves the gate did not red a
# clean tree; it does not prove the gate read the tree it was given. Asserting the sentence a clean run prints, and
# the sentence the seeded run prints, is what tells the two apart - a gate that ignored the stage would print its
# own tree's words in both runs and fail here.
CONTROL_LINES = {
    "agent-alarms": ("0 alarm(s)",),
    "dupe-gate": ("1 candidate folder(s)",),
    "record-claims": ("record-claims: 4 claim(s) checked, 0 refusal(s)",),
    "committer-gate": ("every one marked or baselined",),
    "ahead-drift": ("mode=clean exit=0",),
    "ahead-drift-missing": ("mode=clean exit=0",),
    "radar-board": ("CLEAN -", "ranked row(s)"),
    "stage-knowledge": ("CLEAN", "requirement(s)"),
    "dupe-shape-open": ("shape check on 1 candidate folder(s), 0 refusal(s)",),
    "dupe-shape-utc": ("shape check on 1 candidate folder(s), 0 refusal(s)",),
    "corpus-guard": ("corpus-guard: blocked ", "record-backed variants; misses 0"),
    "queue-order": ("no refusals",),
    "queue-claim": ("no refusals",),
    "queue-handover": ("no refusals",),
    "push-base": ("CLEAN", "fast-forward"),
    "lifecycle-rows": ("CLEAN", "1 named"),
    "programme-records": ("CLEAN", "1 hold a STATE.md"),
    "bind-library-absent": ("bound 1",),
    "queue-order-absent": ("no refusals",),
    "attempt-verdict": ("COMPLETE",),
    "attempt-section": ("COMPLETE",),
    "attempt-step-claimed": ("WROTE",),
    "attempt-step-finished": ("WROTE",),
    "attempt-transport": ("COMPLETE",),
    "attempt-map-ambiguous": ("WROTE",),
    "attempt-unmeasured": ("COMPLETE",),
    "attempt-transport-shape": ("COMPLETE",),
    "sha-cite": ("CLEAN", "1 commit citation(s) in 1 patch note(s)"),
}
SEEDED_LINES = {
    "agent-alarms": ("no progress for",),
    "dupe-gate": ("and no dupecheck.md",),
    "corpus-guard": ("MISSES (7)",),
    "queue-order": ("while the head is Q-demo-01",),
    "queue-claim": ("past the 6-hour bar",),
    "queue-handover": ("handed them to nobody",),
    "push-base": ("REFUSED", "is not the remote tip", "the remote has 1 commit(s) this base does not",
                  "git fetch origin && git rebase origin/main"),
    "lifecycle-rows": ("does not name it", "a row is the record of a state"),
    "programme-records": ("holds a scope and no STATE.md",),
    "bind-library-absent": ("an absent library is not a clean tree",),
    "queue-order-absent": ("Q-demo-99",),
    "attempt-verdict": ("REFUSED",),
    "attempt-section": ("REFUSED",),
    "attempt-step-claimed": ("REFUSED", "runs Q-demo-02 while the head is Q-demo-01"),
    "attempt-step-finished": ("REFUSED",),
    "attempt-transport": ("REFUSED",),
    "attempt-map-ambiguous": ("REFUSED",),
    "attempt-unmeasured": ("REFUSED",),
    "attempt-transport-shape": ("REFUSED",),
    "sha-cite": ("DEFECTS", "names no repository"),
}
# Every gate in the loop now has a seeded case. This map stays because the honest state may not be that
# again: a new gate without one is printed here by name rather than passing as if it had been proven.
UNCOVERED = {
    # Asked for and left out on purpose (main, 2026-12-10 12:36). `gen_resume.py --check` reads the whole tree, so a
    # stage that carries only the resume inputs reds its own control: the file it compares is generated from every
    # row, and a partial copy is stale against it by construction. A case needs a pre-plant hook that runs
    # `gen_resume.py --write` inside the staged tree first, which is a real piece of work for a warning line. The
    # reason is written here so the next reader does not re-derive it from a red control.
    "resume": "its control reds on any partial stage, because gen_resume.py --check compares the file against the "
              "whole tree; a case needs a pre-plant `--write` hook inside the stage, not a wider file list",
}
# A dated run page, as `playbooks/recon.md` section 5 writes them. Shared with the target-recon plant so the case
# and the gate cannot drift apart about what a page is called.
RUN_PAGE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.md$")
# A case whose point is a refusal for a specific reason has to be refused for that reason. `seeded != 0` alone
# accepts a gate that went red over something else in the staged tree, which is a proof that proves nothing - so the
# case names the words its refusal has to carry, and they are read out of the seeded run's own output.
MUST_SAY = {
    # The tool validates its own document and says so; before 2026-12-15 the only "refusal" was a NameError.
    "knowledge-serve-json": "the --json document does not parse",
    "state-file-guard": "carries nothing but the loop's own state",
    "target-recon": "holds a plan and no run page",
    "knowledge-anchors-prose": "outside a Shape cell",
    "agent-table-no-row": "carries no row for it",
    "agent-table-empty-alarm": "the `alarm` cell is empty",
    "agent-table-no-benchmark": "the `benchmark` cell is empty",
    "lifecycle-rows": "programmes/demo/attempts/b.md",
    "programme-records": "programmes/demo",
    "bind-library-absent": "the class library is absent",
    "queue-order-absent": "no queue carries it",
    "attempt-verdict": "still the template sentence",
    "attempt-section": "is a heading with nothing under it",
    "attempt-step-claimed": "is claimed by",
    "attempt-step-finished": "is done, and an attempt on a finished step",
    "attempt-transport": "does not say what was sent from where",
    "attempt-map-ambiguous": "does not say which this attempt is about",
    "attempt-unmeasured": "which says nothing was measured",
    "attempt-transport-shape": "does not name the request shape",
}
# A case whose control run is a machine-readable mode has to prove the output parses and carries the same content
# the text mode prints: a refusal on the planted defect says nothing about a mode that was already broken on a clean
# tree. The value is the field the object has to carry, compared against the text mode's own line.
MUST_PARSE_JSON = {"knowledge-serve-json": "line"}

# A gate that judges a change against its own previous run needs that run to exist before the control can measure
# anything. The stage is fresh every time, so the case makes the first run itself.
WARM = {"agent-table", "agent-table-no-row", "agent-table-empty-alarm", "agent-table-no-benchmark"}

# A gate that refuses the estate for a red of its own can still prove the thing its case is about, provided the
# refusal is the same in both modes: the case then judges the mode, and the estate's red stays on the gate's run
# against the real tree, where it belongs.
CONTROL_MAY_REFUSE = {"knowledge-serve-json"}


def _agent_alarms_id(text, dest):
    """The refusal names the lane the plant stopped, whatever id that lane has today."""
    stopped = PLANTED.get("agent-alarms") or ""
    return ["ALARM   %s" % stopped] if stopped else []


def dynamic_lines(name, text, dest):
    """Expectations that name a value the fixture only produces at run time, such as a sha.

    A static line cannot say "the refusal names both shas" without hard-coding a sha that changes on every run, so a
    case that needs one registers a function here and this asks it what the run should have said.
    """
    fn = DYNAMIC_LINES.get(name)
    return [] if not fn else [w for w in fn(text, dest) if w not in text]


DYNAMIC_LINES = {}

# What a plant actually moved, for the cases whose expectation is the row it chose rather than a literal id.
PLANTED = {}


def _push_base_shas(text, dest):
    """The remote tip and the local base, read from the staged fixture, so the refusal can be held to both."""
    bare = dest.rstrip("/") + "-remote.git"
    def rev(*args):
        p = subprocess.run(list(args), capture_output=True, text=True)
        return p.stdout.strip() if p.returncode == 0 else ""
    tip = rev("git", "-C", bare, "rev-parse", "refs/heads/main")
    head = rev("git", "-C", dest, "rev-parse", "HEAD")
    base = rev("git", "-C", dest, "merge-base", "HEAD", tip) if tip else ""
    return [x[:12] for x in (tip, base or head) if x]


DYNAMIC_LINES["push-base"] = _push_base_shas
DYNAMIC_LINES["agent-alarms"] = _agent_alarms_id


# The root of the tree is part of the attempt-gate stage. zt_gate regenerates the brief against `--repo` and the
# generator backticks a path only when the file exists, so a root file the stage lacks changes the brief and the
# control run exits 1 on its own stage - a case that cannot tell its failure from its planted defect. This list is
# the root files the stage expects to carry.
#
# A root file the tree gained and this list does not name is a finding, not a refusal (main's ruling, 2026-12-10
# 03:53). It used to raise SystemExit, which killed this script's whole stdout: gate-loop reads this JSON for every
# gate's proof status, so one unexpected root file - PLAN.md at 00:30, VERSION at 00:46, a dated day plan at 01:29 -
# turned all 70 rows UNPROVEN behind a JSONDecodeError for 3h20m, and the loop still printed PASS beside each one.
# The stage carries every root file that is present, so the case still runs; the finding names the file the
# expectation list is missing and gate-loop prints it as a row. A date-stamped root file can therefore never disable
# the selftest again, and adding one here would have made the stage carry a file that does not exist tomorrow.
FINDINGS = []
ROOT_FILES = [
    "AGENTS.md", "BOOT.md", "CLAIMS.md", "COMMITMENTS-2026-12-07-08.md", "ESTATE-REGISTER.md", "ESTATE.md",
    "FINISH-LINES.md", "MEMORY.md", "OWNER-CONTEXT.md", "README.md", "REDACTION-MANIFEST.md", "RESUME.md",
    "STATE-NOW.md", "STATE.md", "TODAY-PLAN.md", "WORKING-STANDARD.md", "_registry.md", ".gitignore",
]

CITED_RE = re.compile(r"(?:programmes|_shared|_knowledge|submissions|radar|playbooks|writeups|tools)/"
                      r"[A-Za-z0-9._/-]+")


def attempt_gate_paths(root, paths, prog):
    """What the attempt-gate stage has to carry, worked out from the tree instead of assumed.

    Two rots with one cause: the stage was written against an older shape of the tree. A root file the tree gained
    changes the brief the generator produces, because a reference is backticked only when the file exists; and a
    cited attempt in another programme's folder is the same defect one level down. So the stage carries every root
    file the tree has - refusing by name if the tree grows one this file does not list - and every repo-relative
    path the programme's own generated files cite.
    """
    # `.git` is a file in a worktree and is never part of a stage; every other root file is, or the stage is
    # being built against a tree that no longer exists.
    have = sorted(f for f in os.listdir(root)
                  if os.path.isfile(os.path.join(root, f)) and f != ".git")
    unknown = [f for f in have if f not in ROOT_FILES]
    if unknown:
        FINDINGS.append({"case": "attempt-gate", "unknown_root_files": unknown,
                         "note": "root file(s) the attempt-gate stage's ROOT_FILES list does not name; the stage "
                                 "carries them anyway, so the case still runs - add the name to ROOT_FILES in "
                                 "scripts/zt_selftest.py to record that the tree was expected to have it"})
    out = list(paths) + [f for f in have if f not in paths]
    prog_dir = os.path.join(root, "programmes", prog)
    cited = set()
    for name in ("LANE-BRIEF.md", "EXHAUSTION.md", "LEDGER.json", "STATE.md"):
        p = os.path.join(prog_dir, name)
        if not os.path.isfile(p):
            continue
        for m in CITED_RE.finditer(open(p, encoding="utf-8", errors="replace").read()):
            rel = m.group(0).rstrip("/")
            if rel not in out and os.path.isfile(os.path.join(root, rel)):
                cited.add(rel)
    return out + sorted(cited)


def first_programme(root):
    """The first programme folder that carries a generated LEDGER.json, so the seeded case has one to stamp."""
    base = os.path.join(root, "programmes")
    for prog in sorted(os.listdir(base)):
        if os.path.isfile(os.path.join(base, prog, "LEDGER.json")):
            return prog
    raise SystemExit("selftest: no programme folder has a LEDGER.json to seed")


def first_lane_programme(root):
    """The first programme holding a lane folder, so the seeded case has lane files to read."""
    base = os.path.join(root, "programmes")
    for prog in sorted(os.listdir(base)):
        if os.path.isdir(os.path.join(base, prog, "lanes")):
            return prog
    raise SystemExit("selftest: no programme holds a lanes folder to seed")


def first_joinable(root):
    """The first programme carrying both tables the join reads, so the seeded case has a pair to join."""
    base = os.path.join(root, "programmes")
    for prog in sorted(os.listdir(base)):
        folder = os.path.join(base, prog)
        if (os.path.isfile(os.path.join(folder, "KNOWLEDGE.md"))
                and os.path.isfile(os.path.join(folder, "LIFECYCLE.md"))):
            return prog
    raise SystemExit("selftest: no programme carries both KNOWLEDGE.md and LIFECYCLE.md to join")


def first_claimable(root):
    """The first programme the join itself reports a claim for.

    first_joinable answers "which programme has both tables", and that is not the question the seeded case asks: a
    programme can carry a KNOWLEDGE.md with no status claim in it at all, and then the plant has nothing to make
    disagree with a row. On 2026-12-13 aiven was that programme - 12 lifecycle rows and 0 claims - so the plant
    returned "" and the case reported "seeded 0" with no defect behind it. The first attempt at this fix guessed the
    claim shape from the prose and picked cloudinary, which the join also read as 0 claims. So the selection asks
    the join, through the same entry point the gate uses, and takes the count it prints: the case stages the
    programme whose claims the gate will actually check.
    """
    base = os.path.join(root, "programmes")
    join = os.path.join(root, "scripts", "knowledge_join.py")
    # The sentence below is parsed by this selection and by scripts/knowledge-join-gate.py, so it is load-bearing:
    # on 2026-12-15 a label change in knowledge_join.py ("12 of 18 ... carry a vocabulary status") stopped this
    # regex matching, the selection found no programme, the selftest exited without its document, and 50 gates read
    # NOT-PROVEN. A sentence two programs read is an interface, and it moved without one of them.
    counted = re.compile(r"(\d+) of (\d+) lifecycle row\(s\) carry a vocabulary status, (\d+) claim\(s\)")
    if not os.path.isfile(join):
        raise SystemExit("selftest: scripts/knowledge_join.py is not here, so no claim can be counted")
    for prog in sorted(os.listdir(base)):
        folder = os.path.join(base, prog)
        if not (os.path.isfile(os.path.join(folder, "KNOWLEDGE.md"))
                and os.path.isfile(os.path.join(folder, "LIFECYCLE.md"))):
            continue
        p = subprocess.run([sys.executable, join, "--programme", os.path.join("programmes", prog)],
                           capture_output=True, text=True, cwd=root)
        out = ((p.stdout or "") + (p.stderr or ""))
        m = counted.search(out)
        if m and int(m.group(3)) > 0:
            return prog
    raise SystemExit("selftest: no programme carries a status claim the join can contradict")


def first_live_programme(root):
    """The first `live` row of the index whose folder is in the tree.

    The cadence check judges a live row by the newest commit that touched that programme's folder, so the case has
    to stage one of them; picking it from the index at run time rather than naming one here keeps the case green
    when a programme closes and its row changes state.
    """
    path = os.path.join(root, "programmes", "_INDEX.md")
    header = None
    for line in open(path, encoding="utf-8").read().splitlines():
        s = line.strip()
        if not s.startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if header is None:
            if any(c.lower() == "entry" for c in cells) and any(c.lower() == "state" for c in cells):
                header = {c.lower(): i for i, c in enumerate(cells)}
            continue
        if all(set(c) <= set("-: ") for c in cells) or len(cells) != len(header):
            continue
        if cells[header["state"]].lower().strip("*` ") != "live":
            continue
        slug = next((s2 for s2 in re.findall(r"`([a-z0-9][a-z0-9-]{1,40})`", cells[header["entry"]])
                     if os.path.isdir(os.path.join(root, "programmes", s2))), None)
        if slug:
            return slug
    raise SystemExit("selftest: no live row in the index names a programme folder to stage")


def stage(root, paths, dest):
    for rel in paths:
        src = os.path.join(root, rel)
        dst = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.isdir(src):
            shutil.copytree(src, dst)
        elif os.path.isfile(src):
            shutil.copy2(src, dst)
    # ahead.py reads the registers to judge a row; the exclusion tables are its input
    for prog in sorted(os.listdir(os.path.join(root, "programmes"))):
        ex = os.path.join(root, "programmes", prog, "EXCLUSIONS.md")
        if os.path.isfile(ex):
            dst = os.path.join(dest, "programmes", prog)
            os.makedirs(dst, exist_ok=True)
            shutil.copy2(ex, dst)


def run(cmd, root, scripts_root, env=None, gate_name=None):
    # The gate lives in the real repo; only its --repo argument points at the staged copy - except for the gates in
    # STAGED_GATE, whose defect is planted in a module beside them.
    base = os.path.basename(cmd[1])
    # ahead.py and _ingest/check.py take --root, and it names the tree each of them judges rather than a repo.
    flag = "--root" if base in ("ahead.py", "check.py", "snapshot-shrink.py", "dupe_gate.py", "state-now-check.py") else "--repo"
    # sha-cite reads notes from the staged tree but resolves the hashes in a real object store, which
    # a staged copy does not have. --objects points at the checkout the notes belong to.
    stage_is_repo = os.path.isdir(os.path.join(root, ".git"))
    extra = ["--objects", (root if stage_is_repo else scripts_root)] if base == "sha-cite.py" else []
    flag_default = flag
    if base == "check-map-ids.py":
        # This checker takes the map file as its argument rather than a --repo, so the staged copy has to be named
        # outright. Without this it read the real map and the seeded case passed on a clean tree, which is the
        # exact shape of a proof that proves nothing.
        argv = [cmd[0], os.path.join(scripts_root, "scripts", base), os.path.join(root, cmd[2])]
        p = subprocess.run(argv, cwd=scripts_root, capture_output=True, text=True, env=env)
        text = ((p.stdout or "") + (p.stderr or "")).strip()
        return p.returncode, (text.splitlines()[-1:] or [""]), text
    if base == "ahead-case.py":
        p = subprocess.run([cmd[0], os.path.join(scripts_root, "scripts", base)] + cmd[2:],
                           cwd=scripts_root, capture_output=True, text=True, env=env)
        text = ((p.stdout or "") + (p.stderr or "")).strip()
        return p.returncode, (text.splitlines()[-1:] or [""]), text
    if base == "dupe-shape-case.py":
        # This case builds its own throwaway repository and takes a fixture path, not a --repo: handing it one made it
        # exit 2 on an unrecognised argument, which reads as a refusal and proves nothing.
        p = subprocess.run([cmd[0], os.path.join(scripts_root, "scripts", base)] + cmd[2:],
                           cwd=scripts_root, capture_output=True, text=True, env=env)
        text = ((p.stdout or "") + (p.stderr or "")).strip()
        return p.returncode, (text.splitlines()[-1:] or [""]), text
    if base == "payload-presence-check.py":
        # This check reads its rows and captures from the working directory and takes no --repo, so the staged copy
        # is the tree it runs in. Handing it --repo made it exit 2 on an unrecognised argument, and a case whose
        # control run is red proves nothing about the gate.
        p = subprocess.run([cmd[0], os.path.join(scripts_root, "scripts", base)] + cmd[2:],
                           cwd=root, capture_output=True, text=True, env=env)
        text = ((p.stdout or "") + (p.stderr or "")).strip()
        return p.returncode, (text.splitlines()[-1:] or [""]), text
    # cmd[1] is the gate's own path in the repo, so a gate outside scripts/ (_ingest/check.py) is found too.
    gate_path = os.path.join(scripts_root, cmd[1])
    if gate_name in STAGED_GATE and os.path.isfile(os.path.join(root, cmd[1])):
        gate_path = os.path.join(root, cmd[1])
    argv = [cmd[0], gate_path] + cmd[2:] + extra + [flag, root]
    p = subprocess.run(argv, cwd=scripts_root, capture_output=True, text=True, env=env)
    text = ((p.stdout or "") + (p.stderr or "")).strip()
    return p.returncode, (text.splitlines()[-1:] or [""]), text


# A proof case is only a proof if its control passes: a gate that is red on the fixture and red on the planted defect
# cannot tell the two apart, and 13 of the 78 cases read that way on 2026-12-10 - `seeded_exit` equal to
# `control_exit`, every one of them because the fixture was a copy of a tree that already owes the debt the case
# exists to prove the gate can catch. Each entry here makes its own stage clean before the control run, so the case
# judges the rule and not the estate's health. The hook is one place for every case; the fixtures are per case
# because only the case knows what a clean tree for its gate looks like.
CLEAN = {}


def clean_case(name):
    def register(fn):
        CLEAN[name] = fn
        return fn
    return register


@clean_case("one-entry")
@clean_case("one-entry-token")
@clean_case("one-entry-pointer")
def clean_one_entry(dest, root):
    """`_knowledge/LANES.md` is one of the front-door files, and in the live tree it does not yet name `AGENTS.md` in
    its first 25 lines - that is the Entry files lane's debt, recorded in `_shared/GATE-DEBT-2026-12-10.md`. The
    fixture is the file the gate asks for, so the case proves the prose net and not the debt.

    The same reading covers the read order: it names the day's file, `_shared/DAILY/<today>.md`, and the estate does
    not carry today's until a lane writes it - so at 00:30 the gate refuses a read order pointing at a file that is
    not there, which is true of the estate and not of the rule. The fixture holds the file the read order names.
    """
    path = os.path.join(dest, "_knowledge", "LANES.md")
    line = "Read `AGENTS.md` first: it is the entry point for every lane.\n\n"
    if not os.path.isfile(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w", encoding="utf-8").write(line)
    for rel in READ_ORDER:
        target = os.path.join(dest, rel)
        if os.path.isfile(target):
            continue
        os.makedirs(os.path.dirname(target) or dest, exist_ok=True)
        with open(target, "w", encoding="utf-8") as fh:
            # The gate asks two things of a file in the read order: that it is there, and that a lane starting
            # there is sent to the entry point. A placeholder without the pointer is refused for the second
            # reason instead of proving the prose rule, which is what the plant is about.
            fh.write("# %s\n\nRead `AGENTS.md` first: it is the entry point for every lane.\n\n"
                     "the day's file, in the read order and in the tree\n" % os.path.basename(rel))


@clean_case("committer-gate")
def clean_committer_gate(dest, root):
    """A baseline that names only commits the staged log carries.

    The baseline is the estate's record of web-editor commits made before the marker rule; the case stages a prepared
    log of five. The baseline grew past that log (eight more commits on 2026-12-12), so the control run refused eight
    rows as exemptions that no longer refer to anything - a true finding about the estate's log, not about the rule
    the case plants. Trimming the staged copy to the intersection keeps the gate's rule untouched and stops the
    fixture going stale every time a commit is added to the real baseline.
    """
    log = os.path.join(dest, "_shared", "committer-log-fixture.txt")
    base = os.path.join(dest, "_shared", "COMMITTER-BASELINE.txt")
    if not (os.path.isfile(log) and os.path.isfile(base)):
        return
    in_log = {ln.split()[0] for ln in open(log, encoding="utf-8").read().splitlines()
              if ln.strip() and not ln.startswith(" ") and re.match(r"^[0-9a-f]{7,40}\b", ln.strip())}
    keep = [ln for ln in open(base, encoding="utf-8").read().splitlines()
            if ln.startswith("#") or not ln.strip() or ln.strip() in in_log]
    with open(base, "w", encoding="utf-8") as fh:
        fh.write("\n".join(keep) + "\n")
        return
    text = open(path, encoding="utf-8").read()
    if "AGENTS.md" in "\n".join(text.splitlines()[:25]):
        return
    open(path, "w", encoding="utf-8").write(line + text)


@clean_case("knowledge-anchors")
@clean_case("knowledge-anchors-prose")
def clean_knowledge_anchors(dest, root):
    """The live tree has one row with no anchor on its Shape cell (`classes/PRIMITIVES.md:326`, C70). The case is
    about an anchor whose fragment is missing, so the fixture is a library with no row that owes an anchor."""
    for dirpath, _dirs, files in os.walk(os.path.join(dest, "_knowledge")):
        for name in files:
            if name != "PRIMITIVES.md":
                continue
            path = os.path.join(dirpath, name)
            lines = open(path, encoding="utf-8").read().split("\n")
            kept = [line for line in lines if not re.match(r"^\|\s*C70\s*\|", line)]
            if len(kept) != len(lines):
                open(path, "w", encoding="utf-8").write("\n".join(kept))


def plant_rules_index(dest):
    p = os.path.join(dest, "_shared", "OWNER-RULES.md")
    with open(p, "a", encoding="utf-8") as fh:
        fh.write("\n**99. A seeded rule that the index does not list.**\n")
    return "a rule heading with no index line"


def plant_index_lint(dest):
    p = os.path.join(dest, "programmes", "_INDEX.md")
    s = open(p, encoding="utf-8").read()
    new = re.sub(r"\| (live|parked|blocked|done|dropped|closed) \|", "| borked |", s, count=1)
    open(p, "w", encoding="utf-8").write(new)
    return "a row whose state is not one of the six"


def plant_knowledge(dest):
    for dirpath, _dirs, files in os.walk(os.path.join(dest, "_knowledge")):
        for name in sorted(files):
            if name != "PRIMITIVES.md":
                continue
            p = os.path.join(dirpath, name)
            s = open(p, encoding="utf-8").read()
            m = re.search(r'\[A:\s*[A-Za-z0-9_.-]+\s*"((?:[^"\\]|\\.)*)"', s)
            if m:
                open(p, "w", encoding="utf-8").write(
                    s[:m.start(1)] + "a fragment that is not in the capture" + s[m.end(1):])
                return "an anchor whose fragment is not in its capture"
    return ""


def plant_claim_counts(dest):
    """An anchor whose fragment is not in its capture, which is the defect the claim exists to refuse.

    The same defect the knowledge-anchors case plants, and deliberately so: the claim's numbers all come from
    the lint's own reconciliation line, so the only defect that can honestly be seeded into the claim is one
    the lint is supposed to catch. A defect the lint passes would prove nothing about the wrapper.
    """
    return plant_knowledge(dest)


def plant_ahead(dest):
    """Seed a second active row into a lane that already holds one.

    The source row has to be one the gate itself counts as active (`ready`, or `gated` with
    `kind: measurement`), because the defect is the pair. An earlier version copied MM-1 and set
    the copy to ready; when MM-1 was submitted the lane no longer held an active row, so the
    planted row stopped being a defect and the case read 3 of 4 while looking like a pass.
    """
    p = os.path.join(dest, "submissions", "_QUEUE.md")
    lines = open(p, encoding="utf-8").read().splitlines()
    hdr = next((l for l in lines if l.startswith("|") and "class" in l and "state" in l), "")
    h = [c.strip().strip("`* ") for c in hdr.strip().strip("|").split("|")]
    state_i = h.index("state") if "state" in h else 7
    for line in lines:
        if not line.startswith("|") or set(line.strip()) <= set("|- "):
            continue
        cells = [c for c in line.strip().strip("|").split("|")]
        if len(cells) <= state_i:
            continue
        state = cells[state_i].strip().strip("*_ ")
        active = state.startswith("ready") or ("gated" in state and "measurement" in state)
        if not active:
            continue
        # Two copies, both ready: the header allows one ready row AND one gated row of
        # kind: measurement per lane, so a single copy beside a gated-measurement row is legal and
        # the gate was right to pass it. Two ready rows in one lane is the defect, and it holds
        # whatever the queue's other rows are doing.
        i = lines.index(line)
        for n, ident in ((1, " ZZ-8 "), (2, " ZZ-9 ")):
            dup = list(cells)
            dup[0] = ident
            dup[state_i] = " ready "
            lines.insert(i + n, "|" + "|".join(dup) + "|")
        open(p, "w", encoding="utf-8").write("\n".join(lines) + "\n")
        return "two ready rows in the lane that already holds one"
    raise RuntimeError("no active row in the queue to duplicate - the queue-ahead case cannot be seeded")


def plant_gate_modes(dest):
    """Put one gate back into the mode that prints the numbers and exits 0 whatever it finds."""
    p = os.path.join(dest, "scripts", "gate-loop.py")
    s = open(p, encoding="utf-8").read()
    new = s.replace('"--gate"', '"--report"', 1)
    if new == s:
        raise RuntimeError("no --gate in the loop's gate list to swap - the case cannot be seeded")
    open(p, "w", encoding="utf-8").write(new)
    return "a gate back in --report, the mode that exits 0 whatever it finds"


def plant_gate_capture(dest):
    """Read a gate's exit code through a pipe, which reports the last command's status instead."""
    p = os.path.join(dest, ".github", "workflows", "gates.yml")
    s = open(p, encoding="utf-8").read()
    s += ("\n      - name: seeded\n        run: python3 scripts/knowledge-lint.py --repo . --gate | tail -5\n")
    open(p, "w", encoding="utf-8").write(s)
    return "a gate's exit code read through a pipe"


def gitify(dest, stamp=None):
    """Make a staged copy a git repository: these gates read the tracked file list, not the directory.

    `stamp` pins the commit's author and committer dates, and each case that needs one passes its own. A gate that
    measures a commit against the day it runs needs the fixture's commit to land on that day by construction, not
    by the clock: `bounty-cadence` reads the working day from local midnight, so a commit stamped "now" at 23:59:59
    reds its own control and the case reads as a refusal. `agent-table` measures an age in hours and wants its
    commit at now, so one shared pin would trade one latent defect for another.
    """
    for cmd in (["init", "-q"], ["add", "-A"]):
        subprocess.run(["git", "-C", dest] + cmd, check=True)
    env = dict(os.environ)
    if stamp:
        env["GIT_AUTHOR_DATE"] = stamp
        env["GIT_COMMITTER_DATE"] = stamp
    subprocess.run(["git", "-C", dest, "-c", "user.email=selftest@local.invalid",
                    "-c", "user.name=selftest", "commit", "-qm", "staged"], check=True, env=env)


def commit_all(dest, message):
    """Commit what the working tree holds, so a case can build a history of more than one commit."""
    subprocess.run(["git", "-C", dest, "add", "-A"], check=True)
    subprocess.run(["git", "-C", dest, "-c", "user.email=selftest@local.invalid",
                    "-c", "user.name=selftest", "commit", "-qm", message], check=True)


def stage_sha_cite(dest):
    """One repository, one commit, one patch note that cites that commit and names the repository.

    Self-contained on purpose: the note and the object that answers it are made here, so the control run measures
    the citation rule and nothing about the checkout the selftest itself runs in.
    """
    gitify(dest)
    name = "Tawffik/fixture-repo"
    subprocess.run(["git", "-C", dest, "remote", "add", "origin", "https://github.com/%s.git" % name], check=True)
    sha = subprocess.run(["git", "-C", dest, "rev-parse", "--short=8", "HEAD"],
                         capture_output=True, text=True, check=True).stdout.strip()
    notes = os.path.join(dest, "_shared", "patches")
    os.makedirs(notes, exist_ok=True)
    note = os.path.join(notes, "control-note.md")
    with open(note, "w", encoding="utf-8") as fh:
        fh.write("# a patch note that cites the commit it landed as\n\n**Repo:** `%s`\n\nlanded at `%s`\n"
                 % (name, sha))
    # The control run on a stage that has the repository but not the note prints `CLEAN 0 commit citation(s) in 0
    # patch note(s)` and exits 0 - a clean run that read nothing, which then fails the case as "a run never said",
    # the least useful message a harness can give. The fixture is checked here instead, so a stage that lost its
    # note stops the run and says why. This is the one state found that produces that failure without the gate
    # being wrong: on 2026-12-09 the case failed once this way and passed forty times afterwards, unreproduced.
    if not os.path.isfile(note) or not glob.glob(os.path.join(notes, "*.md")):
        raise RuntimeError("the sha-cite stage carries no control note, so the control run would read zero "
                           "citations and pass on nothing; the fixture is missing, not the gate")


def stage_secret_history(dest):
    """A repository whose tree and history are both clean: the control run for the history case."""
    with open(os.path.join(dest, "README.md"), "w", encoding="utf-8") as fh:
        fh.write("# a fixture repository\n\nNo credential here, in the tree or in the history.\n")
    gitify(dest)


def plant_secret_history(dest):
    """A credential added in one commit and removed in the next: the tree at HEAD is clean and the history is not.

    The key is assembled from fragments for the same reason the secret-scan case assembles its own: written out, it
    puts a credential shape in a tracked file, and secret-scan refuses this tree - correctly.
    """
    key = "AKIA" + "IOSFODNN7" + "EXAMPLE"
    path = os.path.join(dest, "config.py")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write('aws_key = "%s"\n' % key)
    commit_all(dest, "add a credential")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write('aws_key = "redacted"\n')
    commit_all(dest, "remove it")
    return "a credential added in one commit and removed in the next, so the tree is clean and the history is not"


def stage_gen_start_here(dest, root):
    """A two-document git repository and the index generated from it.

    The index check reads `git ls-files '*.md'` and `_shared/START-HERE.md`; nothing else. So the stage is
    two files and a script, not the estate.
    """
    os.makedirs(os.path.join(dest, "scripts"), exist_ok=True)
    os.makedirs(os.path.join(dest, "_shared"), exist_ok=True)
    shutil.copy2(os.path.join(root, "scripts", "gen_start_here.py"), os.path.join(dest, "scripts", "gen_start_here.py"))
    for name, text in (("AGENTS.md", "# The start\n\nRead this file first.\n"),
                       ("GUIDE.md", "# A guide\n\nThe second document in the tree.\n")):
        with open(os.path.join(dest, name), "w", encoding="utf-8") as fh:
            fh.write(text)
    gitify(dest)
    subprocess.run([sys.executable, "scripts/gen_start_here.py", "--repo", ".", "--write"],
                   cwd=dest, capture_output=True, text=True)


def plant_gen_start_here(dest):
    """A tracked markdown file the index does not describe: the index is stale against the tree."""
    with open(os.path.join(dest, "THIRD.md"), "w", encoding="utf-8") as fh:
        fh.write("# A third document\n\nAdded after the index was generated.\n")
    subprocess.run(["git", "-C", dest, "add", "THIRD.md"], check=True)
    return "a tracked markdown file the index does not describe"


def stage_clock_free(dest, root):
    """The gate, the generator it imports, and one programme carrying a ledger and a state.

    clock_check rebuilds a programme's LEDGER.json and LANE-BRIEF.md twice - once at the real clock, once with it
    pushed forward - and imports the generator from the directory it lives in. The defect this case plants is a
    field in that generator computed from today, so the two have to travel together: the only other way to seed it
    is to write a clock read into the real scripts/zt_harness.py, which is part of the tree the gate judges.

    The LEDGER.json is a stub. The gate never reads it; `sample()` only asks that it exists beside a STATE.md, and
    both files are regenerated from the programme's inputs rather than compared with what is on disk.
    """
    os.makedirs(os.path.join(dest, "scripts"), exist_ok=True)
    for name in ("clock_check.py", "zt_harness.py"):
        shutil.copy2(os.path.join(root, "scripts", name), os.path.join(dest, "scripts", name))
    prog = os.path.join(dest, "programmes", "alpha")
    os.makedirs(prog, exist_ok=True)
    with open(os.path.join(prog, "STATE.md"), "w", encoding="utf-8") as fh:
        fh.write("# alpha\n\nThe scope page was last read 2026-12-08.\n")
    with open(os.path.join(prog, "LEDGER.json"), "w", encoding="utf-8") as fh:
        fh.write('{"record_root": "."}\n')


def plant_clock_free(dest):
    """A ledger field computed from today, in the generator the gate imports.

    This is the defect the gate exists for, in the shape it arrived on 2026-12-08: the generator wrote an age
    measured from today, so every derived file moved at midnight with every input hash unchanged.
    """
    p = os.path.join(dest, "scripts", "zt_harness.py")
    s = open(p, encoding="utf-8").read()
    anchor = "    return ledger, root\n"
    if anchor not in s:
        raise RuntimeError("no `return ledger, root` in the staged generator to plant beside")
    if "from datetime import datetime" not in s:
        # Without the module-level name the planted line would raise NameError, the gate would exit non-zero for a
        # reason that is not a refusal, and this case would read refused on a generator that has no clock in it.
        raise RuntimeError("the staged generator no longer imports `datetime`, so the clock read cannot be planted")
    s = s.replace(anchor, '    ledger["generated_on"] = datetime.now().strftime("%Y-%m-%d")\n' + anchor, 1)
    open(p, "w", encoding="utf-8").write(s)
    return "a LEDGER.json field computed from today, in the generator the gate imports"


def plant_one_entry(dest):
    """A second front-door file calling itself the start in prose and carrying no token.

    This is the shape five files had on 2026-12-09. The token rule cannot see it - the line has no
    `entry-point: yes` - so the case is about the prose net, and the line names no other file, which is what makes
    it a claim rather than a pointer.
    """
    p = os.path.join(dest, "BOOT.md")
    lines = open(p, encoding="utf-8").read().splitlines()
    lines.insert(1, "This file is the entry point for every run.")
    open(p, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    return "a second front-door file calling itself the start in prose, with no token"


def plant_one_entry_pointer(dest):
    """A front-door file that stops naming the entry point in its first 25 lines.

    The other half of the rule the two cases above prove: those cover a second file claiming the start and a second
    file carrying the token, and neither covers a file that is on the front door and simply stops sending a lane on.
    STATE-NOW.md is the file this was measured on: on 2026-12-15 it was rewritten as a pointer to `_shared/STATE.md`
    and the line naming `AGENTS.md` went with the old text, so a lane landing there was told where the state is and
    not where the record starts.
    """
    p = os.path.join(dest, "STATE-NOW.md")
    lines = open(p, encoding="utf-8").read().splitlines()
    kept = [l for l in lines[:25] if "AGENTS.md" not in l]
    if len(kept) == len(lines[:25]):
        raise RuntimeError("STATE-NOW.md names no AGENTS.md in its first 25 lines, so there is nothing to take out")
    open(p, "w", encoding="utf-8").write("\n".join(kept + lines[25:]) + "\n")
    return "a front-door file that stops naming AGENTS.md in its first 25 lines"


def plant_one_entry_token(dest):
    """The other half of the same rule: a second file carrying the token itself."""
    p = os.path.join(dest, "_shared", "NEXT.md")
    lines = open(p, encoding="utf-8").read().splitlines()
    lines.insert(1, "entry-point: yes")
    open(p, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    return "a second file carrying `entry-point: yes`"


def stage_evidence_header(dest):
    """One evidence file with the header Rule 61 asks for: a map row and a primitive.

    The gate reads programmes/*/0*-evidence/**.md, so the case builds that folder rather than copying a real
    programme: a real one's grandfathered files are only grandfathered through scripts/evidence_header_allow.txt,
    which is not in the stage, and staging the allowlist too would make the control run depend on a debt list.
    """
    d = os.path.join(dest, "programmes", "alpha", "01-evidence")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "seed.md"), "w", encoding="utf-8") as fh:
        fh.write("map_row: D10\nprimitive: C1\n\n# a seeded evidence file carrying the header Rule 61 asks for\n")


def plant_payload_presence(dest):
    """A primitives row whose Shape cell states a request and a body that appear in none of the captures it cites.

    Copied from the row's own shape rather than invented: the case takes an existing row that the gate reads clean,
    keeps its Source cell, and swaps the payload for one no capture can carry. A plant that also broke the row's
    format would be refused for the format and would prove nothing about the presence check.
    """
    p = os.path.join(dest, "_knowledge", "classes", "PRIMITIVES.md")
    with open(p, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    out, planted = [], False
    for line in lines:
        if not planted and line.startswith("| C39 |"):
            cells = line.split("|")
            cells[5] = (" A seeded shape: `POST /seeded/absent-route` with a body "
                        "`{\"seeded\":\"no-capture-carries-this\"}`. [A: X37 \"attacker sends POST\" "
                        "captures/x37-litellm-chains.md] ")
            line = "|".join(cells)
            planted = True
        out.append(line)
    if not planted:
        raise RuntimeError("plant_payload_presence: row C39 is not in the staged primitives file")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    return "a primitives row stating a payload no capture it cites carries"


def plant_state_now_direct(dest):
    """A lane the estate's lane list carries, with its line removed from the one-page state file.

    Deleting a line is the defect this check exists for: a lane that disappears from the file is a red, not a quiet
    omission. The lane is taken from `_knowledge/LANES.md` in the staged tree rather than named here, so the plant
    cannot go stale when a lane is renamed.
    """
    lanes = os.path.join(dest, "_knowledge", "LANES.md")
    with open(lanes, encoding="utf-8") as fh:
        text = fh.read()
    names = re.findall(r"^\|\s*([A-Z][^|]{3,60}?)\s*\|", text, re.M)
    p = os.path.join(dest, "STATE-NOW.md")
    lines = open(p, encoding="utf-8").read().split("\n")
    for i, line in enumerate(lines):
        if line.startswith("- ") and "|" in line:
            lines[i] = "- (a seeded line that names no lane) | 2026-12-10T00:00:00+02:00 | none"
            break
    else:
        raise RuntimeError("plant_state_now_direct: no lane line to replace")
    open(p, "w", encoding="utf-8").write("\n".join(lines))
    return "a lane line replaced by one that names no lane in the estate's list"


def plant_state_file_guard(dest):
    """A commit whose whole content is the loop's own state file: the accident of 2026-12-10, re-made on purpose.

    The file is written and committed alone, and added with `-f` because the estate's `.gitignore` names it: a plant
    that let git skip it would leave the case proving the gate on a tree with nothing wrong in it.
    """
    rel = os.path.join("_shared", "GATE-STATE.json")
    path = os.path.join(dest, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write('{"loop": "gate-loop/1", "seeded": "a state file a commit carried alone"}\n')
    subprocess.run(["git", "-C", dest, "add", "-f", rel], check=True)
    subprocess.run(["git", "-C", dest, "-c", "user.email=selftest@local.invalid",
                    "-c", "user.name=selftest", "commit", "-qm", "the loop talking to itself"], check=True)
    return "a commit carrying nothing but the loop's own state file"


def stage_target_recon(dest):
    """One programme with a plan and one dated run page, which is what the control run has to see.

    Built here rather than copied: the estate's own programmes are mid-flight, and a case that read them would go red
    on a lane's open debt instead of on the rule it plants.
    """
    slug = "seeded"
    plan = os.path.join(dest, "programmes", slug, "ATTACK-PLAN.md")
    os.makedirs(os.path.dirname(plan), exist_ok=True)
    with open(plan, "w", encoding="utf-8") as fh:
        fh.write("# Seeded attack plan\n\nA fixture programme, so the recon rule is measured on its own.\n")
    recon = os.path.join(dest, "programmes", slug, "recon")
    os.makedirs(recon, exist_ok=True)
    with open(os.path.join(recon, "2026-12-10-seeded-source.md"), "w", encoding="utf-8") as fh:
        fh.write("# A seeded run page\n\nOne page per source, dated, as the playbook writes them.\n")


def plant_target_recon(dest):
    """The run page taken away: a programme that holds a plan and no dated page under recon/."""
    recon = os.path.join(dest, "programmes", "seeded", "recon")
    for name in sorted(os.listdir(recon)):
        if RUN_PAGE_RE.match(name):
            os.remove(os.path.join(recon, name))
            return "a programme holding a plan and no dated run page"
    raise RuntimeError("plant_target_recon: the stage holds no dated run page to remove")


def plant_evidence_header(dest):
    """A second evidence file that names its row and no primitive: the half a lane with no header at all still
    gets wrong, and the half a check that only looked for `map_row:` would pass."""
    p = os.path.join(dest, "programmes", "alpha", "01-evidence", "no-primitive.md")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("map_row: D10\n\n# a seeded evidence file that names its row and no primitive\n")
    return "an evidence file with a map_row and no primitive"
def stage_scope_gate(dest):
    """One programme whose scope object can judge a host, and a ledger that sits inside it.

    Built here rather than copied from the tree: the real scope gate is red on programmes whose scope page was
    refused for a named field, and a case whose control run is red proves nothing about the gate. The scope is the
    smallest one that can judge anything - an apex, a wildcard over its subdomains, and one host on the
    out-of-scope list - so the plant has something to be refused by.
    """
    progs = os.path.join(dest, "programmes")
    shutil.rmtree(progs, ignore_errors=True)   # stage() copies every programme's EXCLUSIONS.md; this case names its own
    d = os.path.join(progs, "demo")
    os.makedirs(d)
    scope = {"schema": 1, "slug": "demo", "programme": "Demo", "platform": "Bugcrowd",
             "authorisation_reference": "https://bugcrowd.com/engagements/demo", "read_on": "2026-12-01",
             "assets": [{"tier": "Tier 1", "covers": "console.demo.io", "band": "P1"}],
             "in_scope_text": [], "in_scope_hosts": ["console.demo.io", "*.demo.io"],
             "out_of_scope_hosts": ["video.demo-video.test"], "host_coverage": "hosts"}
    with open(os.path.join(d, "scope.json"), "w", encoding="utf-8") as fh:
        json.dump(scope, fh)
    with open(os.path.join(d, "LEDGER.json"), "w", encoding="utf-8") as fh:
        json.dump({"assets": [{"covers": "console.demo.io"}], "rows": [{"asset": "console.demo.io"}]}, fh)


def plant_scope_gate(dest):
    """A ledger row naming a host the programme's own scope page puts out of scope."""
    p = os.path.join(dest, "programmes", "demo", "LEDGER.json")
    with open(p, encoding="utf-8") as fh:
        ledger = json.load(fh)
    ledger["rows"].append({"note": "saw video.demo-video.test"})
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(ledger, fh)
    return "a ledger row naming a host the scope page puts out of scope"


def stage_finding_cite(dest, root):
    """One finding that cites a row the library holds, beside the library and the binder that decide the ids.

    The id is read out of the staged library rather than written here, so the case does not go red the day a row
    is renumbered: what it tests is the citation rule, not the row.
    """
    progs = os.path.join(dest, "programmes")
    shutil.rmtree(progs, ignore_errors=True)   # stage() copies every programme's EXCLUSIONS.md; this case names its own
    os.makedirs(os.path.join(dest, "scripts"), exist_ok=True)
    shutil.copy2(os.path.join(root, "scripts", "zt_bind.py"), os.path.join(dest, "scripts", "zt_bind.py"))
    os.makedirs(os.path.join(dest, "_knowledge", "classes", "knowledge"), exist_ok=True)
    shutil.copy2(os.path.join(root, "_knowledge", "classes", "PRIMITIVES.md"),
                 os.path.join(dest, "_knowledge", "classes", "PRIMITIVES.md"))
    row = first_library_row(os.path.join(dest, "_knowledge", "classes", "PRIMITIVES.md"))
    d = os.path.join(progs, "demo", "reports", "finding-1-demo")
    os.makedirs(d)
    with open(os.path.join(d, "REPORT.md"), "w", encoding="utf-8") as fh:
        fh.write("# a finding that cites %s\n" % row)


def first_library_row(path):
    """The first `C<n>` row id the staged library defines, so the finding cites one that resolves."""
    for line in open(path, encoding="utf-8").read().splitlines():
        m = re.match(r"\|\s*(C\d+)\s*\|", line)
        if m:
            return m.group(1)
    raise SystemExit("selftest: the staged library defines no C row to cite")


def plant_finding_cite(dest):
    """A finding that names no library row - the shape nine files out of nine had on 2026-12-09."""
    p = os.path.join(dest, "programmes", "demo", "reports", "finding-1-demo", "REPORT.md")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("# a finding that names no row at all\n")
    return "a finding that names no library row"


def plant_conflict(dest):
    """A committed conflict marker, which is a merge that was resolved by saving both sides."""
    p = os.path.join(dest, "CONFLICT.md")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("<<<<<<< HEAD\nours\n=======\ntheirs\n>>>>>>> branch\n")
    gitify(dest)
    return "a committed conflict marker"


def plant_secret(dest):
    """A credential shape in a tracked file: AWS's own documented example key, which is not a credential.

    The key is assembled from fragments rather than written out. Written out, it puts a credential shape in a
    tracked file, and secret-scan refuses the tree - correctly, which it did to this file at 19:07 on
    2026-12-07. The other way out is an allow rule in scripts/secret_scan_allow.txt, and that is the wrong one:
    it teaches the scanner to skip a shape that is a real finding everywhere else. The planted file is written
    into a staged copy at run time, so the shape exists only there.
    """
    p = os.path.join(dest, "leak.py")
    key = "AKIA" + "IOSFODNN7" + "EXAMPLE"
    with open(p, "w", encoding="utf-8") as fh:
        fh.write('aws_key = "%s"\n' % key)
    gitify(dest)
    return "a credential shape in a tracked file"


QUEUE_HEAD = ("| id | step | lane | out | state | claimed_by | since | register |\n"
              "| --- | --- | --- | --- | --- | --- | --- | --- |\n")


def stage_queue(dest, handover=False):
    """One programme with a two-step queue: the head claimed inside the bar, the second step open.

    The control is a queue being worked in order, which is the state the gates must pass. Every refusal case plants
    one defect into this tree, so a red on the control cannot be mistaken for the planted defect. `handover` adds the
    run-end record a lane leaves behind when it hands the head to the next agent, which is the control for
    `queue-handover`: without it that gate would have nothing to read and its case would prove nothing.
    """
    adir = os.path.join(dest, "programmes", "demo", "attempts")
    os.makedirs(adir, exist_ok=True)
    os.makedirs(os.path.join(dest, "_knowledge"), exist_ok=True)
    since = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()
    with open(os.path.join(dest, "programmes", "demo", "QUEUE.md"), "w", encoding="utf-8") as fh:
        fh.write("# QUEUE - demo\n\n" + QUEUE_HEAD
                 + "| Q-demo-01 | 1. the first step | lane-a | programmes/demo/RECON.md | claimed | agent-a | %s |  |\n"
                   % since
                 + "| Q-demo-02 | 2. the second step | lane-b | programmes/demo/ENDPOINTS.md | open |  |  |  |\n")
    with open(os.path.join(adir, "first.md"), "w", encoding="utf-8") as fh:
        fh.write("queue: Q-demo-01\nowner: agent-a\ndate: 2026-12-09\n\n# the attempt on the head step\n")
    if handover:
        qp = os.path.join(dest, "programmes", "demo", "QUEUE.md")
        text = open(qp, encoding="utf-8").read()
        with open(qp, "w", encoding="utf-8") as fh:
            fh.write(text.replace("| claimed | agent-a |", "| claimed | agent-b |", 1))
        rd = os.path.join(dest, "programmes", "demo", "runs")
        os.makedirs(rd, exist_ok=True)
        with open(os.path.join(rd, "2026-12-09T2000Z-agent-a.md"), "w", encoding="utf-8") as fh:
            fh.write("agent: agent-a\nqueue: Q-demo-01\nstate: handed-over\n"
                     "produced: programmes/demo/attempts/first.md\nqueue_open: 2\nhands_to: agent-b\n\n"
                     "# run end - agent-a handed the head to agent-b\n")
    with open(os.path.join(dest, "_knowledge", "RUNS.md"), "w", encoding="utf-8") as fh:
        fh.write("<!-- run-register:begin -->\n\n| Programme | Attempt |\n| --- | --- |\n"
                 "| `demo` | `programmes/demo/attempts/first.md` |\n\n<!-- run-register:end -->\n")


FILLED_ATTEMPT = """map_row: S1
primitive: ANON-1
queue: Q-demo-01
date: 2026-12-09

# Attempt: demo

**What is being attempted.** Whether the catalogue answers without a session.

**Primitive, checked.** ANON-1, the anonymous read row.

**Transport, named.** Three `curl` GETs from an anonymous session with no cookie jar and a plain `Accept: application/json` header, 1.6 s apart.

**Result.** All three answered 200 with reference data.

**What this does not establish.** The routes behind the signature.

**Counts.** 3 GETs, 3 x 200, no account.

**Verdict.** Negative: the anonymous routes answered 200 with reference data, and every session-shaped route was
refused 403 at the edge from this client.
"""

TEMPLATE_VERDICT = "Negative or positive, in one sentence, with the reason."


ATTEMPT_QUEUE = ("# QUEUE - demo\n\n| id | step | lane | out | state | claimed_by | since | register |\n"
                 "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
                 "| Q-demo-01 | 1. first step | lane-a | out | open |  |  |  |\n"
                 "| Q-demo-02 | 2. second step | lane-b | out | claimed | agent-b | 2026-12-09T20:00:00+00:00 |  |\n")


def stage_attempt_step(dest):
    """A programme whose second step is claimed by the lane that will run it, and the head still open."""
    d = os.path.join(dest, "programmes", "demo")
    os.makedirs(os.path.join(d, "attempts"), exist_ok=True)
    lib = os.path.join(dest, "_knowledge", "classes")
    os.makedirs(lib, exist_ok=True)
    with open(os.path.join(lib, "PRIMITIVES.md"), "w", encoding="utf-8") as fh:
        fh.write("# primitives\n\n| id | shape |\n| --- | --- |\n| C7 | a row |\n")
    with open(os.path.join(d, "QUEUE.md"), "w", encoding="utf-8") as fh:
        fh.write(ATTEMPT_QUEUE)
    with open(os.path.join(d, "SYSTEM-MAP.md"), "w", encoding="utf-8") as fh:
        fh.write("# map\n\n| id | host |\n| --- | --- |\n| S1 | demo.example |\n")
    with open(os.path.join(d, "LIFECYCLE.md"), "w", encoding="utf-8") as fh:
        fh.write("# demo - lifecycle\n\n| # | Class or attempt | Status | Evidence | What would close it | Owner |\n"
                 "| --- | --- | --- | --- | --- | --- |\n")


def _clear_attempts(dest):
    d = os.path.join(dest, "programmes", "demo", "attempts")
    for name in os.listdir(d):
        os.remove(os.path.join(d, name))


def plant_attempt_transport_shape(dest):
    """A closed verdict whose transport names a client and a context but not what the request carried."""
    stage_attempt_complete(dest)
    p = os.path.join(dest, "programmes", "demo", "attempts", "a.md")
    text = open(p, encoding="utf-8").read()
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text.replace("Three `curl` GETs from an anonymous session with no cookie jar and a plain "
                              "`Accept: application/json` header, 1.6 s apart.",
                              "Three `curl` GETs from an anonymous session, paced, one host, no scanner."))


def plant_attempt_unmeasured(dest):
    """A complete-looking attempt whose verdict says nothing was measured."""
    stage_attempt_complete(dest)
    p = os.path.join(dest, "programmes", "demo", "attempts", "a.md")
    text = open(p, encoding="utf-8").read()
    head, _sep, _tail = text.partition("**Verdict.**")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(head + "**Verdict.** Not yet measured.\n")


def plant_attempt_map_ambiguous(dest):
    """A second surface row naming the same asset, so the map no longer says which row the attempt sits in."""
    p = os.path.join(dest, "programmes", "demo", "SYSTEM-MAP.md")
    text = open(p, encoding="utf-8").read()
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text + "| S2 | demo.example/api |\n")


def plant_attempt_step_claimed(dest):
    """The step the attempt names taken out of the attempt's own hands."""
    _clear_attempts(dest)
    p = os.path.join(dest, "programmes", "demo", "QUEUE.md")
    text = open(p, encoding="utf-8").read()
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text.replace("| claimed | agent-b |", "| open |  |"))
    return "a non-head step claimed by nobody the attempt names"


def plant_attempt_step_finished(dest):
    """The step the attempt names already finished."""
    _clear_attempts(dest)
    p = os.path.join(dest, "programmes", "demo", "QUEUE.md")
    text = open(p, encoding="utf-8").read()
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text.replace("| claimed | agent-b |", "| done | agent-b |"))
    return "an attempt on a step that is already done"


def stage_attempt_complete(dest):
    """One attempt that is finished: every section carries its own words and the verdict is stated."""
    d = os.path.join(dest, "programmes", "demo", "attempts")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "a.md"), "w", encoding="utf-8") as fh:
        fh.write(FILLED_ATTEMPT)


def plant_attempt_verdict(dest):
    """The verdict left as the generator's own sentence: a file that reads finished and says nothing."""
    p = os.path.join(dest, "programmes", "demo", "attempts", "a.md")
    text = open(p, encoding="utf-8").read()
    with open(p, "w", encoding="utf-8") as fh:
        head, _sep, _tail = text.partition("**Verdict.**")
        fh.write(head + "**Verdict.** " + TEMPLATE_VERDICT + "\n")


def plant_attempt_transport(dest):
    """A closed verdict whose Transport section says nothing about what was sent from where."""
    p = os.path.join(dest, "programmes", "demo", "attempts", "a.md")
    text = open(p, encoding="utf-8").read()
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text.replace("Three `curl` GETs from an anonymous session with no cookie jar and a plain "
                              "`Accept: application/json` header, 1.6 s apart.",
                              "The requests, their count, the user agent, and what the programme's rules allow."))


def plant_attempt_section(dest):
    """A measurement section emptied: the heading stays, the measurement goes."""
    p = os.path.join(dest, "programmes", "demo", "attempts", "a.md")
    text = open(p, encoding="utf-8").read()
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text.replace("All three answered 200 with reference data.", ""))


def plant_queue_order_absent(dest):
    """An attempt citing a step no queue in the estate carries."""
    p = os.path.join(dest, "programmes", "demo", "attempts", "absent.md")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("queue: Q-demo-99\nowner: agent-b\ndate: 2026-12-09\n\n# an attempt on a step that does not exist\n")
    return "an attempt citing a step no queue carries"


def plant_queue_order(dest):
    """A second attempt that takes the second step while the first is still open: the queue skipped, by an agent."""
    p = os.path.join(dest, "programmes", "demo", "attempts", "second.md")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("queue: Q-demo-02\nowner: agent-b\ndate: 2026-12-09\n\n# an attempt on a step that is not the head\n")
    return "an attempt that runs the second step while the first is still open"


def stage_push_base(dest):
    """A repository whose branch is one commit ahead of its remote: the fast-forward the gate must pass.

    The remote is a bare repository beside the staged tree, named by the staged clone's `origin`, so the gate reads a
    real ref with `ls-remote` and the planted case can move that ref from outside.
    """
    bare = dest.rstrip("/") + "-remote.git"

    def sh(*args):
        p = subprocess.run(list(args), capture_output=True, text=True)
        if p.returncode != 0:
            raise SystemExit("selftest: push-base stage failed: %s" % ((p.stderr or p.stdout).strip()[-200:]))

    sh("git", "init", "--bare", "-q", bare)
    sh("git", "init", "-q", dest)
    # The branch this checkout would push to is the ref the gate judges, so the fixture's own branch has to be the
    # branch the remote carries. `git init` names it from init.defaultBranch, which is `master` on the machine that
    # found this: the stage then pushed main and the gate looked for refs/heads/master, read nothing, and reported
    # NOT-MEASURED on both runs. A fixture that depends on a git config is not a fixture.
    sh("git", "-C", dest, "symbolic-ref", "HEAD", "refs/heads/main")
    for key, val in (("user.email", "selftest@example.invalid"), ("user.name", "selftest")):
        sh("git", "-C", dest, "config", key, val)
    with open(os.path.join(dest, "seed.txt"), "w", encoding="utf-8") as fh:
        fh.write("the base the remote carries\n")
    sh("git", "-C", dest, "add", "-A")
    sh("git", "-C", dest, "commit", "-qm", "the base")
    sh("git", "-C", dest, "remote", "add", "origin", bare)
    sh("git", "-C", dest, "push", "-q", "origin", "HEAD:refs/heads/main")
    sh("git", "-C", bare, "symbolic-ref", "HEAD", "refs/heads/main")
    with open(os.path.join(dest, "local.txt"), "w", encoding="utf-8") as fh:
        fh.write("local work on top of the base\n")
    sh("git", "-C", dest, "add", "-A")
    sh("git", "-C", dest, "commit", "-qm", "local work")


def plant_push_base(dest):
    """The remote moves one commit while the local base stays where it was: the shape three commits went missing in."""
    bare = dest.rstrip("/") + "-remote.git"
    other = tempfile.mkdtemp(prefix="selftest-push-base-other-")
    def sh(*args):
        p = subprocess.run(list(args), capture_output=True, text=True)
        if p.returncode != 0:
            raise SystemExit("selftest: push-base plant failed: %s" % ((p.stderr or p.stdout).strip()[-200:]))
    sh("git", "clone", "-q", bare, other)
    sh("git", "-C", other, "checkout", "-q", "-B", "main", "origin/main")
    for key, val in (("user.email", "other@example.invalid"), ("user.name", "other")):
        sh("git", "-C", other, "config", key, val)
    with open(os.path.join(other, "theirs.txt"), "w", encoding="utf-8") as fh:
        fh.write("the remote moved after the base was read\n")
    sh("git", "-C", other, "add", "-A")
    sh("git", "-C", other, "commit", "-qm", "the remote moved")
    sh("git", "-C", other, "push", "-q", "origin", "HEAD:refs/heads/main")
    # The lane's clone has fetched: the tip is in its object store, so the refusal can name the base and the tip.
    sh("git", "-C", dest, "fetch", "-q", "origin")
    return "a remote that moved one commit past the local base"


def plant_queue_handover(dest):
    """The run-end record changed to name nobody, with the queue still open: the lane ended and the estate stopped."""
    p = os.path.join(dest, "programmes", "demo", "runs", "2026-12-09T2000Z-agent-a.md")
    text = open(p, encoding="utf-8").read()
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text.replace("hands_to: agent-b", "hands_to: none", 1).replace("state: handed-over",
                                                                              "state: ended-open", 1))
    return "a run-end record that hands the queue to nobody"


def plant_queue_claim(dest):
    """The head's claim moved two days back: held by an agent that stopped, past the six-hour bar."""
    p = os.path.join(dest, "programmes", "demo", "QUEUE.md")
    text = open(p, encoding="utf-8").read()
    old = text.split("| claimed | agent-a | ")[1].split(" |")[0]
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text.replace("| claimed | agent-a | %s |" % old, "| claimed | agent-a | 2026-12-07T09:00:00+00:00 |", 1))
    return "a claim two days old, past the six-hour bar"


def plant_run_register(dest):
    """An attempt file the register was never regenerated to carry: a lane reads the register, not the folder."""
    base = os.path.join(dest, "programmes")
    for slug in sorted(os.listdir(base)):
        adir = os.path.join(base, slug, "attempts")
        if os.path.isdir(adir) and os.listdir(adir):
            p = os.path.join(adir, "seeded-register-case.md")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write("date: 2026-12-07\nmap_row: D10\nprimitive: 7\nasset: seeded.example\n"
                         "class: authorization\n\n# a seeded attempt the register does not carry\n")
            return "an attempt file the register was not regenerated to carry"
    raise SystemExit("selftest: no staged attempts directory to seed")


def stage_bind(dest):
    """Two programmes with their own maps, and one attempt correctly bound in the first.

    The row id that the planted case cites exists - in the other programme's map. That is the failure we hit
    twice on 2026-12-07: a bare id resolving to the wrong file, which reads as a missing row and gets routed to
    a map owner who has the row. A case that only planted an id no map holds would pass while that bug lived.
    """
    for slug, rows in (("alpha", ("D10", "D11")), ("beta", ("G5",))):
        d = os.path.join(dest, "programmes", slug)
        os.makedirs(os.path.join(d, "attempts"), exist_ok=True)
        with open(os.path.join(d, "SYSTEM-MAP.md"), "w", encoding="utf-8") as fh:
            fh.write("| Row | What |\n| --- | --- |\n")
            for row in rows:
                fh.write(f"| {row} | {slug} row {row} |\n")
    with open(os.path.join(dest, "programmes", "alpha", "attempts", "bound.md"), "w", encoding="utf-8") as fh:
        fh.write("map_row: D10\nprimitive: C1\n\nan attempt bound to a row its own map holds\n")


def plant_bind_foreign_row(dest):
    """An attempt in one programme citing a row id that only another programme's map holds."""
    p = os.path.join(dest, "programmes", "alpha", "attempts", "foreign-row.md")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("map_row: G5\nprimitive: C1\n\na row id borrowed from another programme's map\n")
    return "an attempt citing a row id that only another programme's map holds"


def stage_measure(dest):
    """One attempt whose header the counter can read, so the control run is green on a record and not on an empty
    directory. An empty stage would pass because there was nothing to misread, which is the shape of a proof that
    proves nothing.
    """
    d = os.path.join(dest, "programmes", "alpha", "attempts")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "a1.md"), "w", encoding="utf-8") as fh:
        fh.write("date: 2026-12-08\nmap_row: D10\nprimitive: C1\nverdict: holds\nlead: yes\nminutes: 30\n\n"
                 "# an attempt the counter can read\n")


def plant_abs_root(dest):
    """A generated LEDGER.json stamped with an absolute root, which is a ledger from somewhere else.

    The ledger used to record the --repo string it was built with, so `--repo .` and `--repo /abs/path` produced
    different bytes for the same tree and every programme read as stale under an absolute path. A derived file
    is a pure function of its inputs; a path spelling is not an input. This case holds that line: a ledger whose
    record_root is not the fixed label the generator writes is a file the generator did not produce.
    """
    for prog in sorted(os.listdir(os.path.join(dest, "programmes"))):
        p = os.path.join(dest, "programmes", prog, "LEDGER.json")
        if not os.path.isfile(p):
            continue
        s = open(p, encoding="utf-8").read()
        s = s.replace('"record_root": "."', '"record_root": "/somewhere/else"', 1)
        open(p, "w", encoding="utf-8").write(s)
        return f"a generated LEDGER.json stamped with a foreign root ({prog})"
    raise SystemExit("selftest: attempt-gate stage held no LEDGER.json to stamp")


def plant_sha_cite(dest):
    """A patch note that cites a commit and never says which repository the commit lives in."""
    p = os.path.join(dest, "_shared", "patches", "zz-seeded.md")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("# seeded\n\n**From:** the selftest, 2026-12-07\n\nlanded at `deadbeefcafe`\n")
    return "a patch note that cites a hash and names no repository"


def plant_lane_register_join(dest):
    """Seed a lane file that calls an item live on a date earlier than the register that closes it."""
    base = os.path.join(dest, "programmes")
    slug = next(s for s in sorted(os.listdir(base)) if os.path.isdir(os.path.join(base, s, "lanes")))
    lanes = os.path.join(base, slug, "lanes")
    with open(os.path.join(lanes, "99-seeded-claim.md"), "w", encoding="utf-8") as fh:
        fh.write("| K5 | the point-share family is still open as of 2026-12-06 |\n")
    with open(os.path.join(base, slug, "SYSTEM-MAP.md"), "w", encoding="utf-8") as fh:
        fh.write("| K5 | points spent twice by racing redemption | closed 2026-12-07 |\n")
    return "a lane line calling K5 open on 2026-12-06 where the register closes it on 2026-12-07"


def plant_knowledge_join(dest):
    """Seed KNOWLEDGE status claims that the rows they cite contradict.

    The control run is clean, so every claim of the chosen status matches its row; renaming that status
    across the claims makes each of them disagree. The status names are read from LIFECYCLE's own
    vocabulary table rather than hardcoded, so a vocabulary change cannot quietly turn this into a plant
    that seeds nothing and a case that passes on an empty defect.
    """
    base = os.path.join(dest, "programmes")
    slug = next(s for s in sorted(os.listdir(base))
                if os.path.isfile(os.path.join(base, s, "KNOWLEDGE.md"))
                and os.path.isfile(os.path.join(base, s, "LIFECYCLE.md")))
    know_p = os.path.join(base, slug, "KNOWLEDGE.md")
    names, inside = [], False
    for line in open(os.path.join(base, slug, "LIFECYCLE.md"), encoding="utf-8").read().splitlines():
        if line.startswith("## "):
            inside = line.startswith("## 1. Status vocabulary")
            continue
        if inside and line.startswith("| "):
            name = line.split("|")[1].strip()
            if name and name != "Status" and not name.startswith("---"):
                names.append(name)
    text = open(know_p, encoding="utf-8").read()
    counts = sorted(((text.count(n), n) for n in names), reverse=True)
    if not counts or counts[0][0] == 0:
        return ""
    claimed = counts[0][1]
    other = next((n for n in names if n != claimed), None)
    if other is None:
        return ""
    open(know_p, "w", encoding="utf-8").write(text.replace(claimed, other))
    return f"KNOWLEDGE claims {other} where the row it cites says {claimed}"


def first_map(root):
    """The estate's map of record, chosen by name rather than by slug: SYSTEM-MAP.md wherever it exists, and a
    plain MAP.md only when no programme has one. Naming a programme here would go red when programmes come and go."""
    base = os.path.join(root, "programmes")
    for name in ("SYSTEM-MAP.md", "MAP.md"):
        for slug in sorted(os.listdir(base)):
            rel = f"programmes/{slug}/{name}"
            if os.path.isfile(os.path.join(root, rel)):
                return rel
    raise SystemExit("selftest: no programme carries a map to stage")


def plant_map_ids(dest):
    """A body line citing an id that no row defines - the shape that produced a false `map_missing`, and the one
    a careful reader cannot catch because the sentence reads perfectly well without the row behind it."""
    base = os.path.join(dest, "programmes")
    for name in ("SYSTEM-MAP.md", "MAP.md"):
        for slug in sorted(os.listdir(base)):
            p = os.path.join(base, slug, name)
            if os.path.isfile(p):
                with open(p, "a", encoding="utf-8") as fh:
                    fh.write("\nthe seeded sentence cites G99, which no row of this map defines.\n")
                return "a map line citing an id no row defines (G99)"
    return ""


def plant_agent_table(dest):
    """A row naming an agent the registry does not carry - the shape that let seven rows name dead ids while the
    table read green, because nothing ran this check on a commit."""
    p = os.path.join(dest, "_shared", "AGENT-TASKS.md")
    text = open(p, encoding="utf-8").read()
    m = re.search(r"`(agent-[0-9A-Z]{26})`", text)
    if not m:
        return ""
    fake = "agent-01M9ZZZZZZZZZZZZZZZZZZZZZ"
    open(p, "w", encoding="utf-8").write(text.replace(m.group(1), fake, 1))
    return "a lane row naming an agent the registry does not carry"


def _agent_table_row(dest, want_state="open"):
    """The first open row of the staged table as a list of cells, so a plant can change one column of one row."""
    p = os.path.join(dest, "_shared", "AGENT-TASKS.md")
    lines = open(p, encoding="utf-8").read().split("\n")
    for i, line in enumerate(lines):
        if not line.startswith("| AT-"):
            continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) >= 11 and c[8] == want_state:
            return p, lines, i, c
    return p, lines, -1, []


def plant_agent_table_no_row(dest):
    """An agent the roster names with no row in the table - the silence the table exists to end."""
    p = os.path.join(dest, "_shared", "AGENT-ROSTER.md")
    text = open(p, encoding="utf-8").read()
    # 26 characters after `agent-`: the gate's id pattern is `agent-[0-9A-Z]{26}`, and a plant one character
    # short is a row the roster reader skips, which reads as a case that proved nothing rather than as a plant.
    stray = "agent-01M9" + "Z" * 22
    assert len(stray) == 32, stray
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if line.startswith("| `agent-"):
            lines.insert(i + 1, "| `%s` | a lane nobody wrote a row for | recurring every 60 minutes | no |" % stray)
            open(p, "w", encoding="utf-8").write("\n".join(lines))
            return "an agent on the roster with no row in the table"
    return ""


def plant_agent_table_empty_alarm(dest):
    """A row whose alarm cell is empty: not a dash, not n/a - nothing at all."""
    p, lines, i, c = _agent_table_row(dest)
    if i < 0:
        return ""
    c[6] = ""
    lines[i] = "| " + " | ".join(c) + " |"
    open(p, "w", encoding="utf-8").write("\n".join(lines))
    return "a row whose alarm cell is empty"


def plant_agent_table_no_benchmark(dest):
    """A row with no benchmark: the lane is on the table and nothing measures what it produced."""
    p, lines, i, c = _agent_table_row(dest)
    if i < 0:
        return ""
    c[5] = ""
    lines[i] = "| " + " | ".join(c) + " |"
    open(p, "w", encoding="utf-8").write("\n".join(lines))
    return "a row with no benchmark"


def plant_agent_table_selftest(dest):
    """A gate whose refusal is gone - the shape a selftest exists to notice and can stop noticing itself."""
    p = os.path.join(dest, "scripts", "agent-table.py")
    if not os.path.exists(p):
        return ""
    text = open(p, encoding="utf-8").read()
    needle = "                    refusals.append((rid, msg))"
    if needle not in text:
        return ""
    open(p, "w", encoding="utf-8").write(
        text.replace(needle, "                    pass  # planted: the refusal this selftest asserts is gone", 1))
    return "an empty brings-back cell that no longer refuses"


def build_state_now_memory(mem, estate, real_root):
    """A memory repository the freshness gate can judge, or (None, why not).

    The state file and the check that judges it both live in this repo now: STATE-NOW.md at the root and
    scripts/state-now-check.py. So the case builds the estate fixture itself - a state file stamped now with one
    lane line per lane the estate's table names, a decisions file whose lines are dated, and the checker beside
    them at scripts/. Built from the estate's own lane list rather than a list written here, so a row added to the
    table does not make this case go red for the wrong reason.
    """
    source = os.path.join(real_root, "scripts", "state-now-check.py")
    if not os.path.isfile(source):
        return None, "scripts/state-now-check.py is not in this repo at %s, so the check cannot be run here" % os.path.dirname(source)
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "state_now_gate", os.path.join(real_root, "scripts", "state-now-gate.py"))
    gate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gate)
    lanes, why = gate.lane_list(estate)
    if lanes is None:
        return None, why
    names = [line.split("\t")[0] for line in lanes.strip().split("\n") if line.strip()]
    os.makedirs(os.path.join(estate, "scripts"), exist_ok=True)
    shutil.copy(source, os.path.join(estate, "scripts", "state-now-check.py"))
    stamp = datetime.datetime.now(datetime.timezone.utc).astimezone().replace(microsecond=0).isoformat()
    body = ["# STATE-NOW", "", "updated: %s first" % stamp, "",
            "## Lanes running, and who owns each", "A fixture line for the case, not a lane report.", "",
            "## Lane freshness"]
    for name in names:
        body.append("- %s | %s | scripts/fixture.py" % (name, stamp))
    body += ["", "## Decisions waiting on him", "None in a fixture.", "",
             "## The last three decisions taken", "None in a fixture.", "",
             "## Files that matter most right now", "This one.", "",
             "## Stale, or not known here", "Nothing."]
    with open(os.path.join(estate, "STATE-NOW.md"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(body) + "\n")
    with open(os.path.join(estate, "DECISIONS.md"), "w", encoding="utf-8") as handle:
        handle.write("# DECISIONS\n\n2026-12-08 - a fixture line, dated because every line here must be.\n")
    # One rule reads the commit that carried the state file, so the fixture is a repository with that commit in it.
    # Without this the case would cover the stamp rule by skipping it, which is not coverage.
    # The commit has to be older than the file's own stamp, or the control run reds on a clock race: the stamp is
    # truncated to the second and the commit lands a moment later, so a build that straddles a second boundary reads
    # "STATE-NOW.md is stamped ... older than the newest commit touching programmes/". Seen twice on 2026-12-09, both
    # times with the machine under load; 0 of 12 runs idle. Pinned five minutes back the fixture cannot flake, and a
    # stamp planted two hours behind it (state-now-stamp) is still behind it, so that case still refuses.
    committed = (datetime.datetime.now(datetime.timezone.utc).astimezone()
                 - datetime.timedelta(minutes=5)).replace(microsecond=0).isoformat()
    pinned = dict(os.environ, GIT_AUTHOR_DATE=committed, GIT_COMMITTER_DATE=committed)
    for args in (["init", "-q"], ["add", "-A"],
                 ["-c", "user.email=fixture@example.invalid", "-c", "user.name=fixture",
                  "commit", "-q", "-m", "fixture"]):
        subprocess.run(["git", "-C", estate] + args, capture_output=True, text=True, env=pinned)
    return estate, ""


def plant_state_now(dest):
    """One lane's freshness line thirty days old - the hole the debts lane measured: the file's stamp is fresh
    because the keeper rewrote it, while one lane has not moved all month."""
    path = os.path.join(dest, "STATE-NOW.md")
    try:
        text = open(path, encoding="utf-8").read()
    except OSError:
        return ""
    m = re.search(r"^- (.+?) \| (\S+) \| ", text, re.MULTILINE)
    if not m:
        return ""
    old = (datetime.datetime.now(datetime.timezone.utc).astimezone()
           - datetime.timedelta(days=30)).replace(microsecond=0).isoformat()
    text = text[:m.start(2)] + old + text[m.end(2):]
    open(path, "w", encoding="utf-8").write(text)
    return "the lane %r dated thirty days back in a file stamped now" % m.group(1).strip()


def plant_state_now_stamp(dest):
    """The stamp left behind while the content moved: on 2026-12-08 this file was rewritten at 19:45 with the stamp
    still reading 18:49, so a fresh file read an hour stale."""
    path = os.path.join(dest, "STATE-NOW.md")
    try:
        text = open(path, encoding="utf-8").read()
    except OSError:
        return ""
    m = re.search(r"^updated: (\S+) ", text, re.MULTILINE)
    if not m:
        return ""
    behind = (datetime.datetime.now(datetime.timezone.utc).astimezone()
              - datetime.timedelta(hours=2)).replace(microsecond=0).isoformat()
    open(path, "w", encoding="utf-8").write(text[:m.start(1)] + behind + text[m.end(1):])
    return "the stamp left two hours behind the commit that carries the file"


def plant_state_now_coverage(dest):
    """A lane the estate names with no line in the file - the hole that let five lanes go unnamed while the gate
    read green, because a lane the file does not mention cannot be judged stale."""
    path = os.path.join(dest, "STATE-NOW.md")
    try:
        text = open(path, encoding="utf-8").read()
    except OSError:
        return ""
    lines = text.splitlines(keepends=True)
    found = [i for i, line in enumerate(lines) if re.match(r"^- .+? \| \S+ \| ", line)]
    if not found:
        return ""
    dropped = lines[found[-1]].split("|")[0].strip()[2:].strip()
    del lines[found[-1]]
    open(path, "w", encoding="utf-8").write("".join(lines))
    return "the lane %r has no line in a file that names the rest" % dropped


def plant_bounty_cadence(dest):
    """A live row for a programme nothing has committed: a full working day with no bounty work, which is the
    finding rule 66 exists to print.

    The folder is created here rather than flipped from another row's state, because the gate skips a row whose
    programme folder is not on disk - a skipped row is not a finding, so that plant would seed nothing and the case
    would pass on an empty defect.
    """
    slug = "zz-seeded-live"
    folder = os.path.join(dest, "programmes", slug)
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "STATE.md"), "w", encoding="utf-8") as fh:
        fh.write("# a seeded programme whose folder carries no commit\n")
    p = os.path.join(dest, "programmes", "_INDEX.md")
    lines = open(p, encoding="utf-8").read().splitlines()
    header, insert_at, template, found = None, None, None, None
    for i, line in enumerate(lines):
        s = line.strip()
        if not s.startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if header is None:
            if any(c.lower() == "entry" for c in cells) and any(c.lower() == "state" for c in cells):
                header = {c.lower(): n for n, c in enumerate(cells)}
            continue
        if all(set(c) <= set("-: ") for c in cells) or len(cells) != len(header):
            continue
        insert_at, template, found = i, cells, header
    if insert_at is None or template is None or found is None:
        raise RuntimeError("no Entry/State table in the index to add a seeded row to")
    row = list(template)
    row[found["entry"]] = f"`{slug}` (seeded)"
    row[found["state"]] = "live"
    lines.insert(insert_at + 1, "|" + "|".join(row) + "|")
    open(p, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    return f"a live row for `{slug}`, whose folder carries no commit since the working day began"


def stage_operating_rules(dest):
    """The rules file and one lane brief that names it: the control run has to pass before the plant means anything."""
    d = os.path.join(dest, "_shared")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "OPERATING-RULES.md"), "w", encoding="utf-8") as fh:
        fh.write("# Operating rules\n\ntwo paths to the end, and nothing opened that will not be closed\n")
    b = os.path.join(dest, "programmes", "demo")
    os.makedirs(b, exist_ok=True)
    with open(os.path.join(b, "LANE-BRIEF.md"), "w", encoding="utf-8") as fh:
        fh.write("# demo\n\n**The rules this lane works under:** `_shared/OPERATING-RULES.md`.\n")


def plant_operating_rules(dest):
    """A lane brief built without the reference - the shape a brief from an older generator has."""
    p = os.path.join(dest, "programmes", "demo", "LANE-BRIEF.md")
    s = open(p, encoding="utf-8").read().replace(
        "**The rules this lane works under:** `_shared/OPERATING-RULES.md`.\n", "")
    open(p, "w", encoding="utf-8").write(s)
    return "a lane brief that does not name the operating rules"


def stage_target_analysis(dest):
    """A programme that has started work and a complete analysis file: the control run has to pass before the plant."""
    d = os.path.join(dest, "programmes", "demo")
    os.makedirs(os.path.join(d, "attempts"), exist_ok=True)
    with open(os.path.join(d, "attempts", "001.md"), "w", encoding="utf-8") as fh:
        fh.write("# attempt 001\n\none request, one note\n")
    with open(os.path.join(d, "TARGET-ANALYSIS.md"), "w", encoding="utf-8") as fh:
        fh.write("# demo - target analysis\n")
        for h in ("## Structure", "## Data flow", "## Objects and identities", "## Classes the target supports",
                  "## Advanced techniques"):
            fh.write("\n%s\n\nread from the target's own pages\n" % h)
        fh.write("\n## Duplicate check\n\n- 2026-12-09 - sample shape - searched the corpus, 0 rows, proceed.\n")
        fh.write("\n## Attack plan\n\n- the band the policy pays most for, first\n")
        for h in ("## Hidden endpoints", "## Assets", "## Fuzzing", "## Data layer", "## OSINT", "## The join"):
            fh.write("\n%s\n\nArtifact: the list this phase produces, with the source that produced it.\n" % h)


def plant_target_analysis(dest):
    """The analysis file taken away: a lane that started testing and never wrote the map."""
    os.remove(os.path.join(dest, "programmes", "demo", "TARGET-ANALYSIS.md"))
    return "a programme with an attempt file and no analysis file"


def stage_daily_file(dest):
    """The day's file with one cited decision: the control, before the plant takes it away."""
    d = os.path.join(dest, "_shared", "DAILY")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "2026-12-09.md"), "w", encoding="utf-8") as fh:
        fh.write("# 2026-12-09\n\n## Decisions\n\n- `9557cb2e5` - a decision, with the commit it came from and the "
                 "reason for it.\n")


def plant_daily_file(dest):
    """The day's file deleted: the shape of a day whose decisions nobody wrote down."""
    os.remove(os.path.join(dest, "_shared", "DAILY", "2026-12-09.md"))
    return "a day whose decisions file is absent"


def stage_programme_files(dest):
    """One programme carrying all three files: the control run has to pass before the plant means anything.

    The stage carries whatever the harness copied of `programmes/`, and the real debt list is not part of it, so
    every staged directory that owes a file is named in a stage-local allow file first - except `demo`, which
    carries all three. The plant then takes `demo`'s SCOPE.md away, and it is the only directory that owes a file
    without the debt being named: the refusal the plant is meant to produce.
    """
    base = os.path.join(dest, "programmes")
    os.makedirs(base, exist_ok=True)
    lines = ["# stage-local debt: every staged directory except demo, so the plant is the only refusal"]
    for slug in sorted(os.listdir(base)):
        d = os.path.join(base, slug)
        if not os.path.isdir(d) or slug == "demo":
            continue
        missing = [f for f in ("SCOPE.md", "EXCLUSIONS.md", "LIFECYCLE.md")
                   if not os.path.isfile(os.path.join(d, f))]
        if missing:
            lines.append(slug + " " + " ".join(missing))
    scripts = os.path.join(dest, "scripts")
    os.makedirs(scripts, exist_ok=True)
    with open(os.path.join(scripts, "programme_files_allow.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    d = os.path.join(base, "demo")
    os.makedirs(d, exist_ok=True)
    for name in ("SCOPE.md", "EXCLUSIONS.md", "LIFECYCLE.md"):
        with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
            fh.write("# %s\n\nthe programme's own %s\n" % (name, name.split(".")[0].lower()))


def stage_lifecycle_rows(dest):
    """One programme, one attempt, one LIFECYCLE row that names it.

    The row is the whole control: a gate that refused every attempt would pass a stage with no row at all, so the
    clean run has to carry the row and the plant is the second attempt that has none.
    """
    d = os.path.join(dest, "programmes", "demo")
    os.makedirs(os.path.join(d, "attempts"), exist_ok=True)
    with open(os.path.join(d, "attempts", "a.md"), "w", encoding="utf-8") as fh:
        fh.write("map_row: S1\nprimitive: C1\n\nan attempt whose row exists\n")
    with open(os.path.join(d, "LIFECYCLE.md"), "w", encoding="utf-8") as fh:
        fh.write("# demo - lifecycle\n\n| # | Class or attempt | Status | Evidence |\n| --- | --- | --- | --- |\n"
                 "| 1 | the first question | CLOSED 2026-12-09 | `attempts/a.md`: measured |\n")


def stage_bind_library(dest):
    """One programme citing a real C row, with the class library that resolves it."""
    d = os.path.join(dest, "programmes", "demo")
    os.makedirs(os.path.join(d, "attempts"), exist_ok=True)
    with open(os.path.join(d, "SYSTEM-MAP.md"), "w", encoding="utf-8") as fh:
        fh.write("# map\n\n| id | host |\n| --- | --- |\n| S1 | demo.example |\n")
    with open(os.path.join(d, "attempts", "a.md"), "w", encoding="utf-8") as fh:
        fh.write("map_row: S1\nprimitive: C7\n\nan attempt bound to a class row\n")
    lib = os.path.join(dest, "_knowledge", "classes")
    os.makedirs(lib, exist_ok=True)
    with open(os.path.join(lib, "PRIMITIVES.md"), "w", encoding="utf-8") as fh:
        fh.write("# primitives\n\n| id | shape |\n| --- | --- |\n| C7 | a row the library holds |\n")


def plant_bind_library(dest):
    """The class library deleted: every C-id used to bind against nothing."""
    import shutil
    shutil.rmtree(os.path.join(dest, "_knowledge", "classes"))
    return "a citation with the class library absent"


def stage_programme_records(dest):
    """One programme with a pinned scope object and the record that makes a ledger possible."""
    d = os.path.join(dest, "programmes", "demo")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "scope.json"), "w", encoding="utf-8") as fh:
        fh.write('{"programme": "demo", "assets": [{"name": "demo.example"}]}\n')
    with open(os.path.join(d, "STATE.md"), "w", encoding="utf-8") as fh:
        fh.write("# STATE.md - demo\n\n`tier: recon-only`\n\nthe programme's own record\n")
    with open(os.path.join(d, "LEDGER.json"), "w", encoding="utf-8") as fh:
        fh.write('{"programme": "demo", "assets": []}\n')


def plant_programme_records(dest):
    """The record taken away: a scope nothing compiles a ledger from."""
    os.remove(os.path.join(dest, "programmes", "demo", "STATE.md"))
    return "a programme with a pinned scope and no STATE.md"


def plant_lifecycle_rows(dest):
    """A second attempt with no row: the shape of a verdict nothing can find."""
    with open(os.path.join(dest, "programmes", "demo", "attempts", "b.md"), "w", encoding="utf-8") as fh:
        fh.write("map_row: S1\nprimitive: C1\n\nan attempt whose row does not exist\n")
    return "an attempt its programme's LIFECYCLE.md does not name"


def plant_programme_files(dest):
    """SCOPE.md taken away: the shape of a programme row whose scope line has no file behind it."""
    os.remove(os.path.join(dest, "programmes", "demo", "SCOPE.md"))
    return "a programme directory with no SCOPE.md"


def stage_knowledge_measure(dest):
    """A class file carrying one cited capture, and a scoreboard dated today that states the same count.

    Built rather than copied: the real MEASURE.md's date is the thing the gate judges, so a stage holding it
    would go red the day the measurement legitimately aged - a control run red proves nothing about the gate.
    """
    d = os.path.join(dest, "_knowledge", "classes", "knowledge")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "SAMPLE.md"), "w", encoding="utf-8") as fh:
        fh.write("# a class file carrying one measurement\n\n"
                 "| ID | Row | Tested against |\n| --- | --- | --- |\n"
                 "| S1 | one row | (2026-12-09-a-capture.md) |\n")
    with open(os.path.join(d, "MEASURE.md"), "w", encoding="utf-8") as fh:
        fh.write("# the measure\n\n## The scoreboard, %s\n\n"
                 "| Class | File | Measurements | Section-1 cells | Reach-table cells | Anchors |\n"
                 "| --- | --- | --- | --- | --- | --- |\n"
                 "| sample | `SAMPLE.md` | 1 | 1 of 1 | none | 0 |\n\n"
                 "**Total: 1 measurement, 1 of 1 section-1 cells and 0 of 0 reach-table cells filled, and 0 anchors "
                 "across the one file.**\n" % datetime.date.today().isoformat())


def stage_knowledge_class_axis(dest, root):
    """The axis as the input, and the twelve class files written empty, then filled by the gate's own --write.

    Built rather than copied for the reason the measure stage is: a class file copied from the estate carries
    whatever a lane last left in it, and a control that reads that goes red for a defect the case did not plant.
    The stems come from the gate's own CLAIMS, so a class file added there cannot leave this stage behind.
    """
    import importlib.util
    spec = importlib.util.spec_from_file_location("knowledge_class_axis",
                                                  os.path.join(root, "scripts", "knowledge-class-axis.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    base = os.path.join(dest, "_knowledge", "classes", "knowledge")
    os.makedirs(base, exist_ok=True)
    for stem in sorted(mod.CLAIMS):
        with open(os.path.join(base, stem), "w", encoding="utf-8") as fh:
            fh.write("# %s\n\nOne class, and the sections a lane reads before its first request.\n" % stem[:-3])
    subprocess.run([sys.executable, os.path.join(root, "scripts", "knowledge-class-axis.py"),
                    "--repo", dest, "--write"], capture_output=True, text=True)


def plant_knowledge_class_axis(dest):
    """A block that lost one row: the shape a lane's edit leaves when it rewrites a section by hand."""
    p = os.path.join(dest, "_knowledge", "classes", "knowledge", "IDOR-ADMIN.md")
    text = open(p, encoding="utf-8").read()
    line = next((l for l in text.splitlines() if l.startswith("- `C")), None)
    if line is None:
        raise RuntimeError("the staged block carries no row to take away")
    open(p, "w", encoding="utf-8").write(text.replace(line + "\n", "", 1))
    return "a class file whose generated class-axis block lost one row"


def plant_knowledge_serve_json(dest):
    """A --json document a consumer cannot read: the summary carries a NaN.

    Until 2026-12-15 this case planted an undefined name in the tool's `--json` line, so the seeded run died with a
    NameError - a traceback, not a refusal - and the case counted it as one. That made the case whose subject is a
    crash making `--json` useless into a case certified by a crash. The tool now validates its own document and
    refuses in its own words, and the plant is a document that is well-formed Python and invalid JSON, which is the
    shape a consumer written anywhere but Python actually chokes on.
    """
    p = os.path.join(dest, "scripts", "knowledge-serve.py")
    text = open(p, encoding="utf-8").read()
    anchor = "    if not a.json:\n        print(line)\n"
    if anchor not in text:
        raise RuntimeError("the staged knowledge-serve.py no longer prints its line before the document, so the NaN "
                           "cannot be planted and the case would prove nothing")
    text = text.replace(anchor, '    summary["rows"] = float("nan")  # a number no other language\'s JSON can read\n'
                       + anchor, 1)
    open(p, "w", encoding="utf-8").write(text)
    return "a --json document carrying a NaN, which is Python's JSON and not JSON's"


def prove_json_mode(name, base_out, text_rc, text_out):
    """The control run of a machine-readable mode parses, and says what the text mode says on the same tree.

    Both runs are made on the unplanted stage, before the defect goes in: a mode proved against the planted tree
    would be proved against a tree where the text mode is broken too, and the comparison would say nothing.
    """
    try:
        parsed = json.loads(base_out)
    except ValueError:
        last = (base_out.strip().splitlines() or [""])[-1]
        return False, "the control's output is not one JSON object: %s" % last[:160]
    field = MUST_PARSE_JSON[name]
    if not isinstance(parsed, dict) or field not in parsed:
        return False, "the control's JSON carries no `%s` field" % field
    text_line = (text_out.strip().splitlines() or [""])[0]
    # A gate that refuses the estate for its own red refuses in both modes; the control has already held them equal,
    # and what is left to prove here is that the machine-readable line is the text line.
    if text_rc != 0 and name not in CONTROL_MAY_REFUSE:
        return False, "the text mode exits %d on the tree the JSON mode read as 0" % text_rc
    if parsed[field] != text_line:
        return False, "the JSON line and the text line differ: %r vs %r" % (str(parsed[field])[:90], text_line[:90])
    return True, ""


def plant_knowledge_measure_total(dest):
    """The scoreboard's total line stating one measurement more than its own rows hold."""
    p = os.path.join(dest, "_knowledge", "classes", "knowledge", "MEASURE.md")
    s = open(p, encoding="utf-8").read().replace("**Total: 1 measurement,", "**Total: 2 measurements,")
    open(p, "w", encoding="utf-8").write(s)
    return "a total line stating one measurement more than the rows above it hold"


def stage_knowledge_sign(dest):
    """One class file, one row, and the row's outcome in the column it belongs in: the control run."""
    d = os.path.join(dest, "_knowledge", "classes", "knowledge")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "DEMO.md"), "w", encoding="utf-8") as fh:
        fh.write("# a class file with one measured row\n\n"
                 "| ID | Primitive | Class | Precondition it needs | Shape, where the source gives one | Provenance "
                 "| Source | Tested against | Result |\n"
                 "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
                 "| DEMO-1 | A route answers without a credential | authz / hidden route | a host with more routes than "
                 "its storefront calls | The route taken from the bundle, sent with no cookie | D | a run record | "
                 "demo, 2026-12-15: measured negative - three surfaces refused with `403` | Nothing proved: three "
                 "`403`s and a control, so the row closes on this host |\n")


def plant_knowledge_sign(dest):
    """The same row with its Result still asserting the primitive holds: the defect the gate exists for."""
    p = os.path.join(dest, "_knowledge", "classes", "knowledge", "DEMO.md")
    s = open(p, encoding="utf-8").read().replace(
        "Nothing proved: three `403`s and a control, so the row closes on this host",
        "The primitive held on this host")
    open(p, "w", encoding="utf-8").write(s)
    return "a row whose evidence is a negative and whose Result still asserts the primitive holds"


def plant_knowledge_measure(dest):
    """The scoreboard stating one measurement more than the cells hold, which is the shape a lane's edit leaves."""
    p = os.path.join(dest, "_knowledge", "classes", "knowledge", "MEASURE.md")
    s = open(p, encoding="utf-8").read().replace("`SAMPLE.md` | 1 |", "`SAMPLE.md` | 2 |")
    open(p, "w", encoding="utf-8").write(s)
    return "a scoreboard row stating one measurement more than the cells hold"


def plant_knowledge_measure_section1(dest):
    """A row whose section-1 fraction the cells no longer hold: one filled cell written as none."""
    p = os.path.join(dest, "_knowledge", "classes", "knowledge", "MEASURE.md")
    s = open(p, encoding="utf-8").read().replace("| 1 of 1 |", "| 0 of 1 |", 1)
    open(p, "w", encoding="utf-8").write(s)
    return "a section-1 fraction the cells no longer hold"


def plant_knowledge_measure_anchors(dest):
    """A row whose anchor count the file no longer holds: a number typed rather than counted."""
    p = os.path.join(dest, "_knowledge", "classes", "knowledge", "MEASURE.md")
    s = open(p, encoding="utf-8").read().replace("| none | 0 |", "| none | 3 |", 1)
    open(p, "w", encoding="utf-8").write(s)
    return "an anchor count the file no longer holds"


def plant_measure(dest):
    """A verdict the counter cannot read. `hold` is one keystroke from `holds`, and the record then counts the
    attempt as still open: the number of resolved chains reads lower than the lane's own record, and nothing in
    the output says why.
    """
    p = os.path.join(dest, "programmes", "alpha", "attempts", "a1.md")
    text = open(p, encoding="utf-8").read()
    if "verdict: holds" not in text:
        raise RuntimeError("the attempt this case edits carries no readable verdict")
    open(p, "w", encoding="utf-8").write(text.replace("verdict: holds", "verdict: hold", 1))
    return "a verdict the counter cannot read (`hold` for `holds`), counted as an attempt still open"


def plant_knowledge_sync(dest):
    """The library moved and the mirror did not: one line added to the primary copy the mirror holds, so the check
    has a drift to name.

    The change is made on the primary side on purpose. A change made in the mirror instead is a fork, which the
    same sync refuses one branch earlier, and a case that proved the fork branch would leave the drift line - the
    one this gate exists to print - unproven. The mirror's `.sync-state.json` still records the bytes the last sync
    left, which is what makes this a mirror that lags rather than one somebody edited.
    """
    p = os.path.join(dest, "_knowledge", "CONTRACT.md")
    lines = open(p, encoding="utf-8").read().splitlines(keepends=True)
    lines.insert(1, "A seeded line the mirror does not carry, so the drift is one line and the file is named.\n")
    open(p, "w", encoding="utf-8").write("".join(lines))
    return "a library file reworded in the primary and never synced to the mirror"
def plant_knowledge_sync_coverage(dest):
    """A record file the record does not row: one row taken out of `_knowledge/SYNC.md`.

    The rule the check states is coverage - every record file has a row - and the drift case beside this one proves
    the arithmetic of a row, not the coverage. A file added to the library after the last comparison is what this
    looked like on 2026-12-15: `EXTERNAL-ADOPTED.md` and `TARGET-INVENTORY-2026-12-12.md` were in the tree and in no
    row, so the record answered for 18 of the 20 files it claims.
    """
    p = os.path.join(dest, "_knowledge", "SYNC.md")
    lines = open(p, encoding="utf-8").read().splitlines(keepends=True)
    kept = [l for l in lines if not l.startswith("| CONTRACT.md |")]
    if len(kept) == len(lines):
        raise RuntimeError("SYNC.md rows no CONTRACT.md, so there is no row to take out")
    open(p, "w", encoding="utf-8").write("".join(kept))
    return "a record file the record does not row"


def stage_harness_scope(dest):
    """A links file declaring a third-party link, and a state in which that link ran under a named scope.

    The gate dates a state against the tree it is read in: the recorded head must be this commit or the one it sits
    on, and the run must not be older than the newest commit touching scripts/ or the links file. So the fixture is
    a repository and its state is written after the commit it names - otherwise the case proves the staleness rule
    rather than the rule it is for.
    """
    shared = os.path.join(dest, "_shared")
    os.makedirs(shared, exist_ok=True)
    with open(os.path.join(shared, "harness-links.json"), "w", encoding="utf-8") as fh:
        json.dump({"links": [{"id": "fetch", "third_party": True, "title": "Fetch"},
                             {"id": "data", "third_party": False, "title": "Data"}]}, fh, indent=1)
        fh.write("\n")
    state = {"links": [{"id": "fetch", "verdict": "pass"}, {"id": "data", "verdict": "pass"}],
             "named_links": True, "scope": "fixture", "head": "", "finished": ""}
    path = os.path.join(shared, "HARNESS-STATE.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=1)
        fh.write("\n")
    for cmd in (["init", "-q"], ["add", "-A"],
                ["-c", "user.email=fixture@example.invalid", "-c", "user.name=fixture", "commit", "-qm", "fixture"]):
        subprocess.run(["git", "-C", dest] + cmd, check=True, capture_output=True, text=True)
    head = subprocess.run(["git", "-C", dest, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    state["head"] = head
    state["finished"] = datetime.datetime.now(datetime.timezone.utc).astimezone().replace(microsecond=0).isoformat()
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=1)
        fh.write("\n")


def plant_harness_scope(dest):
    """A run that reached the third-party link and named no links - the 2026-12-08 default run's shape.

    The link is declared and its verdict is `pass`, so the run did contact a third-party host; what is missing is
    the run naming the links it ran and the scope it worked under, which is the only thing that made that run
    somebody's decision rather than a default.
    """
    path = os.path.join(dest, "_shared", "HARNESS-STATE.json")
    state = json.load(open(path, encoding="utf-8"))
    state["named_links"] = False
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=1)
        fh.write("\n")
    return "a run that reached the third-party link and named no links"


# The corpus case's finding, written twice: the wording its candidate and its submitted record share, and the
# wording the plant restates it in. The two describe one defect and share no token.
CORPUS_WHAT = ("the export handler lets a low-privilege author read invoices belonging to another tenant",
               "cross-tenant invoice exposure through the reporting download route")


def stage_corpus(dest):
    """One candidate, and a submitted record holding the same finding in the same words.

    A copy of the estate's own corpus cannot be the stage: the rig scores the guard against whatever candidates are
    in the tree, so its result would move with other lanes' work. The other row is a different finding on another
    site, so it is in the record without backing the candidate - the rig's own distinction between a candidate with
    a prior record and one without.
    """
    shutil.rmtree(os.path.join(dest, "programmes"), ignore_errors=True)
    folder = os.path.join(dest, "programmes", "demo", "findings", "alpha")
    os.makedirs(folder, exist_ok=True)
    os.makedirs(os.path.join(dest, "submissions"), exist_ok=True)
    with open(os.path.join(folder, "CANDIDATE.md"), "w", encoding="utf-8") as fh:
        fh.write("# CANDIDATE - alpha\n\n| id | asset | class | what | evidence | lane |\n"
                 "| --- | --- | --- | --- | --- | --- |\n"
                 "| A1 | alpha.example.org | authorization | %s | report.md | lane-a |\n" % CORPUS_WHAT[0])
    with open(os.path.join(dest, "submissions", "_SUBMITTED.md"), "w", encoding="utf-8") as fh:
        fh.write("| # | asset | class | what | evidence | file |\n| --- | --- | --- | --- | --- | --- |\n"
                 "| S-001 | other.example.net | xss | the search page reflects a query parameter unescaped | report.md | report.md |\n"
                 "| S-002 | alpha.example.org | authorization | %s | report.md | report.md |\n" % CORPUS_WHAT[0])


def plant_corpus_guard(dest):
    """The same finding restated in words the guard cannot match: a duplicate it must not clear.

    This is the shape of the seven misses the 2026-12-08 run found - a record row and a candidate describing one
    defect and sharing no token, with the guard answering CLEAR. The rig's true answer for the candidate is
    duplicate because its site is already in the submitted record, so the rig has to report a miss and exit 1
    rather than score the corpus a pass.
    """
    path = os.path.join(dest, "submissions", "_SUBMITTED.md")
    text = open(path, encoding="utf-8").read()
    if CORPUS_WHAT[0] not in text:
        raise RuntimeError("the corpus stage carries no submitted row to reword - the case cannot be seeded")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text.replace(CORPUS_WHAT[0], CORPUS_WHAT[1], 1))
    return "the same finding restated in a record row that shares no token with it"
def canon(obj):
    """The same canonical form `_ingest/check.py` hashes, so the fixture's hashes are the real ones."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def set_case_rc(dest, rc):
    with open(os.path.join(dest, "_shared", "case-rc.txt"), "w", encoding="utf-8") as fh:
        fh.write(rc + "\n")


def run_case_chain(dest):
    """Run the fixture's one-link chain in the staged copy and return the runner's own exit code."""
    p = subprocess.run([sys.executable, os.path.join(dest, "scripts", "harness-run.py"), "--repo", dest,
                        "--links", "_shared/case-links.json", "--only", "seeded-link", "--run-id", "seeded"],
                       cwd=dest, capture_output=True, text=True)
    return p.returncode


def stage_harness_run(dest):
    """A one-link chain whose only variable is the link's exit code.

    The link writes its declared artifact and then exits with whatever code `_shared/case-rc.txt` holds, so the
    control run produces its result and the plant differs from it in the exit code alone - not in an artifact
    that was never written, which the runner refuses for a different reason (EMPTY).
    """
    shared = os.path.join(dest, "_shared")
    os.makedirs(shared, exist_ok=True)
    with open(os.path.join(shared, "case-link.py"), "w", encoding="utf-8") as fh:
        fh.write("import pathlib, sys\n"
                 "pathlib.Path('_shared/case-artifact.txt').write_text('the seeded link produced this\\n')\n"
                 "sys.exit(int(pathlib.Path('_shared/case-rc.txt').read_text().strip()))\n")
    with open(os.path.join(shared, "case-links.json"), "w", encoding="utf-8") as fh:
        json.dump({"links": [{"id": "seeded-link", "argv": ["python3", "_shared/case-link.py"],
                              "artifacts": ["_shared/case-artifact.txt"],
                              "why": "the one-link chain the selftest writes itself"}]}, fh)
    set_case_rc(dest, "0")
    rc = run_case_chain(dest)
    if rc != 0:
        raise RuntimeError("the seeded chain's control run exited %s, so the case cannot judge the gate" % rc)


def plant_harness_run(dest):
    """A link that exits 1 having written its artifact: FAIL and a stopped chain, never a PASS."""
    set_case_rc(dest, "1")
    rc = run_case_chain(dest)
    path = os.path.join(dest, "_shared", "HARNESS-STATE.json")
    try:
        state = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise RuntimeError("the seeded run wrote no readable state (%s), so nothing refused the link" % type(exc).__name__)
    row = (state.get("links") or [{}])[0]
    if rc == 0 or state.get("verdict") == "PASS" or row.get("verdict") == "PASS" or row.get("rc") != 1:
        raise RuntimeError("the runner did not refuse a link that exited 1: chain exit %s, state verdict %r, "
                           "link verdict %r, link rc %r" % (rc, state.get("verdict"), row.get("verdict"), row.get("rc")))
    return ("a link that exits 1 after writing its artifact: the runner exited %s and recorded %s at exit %s, and "
            "the gate that reads that state refuses" % (rc, row.get("verdict"), row.get("rc")))


def stage_harness_map(dest, root):
    """A four-file estate, and the map generated from it.

    The map reads every script in `scripts/`, every workflow, every tracked document (`git ls-files '*.md'`), the
    loop's own gate list and this selftest's record - so the fixture is the smallest tree that reaches all three
    states it knows: a script a gate runs, a script a document tells a person to run, and a script nothing runs.
    The map is written by the real `--write` rather than copied, because the control has to be a map that is
    current; a map that is stale on its own control would refuse the plant for the wrong reason.
    """
    os.makedirs(os.path.join(dest, "scripts"), exist_ok=True)
    os.makedirs(os.path.join(dest, "_shared"), exist_ok=True)
    os.makedirs(os.path.join(dest, ".github", "workflows"), exist_ok=True)
    with open(os.path.join(dest, "scripts", "gate-loop.py"), "w", encoding="utf-8") as fh:
        fh.write('GATES = [("seeded-gate", ["python", "scripts/seeded-gate.py", "--repo", "."], True,\n'
                 '          "the fixture gate, so the map has a gate list to read")]\n\n\n'
                 'def proof_map(root):\n'
                 '    """The map asks the loop for its proof rule, so the fixture carries it: a tree with no\n'
                 '    selftest has nothing proven, and the map must say so rather than crash."""\n'
                 '    return {}, "", [], 0\n')
    with open(os.path.join(dest, "scripts", "seeded-gate.py"), "w", encoding="utf-8") as fh:
        fh.write("import sys\n\nsys.exit(0)\n")
    with open(os.path.join(dest, "scripts", "byhand.py"), "w", encoding="utf-8") as fh:
        fh.write("import sys\n\nprint('run by a person, under GUIDE.md')\nsys.exit(0)\n")
    with open(os.path.join(dest, "GUIDE.md"), "w", encoding="utf-8") as fh:
        fh.write("# A guide\n\nTo check this fixture: `python3 scripts/byhand.py --repo .`\n\n"
                 "To run the fixture's gate list: `python3 scripts/gate-loop.py --repo .`\n")
    with open(os.path.join(dest, ".github", "workflows", "loop.yml"), "w", encoding="utf-8") as fh:
        fh.write("name: seeded\non: [push]\njobs:\n  gates:\n    runs-on: ubuntu-latest\n"
                 "    steps:\n      - run: python3 scripts/seeded-gate.py --repo .\n")
    gitify(dest)
    p = subprocess.run([sys.executable, os.path.join(root, "scripts", "harness-map.py"), "--repo", dest, "--write"],
                       cwd=dest, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError("the map could not be written over the fixture: %s"
                           % ((p.stdout or "") + (p.stderr or "")).strip().splitlines()[-1:])


def plant_harness_map(dest):
    """A script nothing invokes, with the map regenerated over it.

    Regenerated on purpose: a map left behind by the plant would refuse the new script as *staleness*, and the
    rule this case is about - a script no gate, workflow, import or document reaches - would never be reached.
    """
    with open(os.path.join(dest, "scripts", "lonely.py"), "w", encoding="utf-8") as fh:
        fh.write("import sys\n\nprint('nothing invokes this, nobody is told to run it, no reason is recorded')\n"
                 "sys.exit(0)\n")
    # The generator is the real one beside this file; only its --repo points at the fixture.
    p = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "harness-map.py"),
                        "--repo", dest, "--write"], cwd=dest, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError("the map could not be regenerated over the planted script")
    return ("a script nothing invokes, with the map regenerated over it so the refusal is the orphan rule and "
            "not a stale map")


def build_ingest_fixture(dest):
    """A two-record snapshot fetched now, hashed the way `_ingest/check.py` hashes it.

    Fetched now rather than at a fixed time, because the control run has to be fresh on whatever day the case
    runs: a fixture with a written-in timestamp would go STALE by itself and turn the control red, which reads
    as a gate that refuses everything.
    """
    cairo = datetime.timezone(datetime.timedelta(hours=2))
    now = datetime.datetime.now(cairo).isoformat()
    os.makedirs(os.path.join(dest, "x"), exist_ok=True)
    rows = []
    for rid, val in (("a", 1), ("b", 2)):
        data = {"v": val}
        rows.append({"source_id": "t:seeded", "url": "u", "fetched_at": now, "record_id": rid,
                     "data": data, "content_hash": "sha256:" + hashlib.sha256(canon(data).encode("utf-8")).hexdigest()})
    with open(os.path.join(dest, "x", "1.jsonl"), "w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(canon(row) + "\n")
    with open(os.path.join(dest, "sources.json"), "w", encoding="utf-8") as fh:
        json.dump({"sources": [{"source_id": "t:seeded", "pattern": "x/*.jsonl", "cadence_hours": 24,
                                "status": "live"}]}, fh)


def plant_ingest(dest):
    """A snapshot 48 hours old against a 24-hour cadence, with its hashes left intact.

    The hashes are deliberately not touched: a case that broke them would be refused as HASH-MISMATCH, and the
    rule this one is about - a snapshot past its cadence must not read as current - would never be reached.
    """
    path = os.path.join(dest, "x", "1.jsonl")
    cairo = datetime.timezone(datetime.timedelta(hours=2))
    old = (datetime.datetime.now(cairo) - datetime.timedelta(hours=48)).isoformat()
    rows = [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]
    for row in rows:
        row["fetched_at"] = old
    with open(path, "w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(canon(row) + "\n")
    return "a snapshot 48 hours old against a 24-hour cadence, hashes intact, so the refusal is the cadence"


def plant_snapshot_shrink(dest):
    """A newer snapshot holding one row where the last held two, hashed the way the register hashes.

    The fixture is a single snapshot, so the control run has nothing to compare and passes; the refusal this case
    is about is the comparison itself, and a two-file fixture would make the control red for the wrong reason.
    """
    cairo = datetime.timezone(datetime.timedelta(hours=2))
    now = datetime.datetime.now(cairo).isoformat()
    data = {"v": 1}
    row = {"source_id": "t:seeded", "url": "u", "fetched_at": now, "record_id": "a", "data": data,
           "content_hash": "sha256:" + hashlib.sha256(canon(data).encode("utf-8")).hexdigest()}
    with open(os.path.join(dest, "x", "2.jsonl"), "w", encoding="utf-8") as fh:
        fh.write(canon(row) + "\n")
    return "a newer snapshot holding 1 row where the last held 2, so the platform's list reads as a failed fetch"


def agent_table_paths(root):
    """The files `_shared/AGENT-TASKS.md` measures, as paths the stage can copy."""
    import glob as _glob
    try:
        text = open(os.path.join(root, "_shared", "AGENT-TASKS.md"), encoding="utf-8").read()
    except OSError:
        return []
    out = []
    for pat in sorted(set(re.findall(r"(?:glob|path)=([^ ,)|]+)", text))):
        for hit in _glob.glob(os.path.join(root, pat), recursive=True):
            if os.path.isfile(hit):
                out.append(os.path.relpath(hit, root))
            elif os.path.isdir(hit):
                for f in _glob.glob(os.path.join(hit, "**", "*"), recursive=True):
                    if os.path.isfile(f):
                        out.append(os.path.relpath(f, root))
    return sorted(set(out))


def stage_agent_alarms(dest):
    """Every row's `last` cell reads now, so the control run has nothing to alarm on.

    The table reads a row's last move from git where the tree is a repository and from the cell where it is not.
    A stage is not a repository, so the cell is what the gate judges, and a cell left at the real tree's value is
    an alarm the control did not plant.
    """
    p = os.path.join(dest, "_shared", "AGENT-TASKS.md")
    text = open(p, encoding="utf-8").read()
    now = datetime.datetime.now().astimezone().replace(microsecond=0).isoformat()
    out = []
    for line in text.split("\n"):
        if line.startswith("| AT-"):
            cells = line.split("|")
            if len(cells) > 9:
                cells[8] = " " + now + " "
            line = "|".join(cells)
        out.append(line)
    open(p, "w", encoding="utf-8").write("\n".join(out))
    fresh_roster(dest)


def fresh_roster(dest):
    """A roster read now, listing only the agents the staged table binds.

    The estate's roster is over its alarm age and carries agents the table has no row for; a control that inherited
    either would be measuring the estate rather than the case's own defect.
    """
    p = os.path.join(dest, "_shared", "AGENT-TASKS.md")
    # The roster carries the hour it was read from the scheduler, and the gate alarms when that read is a day old.
    # The estate's copy is over the bar tonight - a true alarm about a stale read - so the control writes the hour a
    # fresh read would write. Without this the case measures the estate's roster age instead of its own defect.
    r = os.path.join(dest, "_shared", "AGENT-ROSTER.md")
    text = open(r, encoding="utf-8").read()
    fresh = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).strftime("%Y-%m-%dT%H:%M:%SZ")
    text = re.sub(r"(Read from the task scheduler at )\S+\.", r"\g<1>" + fresh + ".", text, count=1)
    # A fresh roster also lists the agents the scheduler keeps alive with no lane row, and that is a second true alarm
    # on the estate (four of them tonight). The stage's table is what the stage's roster has to describe: a row for an
    # agent the staged table does not bind would be the fixture contradicting itself, not a defect of the gate.
    bound = set(re.findall(r"agent-[A-Z0-9]{26}", open(p, encoding="utf-8").read()))
    kept = []
    for line in text.split("\n"):
        m = re.match(r"\| `(agent-[A-Z0-9]{26})` \|", line)
        if m and m.group(1) not in bound:
            continue
        kept.append(line)
    open(r, "w", encoding="utf-8").write("\n".join(kept))


@clean_case("agent-table")
@clean_case("agent-table-no-row")
@clean_case("agent-table-empty-alarm")
@clean_case("agent-table-no-benchmark")
def clean_agent_table(dest, root):
    fresh_roster(dest)
    # The stage's roster was just read now, so every parked row's check date has to be that day: a row stamped with
    # the real roster's older date would be refused for not having been re-checked against the roster it now has.
    import datetime as _dt
    today = _dt.datetime.now().strftime("%Y-%m-%d")
    q = os.path.join(dest, "_shared", "AGENT-TASKS.md")
    text = open(q, encoding="utf-8").read()
    text = re.sub(r"checked against the roster \d{4}-\d{2}-\d{2}", "checked against the roster %s" % today, text)
    open(q, "w", encoding="utf-8").write(text)


def plant_agent_alarms(dest):
    """One lane's last move pushed thirty days back: it has missed far more than one beat, so the gate must say so
    by name and exit non-zero.

    Both dates are moved, because the table reads whichever it can: the row's own `last` cell, and the commit that
    last touched the files its benchmark names. A plant that moved only one of them would pass or fail depending on
    whether that row's files happened to be in the stage, which is a case that proves the fixture rather than the
    gate. The inverse - a table inside every alarm window printing no alarm - is the control run, asserted in
    CONTROL_LINES rather than assumed from an exit code."""
    p = os.path.join(dest, "_shared", "AGENT-TASKS.md")
    text = open(p, encoding="utf-8").read()
    then = (datetime.datetime.now().astimezone() - datetime.timedelta(days=30)).replace(microsecond=0)
    # The lane to stop is the first the table still measures: AT-02 was the case's lane until the estate retired its
    # benchmark and marked the row dormant, and a dormant row is one the gate deliberately does not alarm on, so a
    # plant on it would prove nothing. The id is read out of the row the plant actually moved, and the case holds the
    # refusal to that id rather than to a literal that goes stale the next time a lane is retired.
    out, done, stopped = [], False, ""
    for line in text.split("\n"):
        if line.startswith("| AT-") and not done and "dormant" not in line:
            cells = line.split("|")
            if len(cells) > 9:
                cells[8] = " " + then.isoformat() + " "
                stopped = cells[1].strip()
                line = "|".join(cells)
                done = True
        out.append(line)
    PLANTED["agent-alarms"] = stopped
    if not done:
        return ""
    open(p, "w", encoding="utf-8").write("\n".join(out))
    if os.path.isdir(os.path.join(dest, ".git")):
        # The commit is amended rather than added to: a new commit would date the file it touches and leave every
        # other file at now, and the table dates a row by the newest commit on the path its benchmark names - so a
        # second commit would plant a stop in one file and a move in the rest. Amending dates the tree it judges.
        subprocess.run(["git", "-C", dest, "add", "-A"], check=True)
        env = dict(os.environ, GIT_AUTHOR_DATE=then.isoformat(), GIT_COMMITTER_DATE=then.isoformat())
        subprocess.run(["git", "-C", dest, "-c", "user.email=selftest@local.invalid",
                        "-c", "user.name=selftest", "commit", "-q", "--amend", "--no-edit", "--date", then.isoformat()],
                       check=True, env=env)
    return "a lane whose last move is thirty days old, far past its own alarm"


def stage_dupe_gate(dest):
    """One report folder with a duplicate check beside it, and one submitted row pointing at that report."""
    folder = os.path.join(dest, "programmes", "demo", "findings", "demo-finding")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "report.md"), "w", encoding="utf-8") as f:
        f.write("# Demo finding\n\nA report a duplicate check has to stand beside.\n")
    with open(os.path.join(folder, "dupecheck.md"), "w", encoding="utf-8") as f:
        f.write("# Duplicate check\n\n"
                "Public sources read: the programme's disclosed reports and the public advisories list.\n"
                "No duplicate found in the disclosed reports.\n"
                "Our own record: grepped this repository and `_SUBMITTED.md`, no match.\n")
    sub = os.path.join(dest, "submissions")
    os.makedirs(sub, exist_ok=True)
    with open(os.path.join(sub, "_SUBMITTED.md"), "w", encoding="utf-8") as f:
        f.write("# Submitted\n\n| id | programme | status | verdict | date | file | note | programme |\n"
                "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
                "| S-001 | demo | filed | filed | 2026-12-01 | programmes/demo/findings/demo-finding/report.md | "
                "filed 2026-12-01 | demo |\n")


def plant_dupe_gate(dest):
    """The check beside the report removed: a report that cannot be filed from this repo without one, so the gate
    must name the folder and exit non-zero. The inverse - a report with a check answering both columns - is the
    control run, asserted in CONTROL_LINES."""
    path = os.path.join(dest, "programmes", "demo", "findings", "demo-finding", "dupecheck.md")
    if not os.path.isfile(path):
        return ""
    os.unlink(path)
    return "a report folder with no duplicate check beside it"


def plant_handover(dest):
    """Empty the handover section and leave the markers: the section is there, his words are not."""
    p = os.path.join(dest, "_shared", "NEXT.md")
    s = open(p, encoding="utf-8").read()
    head, rest = s.split("<!-- HANDOVER:START -->", 1)
    _mid, tail = rest.split("<!-- HANDOVER:END -->", 1)
    s = head + "<!-- HANDOVER:START -->\n\n(nothing yet)\n\n<!-- HANDOVER:END -->" + tail
    open(p, "w", encoding="utf-8").write(s)
    return "a handover section with the markers present and no quote of his"


def plant_rulings_rows(dest):
    """A rule added with no row in the rulings file, which is the drift the gate exists for."""
    p = os.path.join(dest, "_shared", "OWNER-RULES.md")
    with open(p, "a", encoding="utf-8") as fh:
        fh.write("\n**99. A seeded rule that carries no row in the rulings file.**\n")
    return "a rule heading with no row in `_shared/HIS-RULINGS.md`"


def plant_self_claims_manifest(dest):
    """A manifest whose recorded hash is not the hash of the file beside it."""
    d = os.path.join(dest, "claims-fixture")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "NOTE.md"), "w", encoding="utf-8") as fh:
        fh.write("a note the manifest claims to have hashed\n")
    with open(os.path.join(d, "MANIFEST.sha256"), "w", encoding="utf-8") as fh:
        fh.write("0" * 64 + "  NOTE.md\n")
    return "a manifest recording a hash that is not the file's"


def plant_self_claims_red(dest):
    """The Red segment stripped back to a bare none, beside an advisory failure and a not-measured gate.

    `_shared/GATE-STATE.md` is the loop's own state: written on every run and never committed, because a committed
    copy is a claim about a tree nobody ran. So a clean checkout has none, and this plant used to die on it with
    FileNotFoundError - which took the whole selftest with it, so on any fresh worktree the proof map read empty and
    every gate in the map came back unproven. The plant writes the file it needs when the tree has none.
    """
    p = os.path.join(dest, "_shared", "GATE-STATE.md")
    if not os.path.isfile(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write("# Gate state - written by `scripts/gate-loop.py`, do not edit\n\n"
                     "Last run: never. Verdict: RED. Red: self-claims-repo failed. Counts: 1 of 2 pass.\n\n"
                     "| Gate | Status | Proof | Since | Last passed | Blocking | What it protects |\n"
                     "| --- | --- | --- | --- | --- | --- | --- |\n"
                     "| self-claims-repo | fail | yes | - | - | yes | a seeded blocking failure this plant strips |\n"
                     "| knowledge-sync | not-measured | yes | - | - | yes | a seeded not-measured gate |\n")
    s = open(p, encoding="utf-8").read()
    s2 = re.sub(r"Red: .*?\. ", "Red: none. ", s, count=1, flags=re.S)
    open(p, "w", encoding="utf-8").write(s2)
    return "a Red line reading none beside an advisory failure"


def plant_self_claims_cap(dest):
    """A quoted line count for STATE-NOW.md that is not the file's."""
    p = os.path.join(dest, "STATE-NOW.md")
    with open(p, "a", encoding="utf-8") as fh:
        fh.write("\nA quoted gate line: state-now  CLEAN  ok: STATE-NOW.md 60 lines (cap 60), stamped then.\n")
    return "a quoted line count and cap that the file no longer has"


def plant_self_claims_repo(dest):
    """A repository cited by URL that is on no verified list."""
    p = os.path.join(dest, "STATE-NOW.md")
    with open(p, "a", encoding="utf-8") as fh:
        fh.write("\nThe work is preserved at https://github.com/Tawffik/never-existed-claims-fixture .\n")
    return "a repository cited by URL that nobody resolved"


def plant_knowledge_prose(dest):
    """A citation in a paragraph whose fragment is not in its capture.

    The shape the lint could not see until 2026-12-09: anchors were read only inside Shape cells, so a sentence could
    cite a capture it no longer matched while every gate stayed green. The plant writes a paragraph, never a table,
    and it borrows a real key and a real capture path out of the staged `SOURCES.md` so the only defect in the staged
    tree is the fragment - a made-up key would be refused by L2 and the case would pass on the wrong refusal.
    """
    src = os.path.join(dest, "_knowledge", "sources", "SOURCES.md")
    if not os.path.isfile(src):
        return ""
    key = copy = None
    header = None
    for line in open(src, encoding="utf-8").read().splitlines():
        s = line.strip()
        if not s.startswith("|"):
            header = None
            continue
        c = [x.strip() for x in s.strip("|").split("|")]
        if header is None:
            header = {x.lower(): i for i, x in enumerate(c)}
            continue
        if all(set(x) <= set("-: ") for x in c) or len(c) != len(header):
            continue
        if "key" in header and "local copy" in header:
            k = c[header["key"]].strip("`* ")
            cp = c[header["local copy"]].strip("`* ")
            if (k and re.match(r"^[A-Za-z0-9_.-]+$", k) and cp.startswith("captures/")
                    and os.path.isfile(os.path.join(dest, "_knowledge", "sources", cp))):
                key, copy = k, cp
                break
    if not key:
        return ""
    target = os.path.join(dest, "_knowledge", "classes", "knowledge", "IDOR-ADMIN.md")
    if not os.path.isfile(target):
        target = os.path.join(dest, "_knowledge", "classes", "knowledge", "MEASURE.md")
    if not os.path.isfile(target):
        return ""
    with open(target, "a", encoding="utf-8") as fh:
        fh.write('\nThe split sentence, written as a paragraph rather than a cell: [A: %s "a fragment that is not in '
                 'the capture" %s]\n' % (key, copy))
    return "a citation in a paragraph whose fragment is not in its capture"



def plant_ahead_drift(dest):
    """The page's number changed under the instrument: the check must refuse it rather than print it."""
    path = os.path.join(dest, "_shared", "ahead-case-stale.json")
    json.dump({"mode": "stale"}, open(path, "w", encoding="utf-8"), indent=1)
    return "a page whose headline number disagrees with the instrument"


def plant_ahead_drift_missing(dest):
    """Section 0 with no number line at all: cannot check, which is 3 and not a pass."""
    path = os.path.join(dest, "_shared", "ahead-case-missing.json")
    json.dump({"mode": "missing"}, open(path, "w", encoding="utf-8"), indent=1)
    return "a page with no `**AHEAD = ...**` line to check"


def plant_radar_board(dest):
    """One scope page changes under the board: the board a lane reads no longer matches its inputs."""
    import glob as _glob
    scopes = sorted(_glob.glob(os.path.join(dest, "programmes", "*", "scope.json")))
    if not scopes:
        raise RuntimeError("the stage carries no scope.json, so the board cannot be made stale")
    p = scopes[0]
    data = json.load(open(p, encoding="utf-8"))
    if isinstance(data, dict):
        data["selftest_marker"] = "a scope that changed after the board was written"
    open(p, "w", encoding="utf-8").write(json.dumps(data, indent=1, sort_keys=True))
    return "a scope page that changed after the board was written"


def plant_stage_knowledge(dest):
    """A knowledge file a stage requires is removed: the page that lists the gaps is now stale."""
    p = os.path.join(dest, "_knowledge", "STAGE-KNOWLEDGE.md")
    if not os.path.isfile(p):
        raise RuntimeError("the stage carries no _knowledge/STAGE-KNOWLEDGE.md")
    os.remove(p)
    return "the stage page removed, so the gap list a lane reads is gone"


def plant_dupe_shape_open(dest):
    """The disclosed column flipped to open: a pack that says its own column is unread cannot be ready."""
    path = os.path.join(dest, "_shared", "dupe-shape-open.json")
    s = json.load(open(path, encoding="utf-8"))
    s["dupecheck"] = s["dupecheck"].replace("disclosed list: closed", "disclosed list: open")
    json.dump(s, open(path, "w", encoding="utf-8"), indent=1)
    return "a dupecheck whose disclosed column says open"


def plant_dupe_shape_utc(dest):
    """The two verdict lines removed from a commit inside the window carrying a +00:00 offset."""
    path = os.path.join(dest, "_shared", "dupe-shape-utc.json")
    s = json.load(open(path, encoding="utf-8"))
    s["dupecheck"] = s["dupecheck"].replace("disclosed list: closed\n\n", "").replace("own record: clear\n\n", "")
    json.dump(s, open(path, "w", encoding="utf-8"), indent=1)
    return "a pack committed at 11:00+00:00 inside the window, with no verdict lines"


def plant_committer_gate(dest):
    """The marker stripped from the one web-editor commit written after the rule.

    A commit written through the browser may still land, it just has to say so. Without the line the next reader
    cannot tell it was written by an agent rather than by him, which is the thing this gate exists to prevent.
    """
    path = os.path.join(dest, "_shared", "committer-log-fixture.txt")
    if not os.path.isfile(path):
        return ""
    s = open(path, encoding="utf-8").read()
    if "Agent-written: true" not in s:
        return ""
    open(path, "w", encoding="utf-8").write(s.replace("Agent-written: true", "written by hand"))
    return "a web-editor commit with no marker saying an agent wrote it"


def plant_record_claims(dest):
    """A record that says a gate is suspended when the suspension file does not name it.

    This is the defect the checker exists for: a page a reader trusts instead of the file that owns the fact. The
    gate must name the gate and exit non-zero; the control run, on the tree as it stands, prints 0 refusals.
    """
    path = os.path.join(dest, "_shared", "HIS-WORDS-OPEN.md")
    if not os.path.isfile(path):
        return ""
    s = open(path, encoding="utf-8").read()
    open(path, "w", encoding="utf-8").write(
        s + "\n- This gate is suspended from the push path: `radar-board`.\n")
    return "a record naming a gate the suspension file does not"


PLANT = {"push-base": plant_push_base, "queue-order": plant_queue_order, "queue-claim": plant_queue_claim,
         "queue-handover": plant_queue_handover, "run-register": plant_run_register, "bind": plant_bind_foreign_row, "attempt-gate": plant_abs_root, "rules-index": plant_rules_index, "handover": plant_handover, "rulings-rows": plant_rulings_rows, "self-claims-manifest": plant_self_claims_manifest, "self-claims-red": plant_self_claims_red, "self-claims-cap": plant_self_claims_cap, "self-claims-repo": plant_self_claims_repo, "index-lint": plant_index_lint,
         "sha-cite": plant_sha_cite, "conflict-scan": plant_conflict, "secret-scan": plant_secret,
         "secret-scan-history": plant_secret_history,
         "knowledge-anchors": plant_knowledge, "knowledge-anchors-prose": plant_knowledge_prose,
         "queue-ahead": plant_ahead,
         "claim-knowledge-counts": plant_claim_counts,
         "gate-modes": plant_gate_modes, "gate-capture": plant_gate_capture,
         "knowledge-join": plant_knowledge_join, "lane-register-join": plant_lane_register_join,
         "map-ids": plant_map_ids, "agent-table": plant_agent_table,
         "agent-table-no-row": plant_agent_table_no_row,
         "agent-table-empty-alarm": plant_agent_table_empty_alarm,
         "agent-table-no-benchmark": plant_agent_table_no_benchmark,
         "agent-table-selftest": plant_agent_table_selftest, "state-now": plant_state_now,
         "gen-start-here": plant_gen_start_here,
         "clock-free": plant_clock_free, "one-entry": plant_one_entry,
         "one-entry-token": plant_one_entry_token, "one-entry-pointer": plant_one_entry_pointer,
         "evidence-header": plant_evidence_header, "payload-presence": plant_payload_presence, "state-now-direct": plant_state_now_direct,
         "state-file-guard": plant_state_file_guard, "target-recon": plant_target_recon,
         "bounty-cadence": plant_bounty_cadence, "measure": plant_measure,
         "knowledge-measure": plant_knowledge_measure,
         "knowledge-measure-total": plant_knowledge_measure_total,
         "knowledge-measure-section1": plant_knowledge_measure_section1,
         "knowledge-measure-anchors": plant_knowledge_measure_anchors,
         "knowledge-serve-json": plant_knowledge_serve_json,
         "knowledge-class-axis": plant_knowledge_class_axis,
         "operating-rules": plant_operating_rules,
         "target-analysis": plant_target_analysis, "daily-file": plant_daily_file,
         "programme-files": plant_programme_files, "lifecycle-rows": plant_lifecycle_rows, "programme-records": plant_programme_records, "bind-library-absent": plant_bind_library, "queue-order-absent": plant_queue_order_absent, "attempt-verdict": plant_attempt_verdict, "attempt-section": plant_attempt_section, "attempt-step-claimed": plant_attempt_step_claimed, "attempt-step-finished": plant_attempt_step_finished, "attempt-transport": plant_attempt_transport, "attempt-map-ambiguous": plant_attempt_map_ambiguous, "attempt-unmeasured": plant_attempt_unmeasured, "attempt-transport-shape": plant_attempt_transport_shape,
         "knowledge-sync": plant_knowledge_sync, "knowledge-sync-coverage": plant_knowledge_sync_coverage,
         "knowledge-sign": plant_knowledge_sign,
         "harness-scope": plant_harness_scope, "corpus-guard": plant_corpus_guard,
         "harness-run": plant_harness_run, "harness-map": plant_harness_map, "ingest-fresh": plant_ingest,
         "snapshot-shrink": plant_snapshot_shrink,
         "gen-start-here": plant_gen_start_here, "scope-gate": plant_scope_gate,
         "finding-cite": plant_finding_cite,
         "state-now-coverage": plant_state_now_coverage, "state-now-stamp": plant_state_now_stamp,
         "agent-alarms": plant_agent_alarms, "dupe-gate": plant_dupe_gate,
        "record-claims": plant_record_claims,
        "committer-gate": plant_committer_gate,
        "dupe-shape-open": plant_dupe_shape_open,
        "radar-board": plant_radar_board,
        "stage-knowledge": plant_stage_knowledge,
        "ahead-drift": plant_ahead_drift,
        "ahead-drift-missing": plant_ahead_drift_missing,
        "dupe-shape-utc": plant_dupe_shape_utc}


def main(argv):
    ap = argparse.ArgumentParser(prog="zt_selftest")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--case", action="append", default=[], metavar="NAME",
                    help="run only this seeded case; repeatable. An unknown name is refused with the list, so a "
                         "typo cannot read as a case that passed.")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.repo)
    # Checking one gate meant running the whole suite, which at 58 cases is a full minute of an evening and the
    # reason a single case was checked by running everything at midnight. A harness that cannot run one case is a
    # harness nobody checks one case with.
    selected = list(dict.fromkeys(a.case))
    unknown = [c for c in selected if c not in STAGE]
    if unknown:
        print(f"zt_selftest: no case named {', '.join(unknown)}. The cases are: {', '.join(sorted(STAGE))}")
        return 2
    results, planted, refused = [], 0, 0
    for name, (paths, cmd) in STAGE.items():
        if selected and name not in selected:
            continue
        stamp = None
        if name == "attempt-gate":
            prog = first_programme(root)
            paths = attempt_gate_paths(root, list(paths) + ["programmes/" + prog], prog)
        if name == "radar-board":
            # Every scope page, because the board is built from all of them, and every programme directory, because a
            # programme with no scope page is a row the board names and does not rank. A stage missing either rebuilds
            # a different board and the control would be measuring the stage rather than the gate.
            # The whole programmes tree: the board reads every scope page and every programme directory, and it also
            # reads the index beside them, so a hand-picked subset rebuilds a different board.
            paths = list(paths) + ["programmes"]
        if name == "stage-knowledge":
            # The requirement list names the files each stage must have read, so the stage carries them: without them
            # every requirement reads as a gap and the committed page cannot match.
            spec = importlib.util.spec_from_file_location(
                "stage_knowledge_for_selftest", os.path.join(root, "scripts", "stage-knowledge.py"))
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            need = []
            for _stage, _need, plist in getattr(mod, "REQUIREMENTS", []):
                for rel in plist:
                    if os.path.exists(os.path.join(root, rel)):
                        need.append(rel)
            paths = list(paths) + sorted(set(need))
        if name == "knowledge-join":
            # A programme that carries both tables AND a status claim in KNOWLEDGE.md. first_joinable picked aiven,
            # whose KNOWLEDGE.md holds no claim, so the plant had nothing to contradict: it returned "" and the
            # seeded run passed on an empty defect - a case that proved nothing and said so only as "seeded 0".
            paths = ["programmes/" + first_claimable(root)]
        if name == "lane-register-join":
            paths = ["programmes/" + first_lane_programme(root)]
        if name in ("agent-table", "agent-table-no-row", "agent-table-empty-alarm",
                    "agent-table-no-benchmark"):
            # The gate dates a row by the newest commit on the files its benchmark names, so a stage that carries the
            # table but not those files reports every row NOT-MEASURED and the control judges nothing. The paths are
            # read out of the table itself, so the stage is the estate the table describes.
            paths = list(paths) + agent_table_paths(root)
        if name in ("agent-alarms",):
            # The same staging the agent-table cases get: the gate dates every row by the files its benchmark names, so
            # a stage without them reports the rows NOT-MEASURED and the alarm case measures nothing.
            paths = list(paths) + agent_table_paths(root)
        if name == "map-ids":
            paths = list(paths) + [first_map(root)]
            # the map is the argument the checker takes, and it is now the last path staged rather than the only one
            cmd = list(cmd) + [paths[-1]]
        if name == "bounty-cadence":
            paths = ["programmes/_INDEX.md", "programmes/" + first_live_programme(root)]
            # The gate's working day starts at local midnight, so a commit stamped "now" reds the control in the
            # last second of the day. Noon is on the same day whatever hour the loop runs.
            stamp = datetime.datetime.now().astimezone().replace(hour=12, minute=0, second=0,
                                                                microsecond=0).isoformat()
        if name == "run-register":
            base = os.path.join(root, "programmes")
            paths = list(paths) + [f"programmes/{slug}/attempts" for slug in sorted(os.listdir(base))
                                   if os.path.isdir(os.path.join(base, slug, "attempts"))]
        with tempfile.TemporaryDirectory(prefix=f"selftest-{name}-") as tmp:
            stage(root, paths, tmp)
            if name in ("ahead-drift", "ahead-drift-missing"):
                cmd = [c.replace("_shared/ahead-case-", os.path.join(tmp, "_shared", "ahead-case-")) for c in cmd]
            if name in ("dupe-shape-open", "dupe-shape-utc"):
                cmd = [c.replace("_shared/dupe-shape-", os.path.join(tmp, "_shared", "dupe-shape-")) for c in cmd]
            if name == "committer-gate":
                # The gate takes its log as an argument, so the case has to hand it the staged copy by absolute path:
                # a relative one is read from whatever directory the run lands in, and the plant would be invisible.
                cmd = [c.replace("_shared/committer-log-fixture.txt",
                                 os.path.join(tmp, "_shared", "committer-log-fixture.txt")) for c in cmd]
            env = None
            if name.startswith("state-now"):
                mem, why = build_state_now_memory(os.path.join(tmp, "mem"), tmp, root)
                if mem is None:
                    if not a.json:
                        print(f"UNCOVERED {name:14} {why}")
                    continue
                env = dict(os.environ, STATE_NOW_REPO=mem)
            if name == "bind":
                stage_bind(tmp)
            if name == "measure":
                stage_measure(tmp)
            if name in ("knowledge-measure", "knowledge-measure-total", "knowledge-measure-section1",
                        "knowledge-measure-anchors"):
                stage_knowledge_measure(tmp)
            if name == "knowledge-sign":
                stage_knowledge_sign(tmp)
            if name == "knowledge-class-axis":
                stage_knowledge_class_axis(tmp, root)
            if name == "operating-rules":
                stage_operating_rules(tmp)
            if name == "target-analysis":
                stage_target_analysis(tmp)
            if name == "daily-file":
                stage_daily_file(tmp)
            if name == "programme-files":
                stage_programme_files(tmp)
            if name == "lifecycle-rows":
                stage_lifecycle_rows(tmp)
            if name == "programme-records":
                stage_programme_records(tmp)
            if name == "bind-library-absent":
                stage_bind_library(tmp)
            if name == "queue-order-absent":
                stage_queue(tmp)
            if name in ("attempt-verdict", "attempt-section", "attempt-transport", "attempt-unmeasured",
                        "attempt-transport-shape"):
                stage_attempt_complete(tmp)
            if name in ("attempt-step-claimed", "attempt-step-finished", "attempt-map-ambiguous"):
                stage_attempt_step(tmp)
            if name in ("knowledge-sync", "knowledge-sync-coverage"):
                # The mirror is built by one real sync, so the fixture is a mirror that was just synced - bytes and
                # `.sync-state.json` both - rather than a copy this case wrote by hand. A hand-built mirror without
                # a state file is refused as "cannot tell an edit from an update", which would make the seeded case
                # pass on the wrong refusal and never reach the drift line.
                mirror = os.path.join(tmp, "mirror")
                os.makedirs(mirror)
                sync = subprocess.run([sys.executable, os.path.join(tmp, "scripts", "sync-knowledge.py"),
                                       "--primary", tmp, "--mirror", mirror,
                                       "--export-dir", os.path.join(tmp, "exports")],
                                      capture_output=True, text=True)
                if sync.returncode != 0:
                    # Print the REASON, not the exit code. Until 2026-12-12 this raised with the last line only,
                    # and the last line is the advice ("fix the primary, or pass --allow-leak"): the gate loop then
                    # read "could not be synced (exit 2)" with no cause, printed 0 of 60, and blocked a lane's push
                    # for a one-line leak in a stack file. The refusal names the file and the pointer, so print it.
                    out = ((sync.stdout or "") + (sync.stderr or "")).strip().splitlines()
                    reason = [l for l in out if l.startswith("REFUSED")]
                    detail = [l for l in out if l.startswith("  ") and not l.startswith("  fix ")]
                    if not reason:
                        reason = out[-2:-1] or ["no REFUSED line in the output"]
                    raise SystemExit("selftest: the knowledge-sync stage could not be synced "
                                     "(exit %d)\n  %s" % (sync.returncode, "\n  ".join(reason + detail)))
                cmd = list(cmd) + ["--mirror", mirror]
            if name == "gen-start-here":
                stage_gen_start_here(tmp, root)
            if name == "secret-scan-history":
                stage_secret_history(tmp)
            if name == "clock-free":
                stage_clock_free(tmp, root)
            if name == "evidence-header":
                stage_evidence_header(tmp)
            if name == "target-recon":
                stage_target_recon(tmp)
            if name == "harness-scope":
                stage_harness_scope(tmp)
            if name == "corpus-guard":
                stage_corpus(tmp)
            if name == "harness-run":
                stage_harness_run(tmp)
            if name == "harness-map":
                stage_harness_map(tmp, root)
            if name == "ingest-fresh":
                build_ingest_fixture(tmp)
            if name == "snapshot-shrink":
                build_ingest_fixture(tmp)
            if name == "scope-gate":
                stage_scope_gate(tmp)
            if name == "finding-cite":
                stage_finding_cite(tmp, root)
            if name == "agent-alarms":
                stage_agent_alarms(tmp)
            if name == "dupe-gate":
                stage_dupe_gate(tmp)
            if name == "sha-cite":
                stage_sha_cite(tmp)
            if name in ("queue-order", "queue-claim"):
                stage_queue(tmp)
            if name == "queue-handover":
                stage_queue(tmp, handover=True)
            if name == "push-base":
                stage_push_base(tmp)
            clean = CLEAN.get(name)
            if clean:
                clean(tmp, root)
            if name in GIT_STAGE:
                gitify(tmp, stamp)
            if name in WARM:
                # `agent-table` dates a row against the manifest of its previous run, and a freshly gitified stage has
                # none, so every row comes back NOT-MEASURED - "this stage has never carried <pattern>" - and the
                # control exits 1 without judging anything. The gate's own comment says it becomes REFUSED-capable
                # from its second run: this is the first one, and its answer is thrown away.
                run(cmd, tmp, root, env, name)
            base_rc, _, base_text = run(cmd, tmp, root, env, name)
            text_rc, _, text_out = (0, [""], "")
            if name in MUST_PARSE_JSON:
                # The text mode on the same clean stage, taken before the plant so the comparison is between two
                # runs of one tree. Only `--json` is dropped: the other flags are the tree and the write policy the
                # case chose, and dropping them made this run write where the JSON run did not - the second pass
                # then read a tree the first pass had repaired, and the two modes disagreed for that reason alone.
                text_rc, _, text_out = run([c for c in cmd if c != "--json"], tmp, root, env, name)
            what = PLANT[name](tmp)
            bad_rc, tail, bad_text = run(cmd, tmp, root, env, name)
        planted += 1
        # A control proves the gate, not the estate. These gates refuse this tree for reasons of their own - the
        # knowledge library carries citations no row answers and a row with no anchor, and the estate's roster and two
        # lanes are past their alarm - so a control that insisted on exit 0 would be asking the case to paint the
        # estate green. What the control proves instead is that the mode is sound on the tree as it stands: the text
        # and the machine-readable run agree, and the planted defect kills only the machine-readable one.
        control_ok = base_rc == 0 or (name in CONTROL_MAY_REFUSE and base_rc == text_rc)
        fell = fell_over(bad_text)
        ok = control_ok and bad_rc != 0 and MUST_SAY.get(name, "") in bad_text and not fell
        json_note = ""
        if ok and name in MUST_PARSE_JSON:
            ok, json_note = prove_json_mode(name, base_text, text_rc, text_out)
        diag = sys.stderr if a.json else sys.stdout
        if fell:
            print(f"     the seeded run fell over instead of refusing it: {fell}", file=diag)
        missing = [w for w in CONTROL_LINES.get(name, ()) if w not in base_text]
        missing += [w for w in SEEDED_LINES.get(name, ()) if w not in bad_text]
        missing += dynamic_lines(name, bad_text, tmp)
        if missing:
            ok = False
            # A missing word is only half the diagnosis: the other half is what the control run actually printed.
            # Without it a failure here reads "a run never said X" and sends the next reader looking for X.
            #
            # `--json` is a promise that stdout carries one JSON document and nothing else: gate-loop.py parses that
            # stdout as the proof map for every gate in the loop. These two lines used to go to stdout in every mode,
            # so one failing case put prose in front of the document, `json.loads` raised, the whole proof map came
            # back empty and every row in the loop read NOT-PROVEN behind a bare "could not be read
            # (JSONDecodeError)" - with nothing on stderr to say which case or why. The diagnosis is still printed,
            # on stderr in --json mode, where a person sees it and the document cannot be touched.
            if [w for w in CONTROL_LINES.get(name, ()) if w not in base_text]:
                print(f"     the control run said: {(base_text.strip().splitlines() or ['nothing'])[0][:200]}",
                      file=diag)
        refused += 1 if ok else 0
        results.append({"gate": name, "control_exit": base_rc, "seeded": what,
                        "seeded_exit": bad_rc, "refused": ok, "gate_said": tail[0][:160],
                        "json_note": json_note})
        if not a.json:
            print(f"{'PASS' if ok else 'FAIL'} {name:18} control {base_rc}, seeded {bad_rc}  ({what})")
            if missing:
                print(f"     a run never said: {', '.join(repr(w) for w in missing)}")
            if not ok and json_note:
                print(f"     json mode: {json_note[:200]}")
            if not ok:
                print(f"     gate said: {tail[0][:200]}")
                # A failing control leaves nothing behind - the stage is gone by the time a reader looks - so the
                # control's own output is kept for every failing case. It used to be written only for a case that
                # asserts words, which is exactly why a gate with no CONTROL_LINES entry failed with no reason
                # printed anywhere: the exit code said "red" and the tree that caused it had already been deleted.
                try:
                    dump = os.path.join(tempfile.gettempdir(), f"zt_selftest-{name}-control.txt")
                    with open(dump, "w", encoding="utf-8") as fh:
                        fh.write(base_text + "\n")
                    print(f"     the control run's whole output is at {dump}")
                except OSError:
                    pass
    if not a.json:
        for f in FINDINGS:
            print(f"FINDING  {f['case']:14} {', '.join(f.get('unknown_root_files') or [])} - {f.get('note', '')}")
        for name, why in UNCOVERED.items():
            print(f"UNCOVERED {name:14} {why}")
        subset = (f" ({len(selected)} case(s) chosen by --case of {len(STAGE)}; the rest were not run)"
                  if selected else "")
        print(f"seeded defects refused: {refused} of {planted} planted; uncovered gates: {len(UNCOVERED)}{subset}")
    if a.json:
        print(json.dumps({"refused": refused, "planted": planted, "results": results,
                          "uncovered": UNCOVERED, "findings": FINDINGS}, indent=2))
    return 0 if refused == planted else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))


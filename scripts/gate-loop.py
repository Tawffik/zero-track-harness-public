#!/usr/bin/env python3
"""Run the gates in dependency order, unattended, and leave a record a fresh agent can read.

A gate that only fires when someone remembers to fire it is documentation. This is the thing that
fires: one process, no human, every gate in the order the path to a report needs them, and a state
file at a path in the repo so the record survives a chat reset.

    python3 scripts/gate-loop.py --repo .            # run everything, write the state, exit 1 if red
    python3 scripts/gate-loop.py --repo . --print    # print the current state and exit

The state is two files, written every run: `_shared/GATE-STATE.json` for a machine, and
`_shared/GATE-STATE.md` for a reader. Each gate carries its status, the time it last passed, and -
the number that matters - `failing_since`, so a red gate that nobody noticed shows its age instead of
looking like it just happened.

This loop runs the gates a lane can run locally. `.github/workflows/harness.yml` runs more than this
list: `zt_harness.py selftest`, `zt_selftest.py`, `zt_trace_selftest.py`, `zt_review.py`,
`zt_evidence.py` and `scope_timeline.py` are not here, so a green state from this loop is a statement
about the gates below and not about those. Read the list before treating a green here as a green.

Blocking is decided by one question: does this gate stand between a target's file and a
ready-to-file report? A gate that does not block anything on that path is advisory here and says so.

`knowledge-sync` reads whichever mirror checkout it can find: `--mirror`, then `MIRROR_DIR`, then a sibling
`hunt-method-layer` checkout, then a clone with a token. A **stale** checkout is reported as drift, so on
2026-12-08 a red `knowledge-sync` sent a lane looking for a repository defect that was a leftover clone at
`/tmp/hunt-method-layer`. When this gate is red, read the path it names and bring that checkout to `origin/main`
before you read the library.
"""
import argparse
import datetime
import glob
import json
import os
import subprocess
import sys
import tempfile
import shutil
import time

STATE_JSON = os.path.join("_shared", "GATE-STATE.json")
STATE_MD = os.path.join("_shared", "GATE-STATE.md")

# (name, argv, blocking, why it is on the path)
# DEBT, named by main on 2026-12-10 and recorded here because this list is the thing that judges a push:
# `ca8ecb6aa..1e09abda7` went to origin/main without this loop, on his explicit direction, after five runs were
# killed at the 120-second window. Until a gated pass runs over that range none of those seven commits is proven,
# only pushed. The next gated run over it is their first judgement, and it is his to spend a run on.
# Out of the per-push path, on main's ruling of 2026-12-10: two gates were 72.6 of 91.2 seconds of a pre-push run,
# and neither answers a question about the commit being pushed. `secret-scan --history` walks every blob ever
# committed (43.4s) and `harness-map` regenerates the map over 131 scripts (29.2s). They run on their own schedule
# with `--slow-only`, and the per-push loop is meant to stay under 20 seconds without them.
# `archive-check` joins them on main's ruling of 2026-12-10: its failure is "nothing was compared", which is a
# measurement that did not happen, so a push must not be refused because a comparison could not be fetched - and
# "nothing was compared" is not a pass either. Off the per-push path it blocks on its own terms in the full run.
SLOW = {"secret-scan", "harness-map", "archive-check"}

GATES = [
    ("state-file-guard", [sys.executable, "scripts/state-file-guard.py", "--repo", "."], True,
     "a commit that carries nothing but the loop's own state is a diff of the loop talking to itself"),
    ("start-here", [sys.executable, "scripts/gen_start_here.py", "--repo", ".", "--check"], True,
     "a doc the index cannot describe is a doc no lane will find"),
    # Two generators nothing ran until 2026-12-10: RESUME.md and the STATE-NOW stamp were typed by hand, which is
    # why both went stale. The check mode compares and refuses; the repair is `--write` by hand, never by the loop.
    ("resume", [sys.executable, "scripts/gen_resume.py", "--repo", ".", "--check"], True,
     "RESUME.md is generated from the tree, and a generator that only runs when someone remembers is why the file "
     "went stale"),
    # Main's ruling, 2026-12-10: the check itself goes on the list with `--root .`, rather than only through the
    # wrapper that refreshes a checkout first. The wrapper can say NOT-MEASURABLE when its checkout is gone; this one
    # reads the file in this tree.
    ("state-now-direct", [sys.executable, "scripts/state-now-check.py", "--root", "."], True,
     "the one-page state file has to be fresh, short and whole, and a check that only fires when somebody remembers "
     "is how it went stale before"),
    ("patch-base", [sys.executable, "scripts/patch-base.py", "--repo", ".", "--prove"], True,
     "a patch cut against a tree it never saw applies cleanly and dies at run time; the seven planted cases are the "
     "only tree-level mode this check has"),
    ("state-now-stamp", [sys.executable, "scripts/gen_state_now.py", "--repo", ".", "--check"], True,
     "the STATE-NOW stamp is the moment of the rewrite; with nothing running the generator the stamp is typed and "
     "the file claims a time nothing measured"),
    # The state file lanes are sent to had no generator until 2026-12-15: it was written by hand from a copy of the
    # register in a sandbox download folder (reports/UNTRACKED-GENERATORS-2026-12-15.md). The facts region is now
    # generated from _shared/STATE-FACTS.json, and a line that cannot be re-derived says so in the file itself.
    ("state-facts", [sys.executable, "scripts/gen_state.py", "--repo", ".", "--check"], True,
     "the file every lane reads as current state had no generator and no check, so a stale paragraph and a fresh "
     "one looked identical; this refuses a facts region that no longer matches its sources"),
    # Found by the reports lane's audit, 2026-12-16: `state-facts` had eleven `return 1` paths and no case had ever
    # made it take one, so the gate on the page every lane reads first had never been shown to refuse anything. The
    # cases below plant each refusal; the control case is what stops a refusal passing for the wrong reason.
    ("state-facts-selftest", [sys.executable, "scripts/gen-state-selftest.py"], True,
     "a gate nobody has seen refuse is a claim, not a check. scripts/gen-state-selftest.py has carried ten planted "
     "cases since 2026-12-15 - a hand-edited line, a source gone from the tree, markers removed, a fact with no "
     "generator, an audit of a record whose generator is absent, an anchor naming a commit this tree does not hold, "
     "and the control that must pass - and nothing ran it: it sat in the harness map as a tool with nothing running "
     "it and nobody told to. It runs on every push now"),
    ("heard-stamp", [sys.executable, "scripts/heard_stamp.py", "--repo", ".", "--check"], True,
     "a page that says it is rebuilt every 30 minutes and was last written 42 hours ago is read as current by every "
     "lane; the stamp is only an edge if something compares it to the clock"),
    ("index-lint", [sys.executable, "scripts/index_lint.py", "--repo", "."], True,
     "the index is the map a lane reads before it opens a target"),
    ("scope-one-authority", [sys.executable, "scripts/scope-one-authority.py", "--repo", ".", "--prove"], True,
     "two files claimed to be the scope authority on 2026-12-12 (this repo's 11-programme snapshot and BugBountyCI's "
     "generated 45); a lane told to read 'the scope' could pick either, so this names the one and refuses a second"),
    ("stage-knowledge", [sys.executable, "scripts/stage-knowledge.py", "--repo", ".", "--check"], True,
     "each of the seven stages declares what a lane must have read before it works it; this fails when the "
     "committed gap list stops matching the tree, so the list a lane reads is never stale"),
    ("findings-memory", [sys.executable, "scripts/findings-memory.py", "gate", "--repo", "."], True,
     "a finding is keyed programme|host|class so a second lane merges instead of adding a row; without the "
     "key the board counts the same finding twice and a lane reads a duplicate as independent evidence"),
    # `--prove` since 2026-12-15: the gate's own fourteen cases ran only when a person typed them, and the loop's
    # `--check` argv meant proof_map could not see them, so `_shared/GATE-STATE.md` recorded this gate unproven on
    # every run while its prover passed. The flag runs the cases and then judges the tree in one mode.
    ("verifier-count", [sys.executable, "scripts/verifier-count.py", "--repo", ".", "--check", "--prove"], True,
     "the diagram claims 17 verifiers and no file says 17; this gate prints the sets that are countable, so "
     "the number cites the tree instead of a picture"),
    ("recon-gate", [sys.executable, "scripts/recon/recon_gate.py", "--repo", ".", "--all-triage"], True,
     "the recon triage is the queue a lane opens first, and it is hand-written, so nothing in it passes the scope "
     "gate on the way in: on 2026-12-12 the cloudinary triage promoted source maps on two hosts the programme's "
     "page excludes. Every promotion in every programme's triage queue is joined against that programme's own "
     "allowlist, and a host the allowlist does not carry fails the push"),
    ("read-paths", [sys.executable, "scripts/read-paths.py", "--repo", ".", "--prove"], True,
     "his instruction on 2026-12-12 that the room's participants open the memory files, the chat transcripts and "
     "the repositories by path: a path that stops resolving is a participant reading a copy, so this fails on "
     "any path in those three classes that does not resolve in this tree"),
    # Main's instruction, 2026-12-15: every lane that had the repo disagreed about where the reading list lives - one
    # read _shared/OWNER-RULES.ADDITIONS.md, one reported it missing at the root, one found it under _shared/, one got a
    # tarball with no documents at all. A lane that cannot find the first document cannot follow the order. This
    # resolves every path the order names against origin/main - the ref a clone gets - and refuses by name.
    ("read-order", [sys.executable, "scripts/read-order.py", "--repo", ".", "--prove"], True,
     "the order a lane is told to read, resolved from the ref a clone gets: a named path that does not exist, a template "
     "that matches nothing, or an entry-point document the order omits, each refuses by name with its line count"),
    ("report-rule", [sys.executable, "scripts/report-rule.py", "--repo", ".", "--prove"], True,
     "his ruling of 2026-12-12 (rule 90): a lane reports the path, what it reached and whether the bug is real, "
     "and the payment route is not lane work - so this fails when a lane row or the lane brief leads with "
     "submission mechanics"),
    ("timeline-append", [sys.executable, "scripts/timeline-append.py", "--repo", ".", "--prove"], True,
     "his instruction on 2026-12-12 that the timeline update itself from the chat every half hour: the job's "
     "refusals are what keep it honest - no citation, a citation already in the file, a time before the "
     "watermark, and a voice note with no transcript, which must be listed rather than dropped"),
    ("timeline-path", [sys.executable, "scripts/timeline-path.py", "--repo", ".", "--prove"], True,
     "he asked on 2026-12-12 that every lane, agent, model and room reach the timeline by one path; the timeline "
     "was reachable for a week and no brief named it, so this fails when the path stops resolving, when a second "
     "file claims to be the timeline, or when a side that must carry the path stops carrying it"),
    ("registry-counts", [sys.executable, "scripts/registry-counts.py", "--repo", ".", "--prove"], True,
     "on the night of 2026-12-11 \"how many lanes are working\" had two answers because two files both called "
     "themselves the lane registry; the count is `_shared/LANE-REGISTRY.md` now, and this fails when a claimant "
     "states another number, loses its pointer, or calls itself the registry"),
    ("lane-brief", [sys.executable, "scripts/lane-brief.py", "prove"], True,
     "the four reads (STATE, rules, last five decisions, the plan for the lane's stage) and the one decision "
     "line are all a lane resumes from; if they break, a lane that resets re-derives the programme or invents it"),
    # The library is worth the paper only if a run shows it was read, and on 2026-12-10 78 of 80 attempts carried no
    # receipt while this check sat in scripts/ and nobody ran it. Main's ruling that morning: "it refuses when it is
    # run" has to stop being true, and the place a lane cannot route around is the push, because push.py runs this
    # list before it pushes. It is blocking for that reason and not because the count is bad.
    ("skill-receipt", [sys.executable, "scripts/skill-load.py", "--repo", ".", "--check"], True,
     "a class skill no attempt ever cited is a library nobody opened, and a receipt rule that nothing refuses is why "
     "78 attempts carry none"),
    ("table-fragment", [sys.executable, "scripts/table-fragment.py", "--repo", ".", "--prove"], True,
     "a table row that lost its table reads as a table to a person and as a paragraph to every parser"),
    ("map-ids", [sys.executable, "scripts/check-map-ids.py", "--all", "--prove"], True,
     "an id cited in a map that no row defines reads as a row to a person and as nothing to a search"),
    ("rules-index", [sys.executable, "scripts/rules_index.py", "--repo", ".", "--check"], True,
     "a rule that is not in the index is a rule nobody will cite"),
    # `HIS-RULINGS.md` says, rule by rule, whether anything refuses a relapse. On 2026-12-09 four rules were
    # written and the counts line went on saying 21 rows, which is the drift this refuses: a rule with no row is
    # a rule nobody has asked the question about, and a row citing a rule that does not exist reads as covered.
    ("rulings-rows", [sys.executable, "scripts/rulings-rows.py", "--repo", "."], True,
     "a rule with no row in the rulings file is a rule nobody has asked whether anything refuses a relapse"),
    # The audit of 2026-12-09 found five files asserting a check they had not had, in one night. Each check is its own
    # gate so each has its own seeded defect: a manifest that does not match its files, a Red line that disagrees with
    # the gate table under it, a quoted line count that has moved, and a repository cited by URL that nobody resolved.
    ("self-claims-manifest", [sys.executable, "scripts/self-claims.py", "--repo", ".", "--only", "manifest"], True,
     "a manifest that does not match the files it names is a check a reader will trust and nothing performed"),
    ("self-claims-red", [sys.executable, "scripts/self-claims.py", "--repo", ".", "--only", "red"], True,
     "a Red line that reads clean beside an advisory failure is a summary that cannot fail"),
    ("self-claims-cap", [sys.executable, "scripts/self-claims.py", "--repo", ".", "--only", "cap"], True,
     "a line count quoted in the file it describes has to describe that file"),
    ("self-claims-repo", [sys.executable, "scripts/self-claims.py", "--repo", ".", "--only", "repo"], True,
     "a repository cited in the record that nobody resolved is a name, not a source"),
    # The boot reads this file first, and on 2026-12-09 it opened with lane status and none of his words: a
    # morning that starts with the state of the work and not with what he decided is a morning that repeats
    # the same mistakes. The section is his rulings quoted with the message each came from, and the gate
    # refuses it when it is absent, empty, or carries a quote with no id to trace it to.
    ("handover", [sys.executable, "scripts/handover-gate.py", "--repo", "."], True,
     "the first thing a morning reads is this section; if it carries no quote of his, the day starts from our notes instead of his words"),
    # The board is the first thing anyone reads and it is derived from `programmes/*/scope.json`, so it
    # goes stale the moment a scope object is regenerated - which is exactly what happened on 2026-12-09,
    # when the board carried a band for hours after the scope behind it had changed and nothing refused.
    # Selection is upstream of every other gate here: a stale board sends the day at the wrong target.
    ("radar-board", [sys.executable, "radar/radar_board.py", "--repo", ".", "--check", "--prove"], True,
     "the ranked board a person reads is derived from the scope objects; a board that no longer matches "
     "them is the estate choosing a target off a record that has moved"),
    # Not --write: in --write the gate regenerates LEDGER/LANE-BRIEF/EXHAUSTION/FLOW-PAIRS before it
    # compares them, so a lane that changed a programme and never regenerated was repaired instead of
    # reported. It happened three times. In check mode the same gate compares and names the stale file.
    ("clock-free", [sys.executable, "scripts/clock_check.py", "--repo", "."], True,
     "a derived file must not change because the date did: the whole tree went red at midnight on 2026-12-08 "
     "because the generator wrote the age of each read as days from today"),
    ("run-register", [sys.executable, "scripts/run_register.py", "--repo", ".", "--check"], True,
     "the one file a lane reads before its first request: if the register of runs is stale against the attempt "
     "headers, a lane spends a request on something the estate has already run"),
    # The queue is the plan's steps for one target, and these two gates are what makes an agent take the next step
    # instead of stopping: order refuses a step run out of turn or marked done with no register row behind it, and
    # claim refuses a step held twice or held past the bar. His words on 2026-12-09: an agent should not take one
    # task and stop. A prompt cannot hold that; a file and a gate can.
    # `--prove` on every invocation, not once when it was built: the four cases are the evidence that this gate can
    # still refuse, and a proof that ran at authoring time is a proof of the author's tree rather than of this one. It
    # is blocking because it caught the exact defect it exists for on its first real run - stage 6 named `measure` as
    # the gate that refuses a proof that does not replay, and the loop carries `measure` with blocking False.
    ("lifecycle-claims", [sys.executable, "scripts/lifecycle-claims.py", "--repo", ".", "--prove"], True,
     "a map a lane reads for authority that overstates its own enforcement is worse than no map: every stage's Gate "
     "line is checked against the loop, and a gate that does not exist, or exists advisory, is refused with the stage "
     "and the gate named"),
    # The registers that record states are shared, so this gate judges only the rows the pushed diff changed: a lane is
    # never refused for a row another lane wrote. That is main's condition on wiring it in on 2026-12-10 - if it ever
    # refuses a push over a row that push did not touch it comes straight back out - and it is why the scoping is in the
    # gate rather than in a note. `--prove` runs its three cases first: a classed change passes, an unclassed change
    # refuses naming the row, and a push that touches neither register is not applicable.
    ("state-source", [sys.executable, "scripts/state-source-gate.py", "--repo", ".", "--prove"], True,
     "a submission state carried as a fact is the one place a claim costs him a report: a row that records a state and "
     "names none of page, mail, vault or brief is the HackerOne shape, and it is cheapest to refuse as it is written"),
    ("queue-order", [sys.executable, "scripts/zt_queue.py", "--repo", ".", "--check", "order"], True,
     "a step run before the head is a queue nobody is working from, and a done step with no register row is work "
     "the next agent cannot find"),
    # Three of the keeper lane's commits were reported landed on 2026-12-09 and were not on the remote. Git refuses a
    # non-fast-forward push itself and `push.py` turns that into a sentence, but both do it after the gate list has
    # run and neither says which base the branch was built on. This one reads the remote tip before anything is pushed.
    ("push-base", [sys.executable, "scripts/push-base.py", "--repo", ".", "--check"], True,
     "a push built on a base the remote has moved past is either rejected or lands as a merge that hides it, and a "
     "report that says landed while the remote does not carry the commit is the same failure as a wrong number"),
    ("queue-handover", [sys.executable, "scripts/zt_queue.py", "--repo", ".", "--check", "handover"], True,
     "a lane that ends with the queue open and names nobody is the estate stopping, which is the one thing he has "
     "asked twice not to happen"),
    ("queue-claim", [sys.executable, "scripts/zt_queue.py", "--repo", ".", "--check", "claim"], True,
     "a step held by two lanes is the duplicate the queue exists to prevent, and a claim that never expires is a "
     "lane that stopped with the queue behind it"),
    ("attempt-gate", [sys.executable, "scripts/zt_gate.py", "--repo", "."], True,
     "the gate that decides whether a claim is admissible at all, and whether its derived files are what "
     "the generator produces"),
    # Found by the calibration pass of 2026-12-10, on the Hubstaff attempt of 2026-12-09: 169 pages counted from a
    # sitemap it never opened, three path probes, and a verdict that closed the target's anonymous work. METHOD.md
    # already forbade it - "an identical response is not a negative until a control proves the request was processed"
    # and "a route closing is not a lead closing" (D-18) - and nothing enforced either at the point of writing.
    # Deliberately narrow: of the 87 attempts in the tree, 73 mention a closure somewhere and 56 of those carry a
    # control, so a rule that demanded one on every closed verdict would red most of the corpus and be routed around.
    # This judges only the claim that closes a surface or a target, and asks it for a control arm, the row, and the
    # falsifier - what observation would have killed the conclusion.
    ("attempt-verdict", [sys.executable, "scripts/attempt-verdict.py", "--repo", ".", "--prove"], True,
     "a surface declared over from a sitemap count is a target closed on a search that gave up, and the row and the "
     "falsifier are what tell the two apart"),
    # --strict is the only flag that turns a refusal into an exit code; without it zt_bind printed
    # "refused N" and exited 0, so the gate could not say no.
    # --prove runs zt_bind's own refusal cases first, so the gate's exit code covers the cases as well
    # as the tree: a rule change that quietly stops refusing cannot pass by leaving the tree empty.
    # Every gate above has to run in a mode that can return non-zero, and no workflow may read a gate's
    # exit code through a pipe or into a name bash cannot parse. Two gates were in the wrong mode in one
    # day, so the mode is now a gate rather than a habit.
    # A patch note is our own claim about our own commit, and one of them cited a hash that exists in
    # no repository. The claim was repeated in a report before anyone read it back from git.
    # --prove runs the repository-naming refusal cases first. A hash means nothing without its
    # repository: on 2026-12-07 forty hashes read against the wrong repository came back absent,
    # thirty-seven of them wrongly, because the estate and the memory notes are two repositories.
    # Advisory until one captured failure exists and its cause is known (owner's order, 2026-12-09). This gate
    # reds intermittently with nothing wrong in the tree: on 2026-12-09 it printed 4/4 refusal cases holding when
    # run directly, one second after a gate run reported it as a blocking red. A check that cannot be trusted to
    # mean what it says must say so out loud and must not be allowed to stop work it cannot explain. The moment a
    # capture under /tmp/gate-log names the cause, it goes back to blocking.
    ("sha-cite", [sys.executable, "scripts/sha-cite.py", "--repo", ".", "--prove"], False,
     "a commit we cite has to exist in the repository we cite it from (advisory: intermittent, no captured cause yet)"),
    # The estate's own answer to "is this real or claimed": every gate, every script, and the ones that
    # nothing invokes. The orphan list is part of the generated file, so adding one is a visible diff.
    ("harness-map", [sys.executable, "scripts/harness-map.py", "--repo", ".", "--check"], True,
     "a script nothing invokes is a claim about work that will rot without anyone noticing"),
    ("gate-modes", [sys.executable, "scripts/gate-modes.py", "--repo", "."], True,
     "a gate invoked in a mode that cannot return non-zero is a gate that cannot say no"),
    ("harness-run", [sys.executable, "scripts/harness-run.py", "--repo", ".", "--print"], True,
     "the chain that turns a fetch into a report: a link that exits zero and produces nothing is red"),
    # The runner's own four cases, in a file nothing ran. It sat in scripts/ with a document telling a person to run
    # it, while the loop's green on `harness-run` rested on one seeded case - a link that exits 1. The shape the
    # runner exists for, exit 0 with nothing written, which is what a broken fetch looks like on a quiet day, was
    # proven only by a rig no gate invoked. Same reasoning as scope-gate-selftest below: it plants each case and
    # refuses the ones the runner must refuse, so it belongs in the loop rather than in the map's by-hand list.
    ("harness-run-selftest", [sys.executable, "scripts/harness-run-selftest.py"], True,
     "the runner's own cases: exit 0 with nothing written is EMPTY, exit 2 is FAIL, a link whose script is absent is "
     "MISSING, and the chain stops on each instead of recording a PASS"),
    # Two readers of a scope were outside the scope object until 2026-12-15: the join parsed the prose itself (and
    # queued every fetched host for a programme with no scope statement), and the fetcher applied the object's
    # exclusions to endpoint probes only. This plants both readings, and the fixture's write outside the estate.
    # This entry and the `scope-authority` gate further down both carried the name `scope-authority` until
    # 2026-12-15. The loop keys its state by name, so one verdict overwrote the other and the closing count named
    # one gate twice: the selftest's green could stand in the state where the authority gate's red belonged. The
    # selftest takes the `-selftest` suffix every other case table in this list already has.
    ("scope-authority-selftest", [sys.executable, "scripts/scope-authority-selftest.py"], True,
     "the links that read a scope read the object the scope link writes: no statement queues nothing, an exclusion "
     "wins over the file the fetch wrote, and a fixture run leaves the estate's queue untouched"),
    # The measured corpus count is the output of this run, and any false clear exits non-zero. The seed case in
    # zt_selftest proves that a reworded duplicate actually makes this gate refuse.
    ("corpus-guard", [sys.executable, "scripts/zt_corpus.py", "--repo", "."], True,
     "the duplicate guard stops refusing a reworded finding the moment nobody rewords one; this asks it every run"),
    # Seam 7 in AUDIT-SEAMS.md: `report` never read `_shared/harness-verdicts/hunt.json`, so a candidate folder was
    # written up whether or not the admissibility gate had passed it. zt_evidence.py reads the verdict now and
    # refuses an absent, unparseable or unrecognised one by name; the same case table plants a queue row the gate
    # cannot classify, which used to be dropped by a `continue` and read as "no ready row".
    ("zt-evidence-seam-selftest", [sys.executable, "scripts/zt-evidence-seam-selftest.py"], True,
     "the report link reads the hunt link's verdict: an unknown verdict shape refuses instead of passing, and a queue "
     "row of another shape is refused rather than read as an absent claim"),
    # The class, not the instance: "a count that reconciles while the content is mangled". A count carried from the
    # previous file reconciles with the count beside it and with nothing else, so _shared/DISTRIBUTION.json said 8
    # items on a hunt stage over a table of 7, and its summary said "46 of 51 items" over a table of 57. Every count
    # in the five count-bearing records is recomputed from its own rows here, and a count with no rule refuses.
    # Class 5, "a verdict from the wrong revision". ep05's gate sheet named the master's sha256, the master was
    # rebuilt after the sheet was taken, and nothing compared them: a reader took a verdict about a file that no
    # longer existed. Every claim of a subject hash is now compared with the file on disk.
    # Class 4, "a number quietly rounded into its own tolerance". ep05's timeline wrote `total_seconds` and
    # `muxed_seconds` as the same argument and `within_tolerance` as the literal `True`: a tolerance comparing one
    # number with itself. The comparison now records the value and the band and refuses to write met outside it.
    ("timeline-band", [sys.executable, "series/episodes/ep5/make_timeline.py", "--prove"], True,
     "a band comparison records the value and the band and refuses to write met when the value is outside it - 12.38 "
     "against a band of 11.5 to 12.0 is outside, not rounded in"),
    ("master-hash", [sys.executable, "series/master-hash-check.py", "--repo", ".", "--prove"], True,
     "a verdict names the revision it judged: a sheet whose master has changed, and a STATE row whose file no "
     "longer hashes to it, are refused by name"),
    ("counts-reconcile", [sys.executable, "scripts/counts-reconcile.py", "--repo", ".", "--prove"], True,
     "a record's counts are read off its own rows: a part that disagrees with its table, a total that disagrees with "
     "its rows, and a count nobody has a rule for are all refused"),
    ("link-verdict-selftest", [sys.executable, "scripts/link-verdict-selftest.py"], True,
     "queue, hunt, report and dupe must each persist their exact exit verdict; seeded control and refusal runs prove the artifact is not decorative"),
    # The scope parser's own 23 cases. A rig nothing invokes is an orphan, and an orphan is a claim about work that
    # will rot; this one asks whether a wildcard reaches the apex, whether two copies with different bytes are refused,
    # and whether a scope naming no hosts fails a host check instead of passing it.
    ("scope-selftest", [sys.executable, "scripts/zt_scope_selftest.py"], True,
     "a scope object built by a parser nobody tests is a host list we assert without evidence"),
    ("scope-gate", [sys.executable, "scripts/scope-gate.py", "--repo", "."], True, "a ledger that names a host its own scope page excludes is work the estate cannot file, and a scope that names no host cannot judge one"),
    # The scope gate's own seeded cases, which nothing ran before 2026-12-09: the file sat in scripts/ with no caller
    # and the harness map reported it as an orphan. It is a gate, not a note - it plants each case and refuses the ones
    # the gate must refuse - so it belongs in the loop rather than in the map's list of unused tools.
    ("scope-verdict-selftest", [sys.executable, "scripts/scope-verdict-selftest.py"], True,
     "the two hand-maintained scope files: a verdict reason outside the closed vocabulary, a verdict naming a row the "
     "ledger does not carry, and a prose quote that does not name its host are all refused"),
    ("scope-gate-selftest", [sys.executable, "scripts/scope-gate-selftest.py", "--repo", "."], True,
     "the scope gate's seeded cases: a programme with no scope object is not judged, a file name is not a host"),
    # A scope object says which hosts are authorised; a ledger says which assets the estate holds rows for. On
    # 2026-12-09 cloudinary's scope named five hosts and its ledger held one placeholder row, so scope-gate judged
    # one host and exited 0 while four authorised hosts were named nowhere the gates read. This compares the two,
    # and it names the hosts rather than the count, because a lane can act on a list and cannot act on a number.
    ("scope-backing", [sys.executable, "scripts/scope-backing.py", "--repo", ".", "--prove"], True,
     "an authorised host with no asset row behind it is a target no attempt can be filed against, and the count "
     "is not the finding: the hosts are"),

    # Five files called themselves the start on 2026-12-09 - AGENTS.md, _shared/READ-FIRST.md, BOOT.md (which started its
    # read order at NEXT.md), STATE-NOW.md and _shared/NEXT.md - and each was true to its own reader. A lane that lands on
    # the wrong one is working from a different record, so the claim is now explicit and this gate counts it.
    ("one-entry", [sys.executable, "scripts/one-entry.py", "--repo", "."], True,
     "exactly one file may call itself the start, and every other front-door file has to send a lane to it"),    # Of the 130 markdown files under programmes/*/findings/ and programmes/*/reports/, three cite a
    # library row and none of the finding statements did, measured 2026-12-09. An attempt already has to
    # cite one; a finding is the record the library is supposed to learn from, and it never had to. The
    # 127 that predate the rule are counted as debt in scripts/finding_cite_allow.txt, a list that may
    # shrink and may not grow, so this gate stops the next one rather than demanding a retro-citation
    # nobody can honestly make. It refuses on the absence of a citation, never on its quality.
    ("finding-cite", [sys.executable, "scripts/finding-cite.py", "--repo", ".", "--strict"], True,
     "a finding that cites no library row is a report the library cannot learn from"),
    # The owner said on 2026-12-09 that his rules have to live where a fresh session reads them, because when they
    # are forgotten the work goes random. A rule read by nobody is that failure again, so the refusal is a lane
    # brief that does not name `_shared/OPERATING-RULES.md`. The rule is the text; this is the refusal.
    ("operating-rules", [sys.executable, "scripts/operating-rules.py", "--repo", ".", "--strict"], True,
     "a lane brief that does not name the operating rules is a lane working without the rule that keeps it on "
     "two paths to the end"),
    # He said on 2026-12-09 that no testing work starts on a target without a written map, and that the map has
    # an order. `_shared/TARGET-ANALYSIS.md` is the method; this is the refusal. A programme with an attempt file
    # and no analysis file is red, and the six that predate the rule are named debt rather than counted as passes.
    ("target-analysis", [sys.executable, "scripts/target-analysis.py", "--repo", ".", "--strict"], True,
     "a target worked without a written map is an attempt at whatever the lane happened to notice"),
    # The owner, 2026-12-09 18:30: a proper plan and a proper methodology, custom for every target according to the
    # target's nature, with the knowledge, the harness and the tools wired into it. `scripts/target-plan.py` is that
    # join as a generator: the type's budget from METHOD-LAYER, the rows the capability index groups by surface, the
    # structure the estate holds, the harness links and the tools, assembled into `programmes/<slug>/ATTACK-PLAN.md`.
    # This is the refusal: a plan on disk that no longer matches the tree it was assembled from, a target whose type
    # has no sentence behind it, a surface with no rows, or two targets handed the same plan. --prove plants each of
    # those first, so a rule change that stops refusing turns this red instead of passing quietly.
    # The per-target methodology: the six files a lane writes by hand, generated from one profile. The rule is his,
    # 2026-12-09 18:30, and the two refusals are the part that is structural rather than advisory - a step cannot be
    # written without its kill and its named outcomes, and a finding cannot be written without the response that
    # produced it. --prove plants each of those first, so a rule change that stops refusing turns this red instead of
    # passing quietly; the named debt in scripts/target_methodology_allow.txt is printed on every run.
    ("target-methodology", [sys.executable, "scripts/target-methodology.py", "--repo", ".", "--prove"], True,
     "a per-target methodology that is regenerated from the estate is the difference between a lane that starts from "
     "the tree and a lane that starts from a blank page, and the kill and the response are what make it a gate"),
    ("target-plan", [sys.executable, "scripts/target-plan.py", "--repo", ".", "--prove"], True,
     "a plan assembled from the library, the chain and the tools is the difference between a lane that starts from the "
     "estate and a lane that starts from nothing"),
    # The swallowed-failure count, as a gate. A step whose failure does not fail the run turns an absent scanner into a
    # green run whose log says "live verification unavailable", and the estate's ledger cannot tell that run apart from
    # one where the scanner ran - which is the mechanism behind every "it looked like it was working". The count is a
    # floor, not a census (the test is textual), so the gate is that the number only goes down: a guarded swallow the
    # baseline does not carry is red, and so is a baseline row whose swallow is gone. --prove plants the refusals first.
    # The voice archive lives in another repository and is read through one configured path, never a clone the loop
    # keeps. The owner called the recordings the most important thing he has; an archive that is current only when
    # somebody remembers to rebuild it is the dead-automation failure. It exits 3 when the path is not configured or the
    # record cannot be read, so an unreachable target is never a pass. Advisory since 2026-12-10 by main's ruling:
    # with no archive path configured it can only ever say CANNOT CHECK, and a gate that produces one unactionable
    # verdict on every push is noise. It keeps its proof and its line; it stops blocking until a path exists.
    ("archive-check", [sys.executable, "scripts/archive-check.py", "--repo", ".", "--prove"], True,
     "a voice archive that has fallen behind the record is the loss he named as the worst one, and the check writes "
     "nothing so it can run every loop"),
    # R8, his rule: do not open something new while the current thing is unfinished. The check is narrow on purpose -
    # a stage that is unfinished WITH a live lane is work in progress, and a stage blocked on a decision of his is not
    # idle - because a check that reds those is a red everyone learns to ignore, which is where 2026-12-15 started.
    ("r8-idle-programme", [sys.executable, "scripts/check-r8-idle-programme.py", "--repo", ".", "--check"], True,
     "a programme whose current stage declares an artefact that is not in the tree, with no live agent carrying it, is "
     "the shape R8 exists for: nothing is happening on it and nobody is on it while lanes are opened elsewhere"),
    ("assign-loop", [sys.executable, "scripts/assign-loop.py", "--repo", ".", "--check"], True,
     "a lane idle with the queue non-empty is the night ending with agents idle and the queue full, which is the "
     "outcome he named on 2026-12-09 and again in voice 87371376; it also refuses a task whose benchmark a measurement "
     "of zero would satisfy, because a task a dead repository can pass reports green on work nobody did"),
    ("swallow", [sys.executable, "scripts/swallow.py", "--feed", "_shared", "--baseline",
                 "scripts/swallow-baseline.json", "--prove", "--fail-on-guarded"], True,
     "a step whose failure does not fail the run is how an absent tool becomes a green run, and the number can only "
     "go down if something counts it"),
    # The owner's ruling, 2026-12-09 19:04 (relayed by main): a target with no recon file should not read as ready for a
    # hunt path, and the honest answer to "why did a hunt start without recon" is a gate, not a habit. The rule: a
    # programme that holds an `ATTACK-PLAN.md` owes one dated run page at `programmes/<slug>/recon/<date>-<source>.md`.
    # Debt treatment, his instruction the same evening: the five that predate the rule are named with the recon files
    # they hold rather than red, and the debt line is the block. A target that enters from now is held to the rule from
    # its first day, and `--prove` plants each refusal so a rule change that stops refusing turns this red.
    ("target-recon", [sys.executable, "scripts/target-recon.py", "--repo", ".", "--strict"], True,
     "a hunt path on a target with no recon record is a habit, and the record is a dated run page per source"),
    # One file per day, every decision with the commit or the message it came from and a reason. The day is the
    # newest commit's committer date, not the clock: a gate that reds at midnight refuses a push nobody made stale.
    # The owner's rule, 2026-12-09: the lifecycle is a fixed base, customised per target, and per target it is
    # derived, not rebuilt. The failure he named is a document that gets built and then stops being read, while the
    # next target gets a fresh one that repeats the base. `_knowledge/METHOD.md` names its own per-target ledger,
    # `_knowledge/targets/<target>/PIPELINE.md`, so this gate reads the path the base names rather than inventing a
    # second taxonomy. Two structural refusals: an instance that carries the stages and never names the base, and a
    # section that is mostly the base's own words. --prove runs the planted copy, the planted rebuild, the control
    # and an empty tree first, so a rule change that stops refusing turns this red instead of quietly passing.
    ("method-instance", [sys.executable, "scripts/method-instance.py", "--repo", ".", "--prove"], True,
     "a per-target lifecycle that restates the base stops tracking it the day the base moves, and still reads as "
     "current"),
    ("daily-file", [sys.executable, "scripts/daily-file.py", "--repo", ".", "--strict"], True,
     "a day with no decisions file is a day whose state nobody can explain the next morning"),
    # Found by the external-programmes lane on 2026-12-09: programmes/perlego/ carried no SCOPE.md, no
    # EXCLUSIONS.md and no LIFECYCLE.md, so a queue row pointed at files that were not there. The refusal is on
    # the directory, not the row. 33 of 34 directories owe at least one of the three today and are named debt in
    # scripts/programme_files_allow.txt, printed on every run.
    ("programme-files", [sys.executable, "scripts/programme-files.py", "--repo", ".", "--strict"], True,
     "a programme directory with no scope, exclusions or lifecycle file is a programme nobody can work from"),
    # The clause-quote and register-length check, 2026-12-10. Two lanes stopped on a programme's own eligibility
    # rule the same night, and one of them had the answer in the folder it was reading: `programmes/swisscom/
    # EXCLUSIONS.md` quotes rule 5.4.11.8 and draws one conclusion from it, `programmes/swisscom/STATE.md` cites the
    # same rule and draws the other, and nothing compared them. A script cannot adjudicate a clause, so this refuses
    # the duplicate statement instead: an id may be cited anywhere, its effect is stated in the register and nowhere
    # else. It also prints every register shorter than the audit's published count, so a programme that cannot answer
    # an eligibility question says so in the folder a lane works in rather than in an audit nobody opens.
    ("exclusion-quotes", [sys.executable, "scripts/exclusion-quotes.py", "--repo", ".", "--prove"], True,
     "a clause stated twice in one programme folder is two conclusions a lane can be confident in, and only one of "
     "them can be the register's"),
    # The hop the OVHcloud trace broke on: an attempt with a verdict, a map row and a primitive row, and no row in the
    # one file that says what is dead. programme-files above checks the file exists; this checks the attempt is in it.
    ("lifecycle-rows", [sys.executable, "scripts/lifecycle-rows.py", "--repo", "."], True,
     "an attempt its programme's LIFECYCLE.md does not name is work whose state nobody can read"),
    # The other half of the same hop: scope-gate printed `no programme record yet (no STATE.md, so no ledger is
    # generated; an open gap, not a pass): doit, ovhcloud`, so a gate that refuses a ledger row had no ledger to read
    # on either target. A programme with a scope and no record is a target nothing protects.
    ("programme-records", [sys.executable, "scripts/programme-records.py", "--repo", "."], True,
     "a programme with a scope and no STATE.md compiles no ledger, so scope-gate cannot judge its hosts"),
    ("bind", [sys.executable, "scripts/zt_bind.py", "--repo", ".", "--strict", "--prove"], True,
     "an attempt with no map row and no primitive is an attempt at nothing"),
    # --fail-on-stale is the only thing that reports a register older than STALE_DAYS; nothing passed
    # it, so the check existed and never ran.
    ("queue-ahead", [sys.executable, "scripts/ahead.py", "--fail-on-stale"], True,
     "a queue row that cannot pass its own claim is not ready to file"),
    # The duplicate gate ran in .github/workflows/harness.yml and nowhere else, so the loop a lane runs
    # locally was green on a candidate carrying no duplicate check, and the harness only runs when someone
    # dispatches it. Rule 2 of the README is the rule this estate loses the most to, so it sits here beside
    # the queue gate: ahead.py refuses a `ready` row with no check in its draft folder, and this refuses a
    # report anywhere in the tree with no check beside it.
    # `--allow-own-record-gap` is on deliberately (main's ruling, 2026-12-09 11:02): nine DUPECHECK.md files in the
    # tree give the disclosed column and no own-record line, and only the lane that ran each check knows what its own
    # grep returned. The gap is printed on every run rather than made a red the whole loop inherits, and the nine are
    # owed own-record lines named in STATE-NOW.md. Remove the flag when the ninth line is written.
    ("dupe-gate", [sys.executable, "scripts/dupe_gate.py", "--check", "--allow-own-record-gap"], True,
     "a report with no duplicate check beside it is a filing a programme may already have answered"),
    # A record that names another file is a second copy of that file's fact, and the copies drift: four did on
    # 2026-12-11, each true when written and false when read. It was a command nobody remembered to run until now,
    # which is the standing this loop exists to end.
    ("committer-gate", [sys.executable, "scripts/committer-gate.py", "--repo", "."], True,
     "a commit written through the GitHub web editor says so, or his name sits on work he did not write and nothing "
     "in the commit says otherwise"),
    ("ahead-drift", [sys.executable, "scripts/ahead.py", "--check", "--fail-on-stale"], True,
     "the estate's headline number is written by the instrument that computes it, or the page a lane quotes is a "
     "hand-copied number nobody rebuilt"),
    ("record-claims", [sys.executable, "scripts/record-claims.py", "--repo", "."], True,
     "a record that says what another file says is checked against that file, or the page a reader trusts has drifted"),
    # Added 2026-12-15, after the four buckets closed the 207-module inventory by hand: a module in `scripts/`
    # with no dated evidence row is a file that exists, and "the file exists" is the reading that cost this estate
    # a month. Blocking, with the modules the buckets have not covered yet named in
    # `scripts/module-evidence-baseline.txt` and printed as debt on every run - a baseline that cannot shrink is
    # refused by the gate itself (M5), and `--strict` refuses any entry at all on the day the last bucket lands.
    ("module-evidence", [sys.executable, "scripts/module-evidence-gate.py", "--repo", ".", "--prove"], True,
     "a module may not exist without a dated evidence row: the file existing is not evidence, and a commit that "
     "touches it is not a landing"),
    # Rule 66: the bounty never stops, including on a day spent fixing the estate. Advisory because
    # the rule asks for a visible finding a lane answers, not for a red build between a target and a report.
    # Both of these run in .github/workflows/harness.yml and were missing here, so the loop a lane runs
    # locally could be green while CI was red on a credential or a committed conflict marker.
    ("secret-scan", [sys.executable, "scripts/secret_scan.py", "--repo", ".", "--history"], True,
     "a credential in a tracked file is on the path to every report that follows it, and one that was committed and "
     "then deleted is still a credential that leaked: --history reads the added lines of every commit, so the gate "
     "answers the question the tree cannot. A shallow checkout exits 2 rather than reporting a history it never read"),
    ("conflict-scan", [sys.executable, "scripts/conflict_scan.py", "--repo", "."], True,
     "a conflict marker means a merge was committed unresolved"),
    ("evidence-header", [sys.executable, "scripts/evidence_header.py", "--repo", "."], True,
     "an evidence file with no map row and no primitive is a lane working off the record"),
    # The join between KNOWLEDGE's status claims and the LIFECYCLE rows they cite, from the lifecycle lane.
    # It went in beside evidence-header because a lane reading its own record should meet both in one list.
    # Wrapped rather than called directly, so it covers every programme holding both tables and not only the
    # one that had them on the day it was wired. Its own limits, kept in the line rather than papered over:
    # it strips parentheticals, so a claim made only inside brackets is invisible to it, and it prints both
    # cells because it cannot say which side is right - the row wins.
    # Five times in one day a lane file said an item was blocked, open or unmeasured after the register had closed it,
    # because the closing measurement lands in another file and nothing read the two against each other. It works on
    # codes, never on prose: a gate that greps for "blocked on" fires on every honest sentence and gets switched off.
    # A code it cannot resolve is debt and is reported, not failed, and an undated pair is ambiguous and passes.
    ("lane-register-join", [sys.executable, "scripts/lane-register-join.py", "--repo", "."], True,
     "a lane file that calls an item blocked or open after the register closed it sends the next lane to a dead end"),
    ("knowledge-join", [sys.executable, "scripts/knowledge-join-gate.py", "--repo", ".", "--prove"], True,
     "a KNOWLEDGE status claim that disagrees with the row it cites sends a lane to a dead end that is not "
     "dead; it cannot see a claim made only inside brackets, and it prints both cells rather than judging "
     "which is right"),
    ("attempt-boundary", [sys.executable, "scripts/attempt-cite.py", "--repo", ".", "--prove-and-check"], False,
     "every attempt must cite an estate reference. This row ran `--boundary-advisory` until 2026-12-16 - a mode that prints "
     "the boundary: field and exits 0 by design, so it could not refuse anything and gate-modes refused the row for it. The "
     "loop now runs the mode that carries the refusal; `--boundary-advisory` is run by hand for the count"),
    ("scorecard", [sys.executable, "scripts/scorecard.py", "--repo", ".", "--prove"], False,
     "advisory: the seven stages of GOALS.md printed from the record. It refuses nothing, because a scorecard that went "
     "red while stages 5 to 7 are zero would fail every push for a fact no push can change - the number is the point, "
     "and it belongs in the log where it can be read"),
    ("bounty-cadence", [sys.executable, "scripts/bounty-cadence.py", "--repo", ".", "--prove"], False,
     "advisory: a live programme with no bounty work since the start of the working day"),
    ("measure", [sys.executable, "scripts/zt_measure.py", "--repo", ".", "--prove"], False,
     "advisory: it reports the three numbers, and nothing downstream reads it yet"),
    # --report exits 0 whatever it finds, so as a gate it could not say no; --gate is the same run
    # with the exit code wired to the failures. It is 0 today with L9 grandfathered as recorded debt.
    ("knowledge-catalogue", [sys.executable, "scripts/knowledge-catalogue.py", "--repo", ".", "--check", "--prove"], True,
     "a catalogue that no longer matches the rows it indexes sends a lane to a row that has moved, and a lane "
     "with no index cites nothing because it could not find what to cite"),
    # Twelve class files named 22 of the 68 class-axis rows on 2026-12-09, and the biggest families were the
    # least linked: BUSINESS-LOGIC two of its fifteen, IDOR-ADMIN four of sixteen, ANON-READ none at all though
    # its subject is C64 and C65. A lane reads a class file, not the axis, so the rows a family ranks were
    # unreachable from the file that teaches the family. The block in each class file is generated from the axis,
    # and this refuses one that is missing or stale, a row claimed twice, and a row that is neither claimed nor
    # listed as unclaimed - so the rows nothing reaches stay a printed count instead of an implication.
    ("knowledge-class-axis", [sys.executable, "scripts/knowledge-class-axis.py", "--repo", ".", "--check", "--prove"], True,
     "a class file that does not point at its family's class-axis rows leaves a lane working the technique it "
     "remembers instead of the one the library ranks; the block is generated, so a stale one is a row that moved "
     "and nobody regenerated"),
    ("knowledge-anchors", [sys.executable, "scripts/knowledge-lint.py", "--repo", ".", "--gate"], True,
     "advisory until the backfill lands: 54 rows still carry no anchor"),
    # The return edge. A run's outcome is written into the row's `Tested against` cell, and the row's `Result` cell,
    # which is where a reader looks and where every counter looks, is left empty or still asserts the primitive holds.
    # The counters read filled cells and never the sign, so a class refuted five times reads as five measurements with
    # its shape and reach unchanged. This refuses a signed evidence cell that its own row's `Result` does not carry.
    # The rows it refuses today are listed in AUDIT-records.md and left failing: the repair is each row's own sentence,
    # and a gate that reds on a debt nobody has paid is still the number the debt is measured by.
    ("knowledge-sign", [sys.executable, "scripts/knowledge-sign.py", "--repo", ".", "--check", "--prove"], True,
     "a refuted row that still reads as a measurement is the library telling itself it knows more than it does; the "
     "sign lives in the evidence cell and nothing read it"),
    # The knowledge measurement was run by hand and nothing reached it: on 2026-12-09 it held 22 measurements
    # across the class files and neither a gate nor a workflow ran the scoreboard, so a number nobody was
    # obliged to produce could age in place for as long as nobody looked. This refuses a scoreboard that is
    # absent, that carries no date, that is older than its own seven-day bar, or that states a count the cells
    # no longer support. It does not judge how many classes carry a measurement: that is a finding a lane
    # answers, and a gate that red on it would be a bar moved by work not done.
    ("knowledge-measure", [sys.executable, "scripts/knowledge-scoreboard.py", "--repo", ".", "--check"], True,
     "a measurement a person has to remember to run is a number that goes stale in place; this refuses one that "
     "is absent, undated, past its bar, or that disagrees with the cells it counts"),
    # The mirror drifted from the library twice inside an hour on 2026-12-07 and both times only a person
    # noticed. This runs sync-knowledge in --check mode, which never writes, and prints the drifted file
    # with the first line that differs. It does not sync: the sync rewrites files other lanes own.
    # It is red in a runner with no mirror checkout and no MIRROR_TOKEN, and says "not measurable" rather
    # than reporting a mirror it could not read.
    # A Shape cell that states a payload its capture does not carry sends a lane at a request nobody printed; the
    # check existed since 2026-12-09 and exited 0 whatever it found, so nothing read it as a refusal.
    ("payload-presence", [sys.executable, "scripts/payload-presence-check.py"], True,
     "a row stating a payload no capture it cites carries is a lane sending a request the source never printed, and "
     "the class closes as a false negative"),
    ("knowledge-sync", [sys.executable, "scripts/knowledge-sync-check.py", "--repo", "."], True,
     "the mirror drifted twice in an hour and only a person caught it; this reports the drift, it never syncs"),
    # The memory's one-page state file, judged by the memory lane's own check in the other repository. The
    # owner told main tonight that the memory exists and is not read; a check that fires on its own is the
    # only version of that promise that survives anyone forgetting it. Not copied here: this calls theirs.
    # A run that reached a third-party host without naming its links or its scope. The incident this closes:
    # a default run started at the chain's fetch link on 2026-12-08 and rewrote three programmes'
    # subdomains.txt before it was stopped. The runner no longer starts there; this refuses a state file that
    # says one did.
    ("harness-scope", [sys.executable, "scripts/harness-scope-gate.py", "--repo", "."], True,
     "a run that contacted third-party hosts without naming its links and its scope is a red, not a note"),
    ("state-now", [sys.executable, "scripts/state-now-gate.py", "--repo", "."], True,
     "a state file that has gone stale, long or incomplete is a memory nobody is reading; this gate covers the"
     " landing rule and the file's shape, and it does not evaluate lane health - it hands the checker one line"
     " per lane, with the bar that lane's own alarm column in `_shared/AGENT-TASKS.md` states, so a bar is a"
     " decision made in one place and not a copy; a lane the table marks dormant carries no bar"),
    # The ingest tree is a register of what the outside world said and when. It carries a hash per record and a
    # cadence per source, so a snapshot that has aged past its cadence is refused rather than read as current. Its
    # own check, not a copy: check.py --selftest plants a 48-hour-old snapshot and a tampered record and refuses both.
    ("ingest-fresh", [sys.executable, "_ingest/check.py", "--check"], True,
     "a snapshot past its cadence is a register that reads current and is not"),
    # The other way a register lies: a fetch that comes back short does not fail, it replaces a platform's whole
    # programme list with the smaller file, and the board regenerates cleanly on top of it. On 2026-12-09 a one-row
    # intigriti snapshot cut that platform from 138 rows to 1 and the board from 188 rows to 51, and a person reading
    # the counts caught it rather than a gate. Its seeded case writes a newer snapshot holding half the rows.
    ("snapshot-shrink", [sys.executable, "scripts/snapshot-shrink.py", "--repo", ".", "--prove"], True,
     "a snapshot more than a tenth smaller than the last one replaces a platform with the smaller file and reads as "
     "a shorter programme list"),
    # The permanent task table, as two questions with two rows, because one exit code cannot answer both.
    #
    # The first is a refusal: a row that cannot be measured or cannot return - no benchmark, a benchmark that
    # counts activity, a `brings-back` cell that names a mood, a `condition:` with no checker, an agent the lane
    # registry does not carry. That is a table that lies about what it holds, so it refuses the push. It reads the
    # last-move column from git rather than from a cell, and --prove derives the last move, the mechanism shapes
    # and the roster's own age in a throwaway tree rather than trusting the tree it is judging.
    ("agent-table", [sys.executable, "scripts/agent-table.py", "--repo", ".", "--strict", "--prove"], True,
     "a lane registry that names an agent the registry does not carry, or a lane with no row, is a board that reads "
     "green while nobody is on it"),
    # The second is the red rows: a lane with nothing that brings it back, an agent the live roster does not carry,
    # a scheduled agent with no row, a lane over its own alarm. Advisory on purpose, and not silent: the gate line
    # of every push carries the count and `_shared/ALARMS.md` names each lane with where it returns to, so main
    # reports them to him. `--block-on-alarms` is the one-word change to make a lane going quiet stop a push, and
    # it is not the default because twelve red lanes on 2026-12-09 would have frozen every other lane's work on a
    # fix that belongs to main: naming an owner, or finishing the lane with its commit.
    ("agent-alarms", [sys.executable, "scripts/agent-table.py", "--repo", ".", "--alarms-only"], False,
     "a lane that has stopped - no mechanism, no agent, or nothing moved inside its own alarm - has to be seen on "
     "every push, and a red row that refuses nothing is still a red row"),
    # And the table's own seeded cases, because a selftest no gate runs is a document: this one had been failing
    # ten of its ten cases since the `brings-back` column landed and nothing noticed.
    ("agent-table-selftest", [sys.executable, "scripts/agent-table-selftest.py"], True,
     "a table gate whose own cases nobody runs is a green line about a check that does not happen"),
    # His words, three times, and the estate kept doing the opposite: the day is exactly two targets and no hop
    # (2026-12-09 19:59:05 «شغل النهارده نودلج هارنس اتنين تارجت هانت فقط طول اليوم», 2026-12-09 08:37, and
    # 2026-12-07 05:14:31 «انت نقلت بس في ساعاتين يجي في خمسه تاجرتس»). `_shared/PLAN.md` Part two names the
    # targets and the attempt files say what the day did; this refuses the difference rather than a report on it.
    ("day-scope", [sys.executable, "scripts/day-scope.py", "--repo", ".", "--prove"], True,
     "a day planned on two targets that ran on eleven is the hop he named, and the plan is not the record of it"),
    # `_shared/HIS-RULINGS.md` row 11 names this check as missing and assigns it to the harness lane: an attempt
    # that closes a path in minutes with no negative written. The rule is his (2026-12-07 02:55:54, 2026-12-09
    # 03:03:19 and 08:37:05); the backlog before 2026-12-10 is counted and printed, not refused, so the rule
    # stops the next one instead of red-ing every lane on the day it lands.
    ("attempt-cite", [sys.executable, "scripts/attempt-cite.py", "--repo", ".", "--prove-and-check"], True,
     "an attempt that cites nothing the estate built is a page of prose about the internet: on 2026-12-10, 38 of 45 "
     "attempts cited no tool that ran, no prior report and no recon artifact, so the gate that accepted them measured "
     "that a file exists"),
    ("attempt-depth", [sys.executable, "scripts/attempt-depth.py", "--repo", ".", "--prove"], True,
     "an attempt that closes a path in minutes and writes no negative is the shallow hunt he has named three times"),
    # A programme's header is what the index, the board and a lane read first. okx read `tier: live` while its
    # own section 0 said closed NO-GO, which is how the estate contradicted him on web3 without deciding to.
    ("programme-tier", [sys.executable, "scripts/programme-tier.py", "--repo", ".", "--prove"], True,
     "a tier line that disagrees with the programme's own record is a target that reads as open and is finished"),
    # The pipeline gate reads one file in the BugBountyCI checkout; the estate's record is programmes/*/scope.json.
    # Nothing compared them, and the split was real: 20 programmes in the records named hosts the authority refused,
    # and inside the approved set 16 enabled patterns were named by no record. The authority is generated from the
    # records now; this is the gate that stops them drifting again.
    ("scope-authority", [sys.executable, "scripts/scope-authority.py", "--repo", ".", "--prove"], True,
     "two scope files in two repositories, both claiming to be the authority, with nothing comparing them - a lane "
     "told to work a target from the record is refused at the pipeline's first gate and nobody finds out until the run"),
    # A programme writes its scope twice: the record the board and the pipeline authority are built from, and the
    # prose page a lane reads. On 2026-12-11, 519 hosts across 33 programmes were checked and all of them were named
    # in the prose. This keeps that at zero while it is green, which is the day to add it.
    ("scope-record-consistency", [sys.executable, "scripts/scope-record-consistency.py", "--repo", ".", "--prove"], True,
     "a prose scope page that stops naming a host its record holds is a lane reading a page that disagrees with the "
     "authority, and nothing else in this repo compares the two"),
]


# A gate may exit 2 to say "I could not measure this here" - no input to read, rather than a defect in the tree.
# Only the gates listed here may do it, so an accidental exit 2 anywhere else is still a failure. The state
# records it as `not-measured`, which is neither pass nor fail and never appears in `red`: a reader must not
# mistake "could not compare" for "drift".
UNMEASURED_OK = {"state-now", "sha-cite", "run-register", "knowledge-join", "corpus-guard", "scope-authority",
                 # A checkout with no mirror and no token compares nothing, and its own no-comparison path exits 2 to
                 # say "could not measure" rather than "found drift". Recording that as a failure made a red about this
                 # sandbox read the same as a red about the mirror.
                 "knowledge-sync",
                 "lane-register-join", "operating-rules", "target-analysis", "daily-file", "programme-files",
                 # A tarball with no .git has no ref to resolve the order against, and that is "could not measure".
                 "read-order",
                 # A tree with no attempts has nothing to judge, and that is not a clean tree.
                 "attempt-verdict",
                 # No programmes/ or no register anywhere is nothing to compare, not a clean tree.
                 "exclusion-quotes",
                 # A shallow checkout cannot answer the history question, and a secret gate that reports a history
                 # it never read is the failure this mode exists to stop. The gate says so and exits 2.
                 "secret-scan",
                 # A row in `_SUBMITTED.md` with no report path cannot be duplicate-checked at all: there is
                 # nothing to check. That is "could not measure", not "found a defect", and it is not a pass -
                 # the state records it and the closing line names it on every run.
                 "dupe-gate",
                 # No programmes/_INDEX.md is nothing to compare against a commit. Until 2026-12-15 this gate printed
                 # "nothing to read, and that is not a pass" and then exited 0, which this loop read as a pass: the
                 # correct sentence and the exit code disagreed, and the exit code is what a machine believes.
                 "bounty-cadence"}


def leases_line(root):
    """What the estate's lease register says is held right now, in one line, zero included."""
    script = os.path.join(root, "scripts", "lease.py")
    if not os.path.isfile(script):
        return "leases: not measured - scripts/lease.py is missing, so nothing was counted"
    p = subprocess.run([sys.executable, script, "--repo", root, "--list"], cwd=root,
                       capture_output=True, text=True)
    if p.returncode != 0:
        tail = ((p.stdout or "") + (p.stderr or "")).strip().splitlines()[-1:]
        return f"leases: not measured - lease.py exited {p.returncode} ({tail[0] if tail else 'no output'})"
    lines = (p.stdout or "").strip().splitlines()
    return lines[0] if lines else "leases: not measured - lease.py printed nothing"


def closing_counts(gates, order):
    """Every gate that is not a pass, split the way the closing line has to say it.

    The closing line used to say "every gate in the list is green" whenever nothing was blocking, while an
    advisory gate could print FAIL on the line above it - on 2026-12-09 a clean tree printed corpus-guard FAIL,
    scope-gate FAIL, then "every gate in the list is green, so the push may go". A summary that contradicts its
    own detail makes every green in the list unreadable, so these counts are read from the same records the
    detail lines print, and the closing line names what is not a pass instead of claiming a total.
    """
    passed = [n for n in order if gates.get(n, {}).get("status") == "pass"]
    blocked = [n for n in order if gates.get(n, {}).get("status") == "fail" and gates[n].get("blocking")]
    advisory = [n for n in order if gates.get(n, {}).get("status") == "fail" and not gates[n].get("blocking")]
    unmeasured = [n for n in order if gates.get(n, {}).get("status") == "not-measured"]
    unproven = [n for n in order if gates.get(n, {}).get("status") == "not-proven"]
    unrun = [n for n in order if gates.get(n, {}).get("status") in ("not-run", None)]
    return passed, blocked, advisory, unmeasured, unproven, unrun


def run(argv, root, env=None):
    started = time.time()
    p = subprocess.run(argv, cwd=root, capture_output=True, text=True, env=env)
    out = (p.stdout or "").strip().splitlines()
    err = (p.stderr or "").strip().splitlines()
    tail = (out[-1] if out else (err[-1] if err else ""))[:200]
    return p.returncode, tail, round(time.time() - started, 1)


SELFTEST_ALIAS = {"start-here": "gen-start-here"}

# A gate can be its own case table, and the loop honoured only `--prove` - one spelling of that idea. A script
# whose whole body is planted cases and their refusals is the other, and it read here as "no seeded case for this
# check": `scope-selftest` printed `[UNPROVEN]` on every run while the cases inside `zt_scope_selftest.py` ran on
# that same run and would have exited 1 had one stopped holding. A column that says unproven about a proven gate is
# not a small inaccuracy: a reader who learns to skip it also skips the gates whose greens really are unbroken,
# which is the whole reason the column exists. Each entry names the script that holds the cases, and it counts only
# while the loop's argv still runs that script, so a gate rewired to something else stops claiming its cases.
# The two that are not their own case table are proven by a case in `scripts/zt_selftest.py` instead: `finding-cite`
# has a `--selftest` the loop does not pass (and in `--selftest` it judges no tree), and `scope-gate`'s cases live
# in `scope-gate-selftest.py`, which the loop runs as a separate gate.
OWN_CASES = {
    "link-verdict-selftest": ("link-verdict-selftest.py",
                              "its own argv is the case table: scripts/link-verdict-selftest.py runs control and refusal commands for queue, hunt, report and dupe, and exits 1 if any artifact fails to record the exact verdict"),
    # Seam 7's case table, added 2026-12-15 with the consumer it proves: an absent verdict, a status nobody writes,
    # a verdict that is a list, another link's verdict, a FAIL verdict, and a queue row of a shape the gate cannot
    # read are planted, and the gate must refuse each by name.
    "timeline-band": ("ep5/make_timeline.py",
                      "its own --prove is the case table: series/episodes/ep5/make_timeline.py checks the class's own "
                      "instance (12.38 against a band of 11.5 to 12.0 is outside), a value just inside, the band's "
                      "own edge, and a value with no band declared (unmeasured)"),
    "master-hash": ("master-hash-check.py",
                    "its own --prove is the case table: series/master-hash-check.py plants a sheet that judged the "
                    "file on disk, a sheet from a revision the file no longer has, and a STATE row that no longer "
                    "describes its file, and refuses the last two"),
    "counts-reconcile": ("counts-reconcile.py",
                         "its own --prove is the case table: scripts/counts-reconcile.py plants a part that "
                         "disagrees with its rows, a total that disagrees with its rows, a blocking_red that "
                         "disagrees with the fail rows, a count with no rule, a hunt-stage count carried from an "
                         "older table, a summary whose numbers are not the record's, a lanes_over_three naming an "
                         "item count the table does not hold, and a record with no counts object, and refuses each"),
    "zt-evidence-seam-selftest": ("zt-evidence-seam-selftest.py",
                                  "its own argv is the case table: scripts/zt-evidence-seam-selftest.py plants nine "
                                  "cases - no verdict, a status nobody writes, a verdict that is a list, another "
                                  "link's verdict, a FAIL verdict, a queue row of an unreadable shape, a row too "
                                  "short for its claim cells - and exits 1 the moment one stops being refused"),
    "harness-run-selftest": ("harness-run-selftest.py",
                              "its own argv is the case table: scripts/harness-run-selftest.py seeds the defects "
                              "the runner exists to catch - a control run, exit 0 with nothing written, an empty "
                              "declared artifact, exit 2, a link whose script is absent, a missing credential, an "
                              "undeclared exit 3, a declared unmeasured exit, a run that attempts no link, a "
                              "verdict record that contradicts the run, a --scope that resolves to nothing, and "
                              "one that resolves - and exits 1 the moment one stops being refused"),
    "read-order": ("read-order.py",
                   "its own argv is the case table: scripts/read-order.py --prove builds a throwaway repo and plants the "
                   "three refusals - a path the order names that does not exist, a template that matches nothing, and an "
                   "entry-point document the order omits - then resolves the real tree against origin/main"),
    "scope-authority-selftest": ("scope-authority-selftest.py",
                        "its own argv is the case table: scripts/scope-authority-selftest.py builds a tree per "
                        "case and asserts what the join queues and what the fetcher keeps - a programme with no "
                        "scope statement queues nothing, an object's exclusion wins, the prose fallback is still "
                        "read and named, a fixture run writes under _shared/fixture/, and an excluded host never "
                        "reaches subdomains.txt"),
    "scope-selftest": ("zt_scope_selftest.py",
                       "its own argv is the case table: scripts/zt_scope_selftest.py builds a throwaway tree, runs "
                       "zt_scope.py against it, and exits 1 the moment a case stops holding"),
    "state-facts-selftest": ("gen-state-selftest.py",
                             "its own argv is the case table: scripts/gen-state-selftest.py plants ten cases against "
                             "scripts/gen_state.py in a throwaway tree - a hand-edited line, a missing source, a state "
                             "file with no markers, a fact with no generator, an audit of a record whose generator is "
                             "absent, an anchor naming a commit the tree does not hold, a later commit that still "
                             "checks clean, and the control where every record has a generator - and exits 1 the moment "
                             "one stops holding"),
    "scope-gate-selftest": ("scope-gate-selftest.py",
                            "its own argv is the case table: scripts/scope-gate-selftest.py plants each case against "
                            "scope-gate.py and exits 1 the moment one stops holding"),
    # Found by the sweep on 2026-12-09, not by a red: this script is a case table with thirteen labelled cases
    # over the verdict compiler, and it printed `[UNPROVEN]` on every run because it was missing from this map -
    # the same defect the two entries above were added for, one file further along.
    "scope-verdict-selftest": ("scope-verdict-selftest.py",
                               "its own argv is the case table: scripts/scope-verdict-selftest.py runs thirteen "
                               "labelled cases over the verdict compiler - a reason outside the closed vocabulary, a "
                               "verdict for a row the ledger does not carry, a prose quote that does not name its "
                               "host - and exits 1 the moment one stops holding"),
}


def proof_map(root):
    """gate -> (proven, note), read from the selftest's own record, plus the selftest's findings and any error.

    A gate whose failure path nobody has ever seen is not evidence. This map says which greens are
    proven - a seeded defect turned the gate red - and which are only unbroken. It is derived from
    zt_selftest every run rather than written by hand here, because a hand-written claim about a
    check drifts the same way the check does.

    The error carries the selftest's own last stderr line, because "could not be read (JSONDecodeError)" names the
    symptom and hides the cause: on 2026-12-10 the cause was one root file the stage did not list, and it printed
    that sentence to a stderr nobody read while all 70 rows went UNPROVEN.
    """
    p = None
    try:
        # The selftest runs its own temporary repositories and its own pushes. Inherited GIT_* variables point it at
        # this tree instead: under the pre-push hook that lost its push-base case, the JSON went unreadable, and every
        # gate dropped to NOT-PROVEN while the push went through the hook. The selftest gets a clean git environment.
        selftest_env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        p = subprocess.run([sys.executable, "scripts/zt_selftest.py", "--repo", ".", "--json"],
                           cwd=root, capture_output=True, text=True, timeout=300, env=selftest_env)
        try:
            d = json.loads(p.stdout)
        except json.JSONDecodeError:
            # A line of prose in front of the document must not cost every gate its proof. zt_selftest keeps stdout
            # clean now (in --json its diagnosis goes to stderr); this keeps the loop reading if anything else ever
            # writes there, which is what turned one failing case into 70 NOT-PROVEN rows on 2026-12-10. It is not
            # silent: what was skipped is named on stderr, and a document that still does not parse raises below.
            cut = (p.stdout or "").find("\n{")
            if cut < 0:
                raise
            print("proof_map: %d byte(s) of text sat in front of the selftest's JSON document; read from its "
                  "opening brace instead of losing every row's proof" % cut, file=sys.stderr)
            d = json.loads(p.stdout[cut + 1:])
    except Exception as exc:                                   # metadata, never fatal to the loop
        tail = ""
        try:
            tail = ((p.stderr or "").strip().splitlines() or [""])[-1][:240]
        except Exception:
            tail = ""
        # four values, always: the caller unpacks four, and a three-value return here turned a readable selftest
        # failure into a ValueError that refused every push with a traceback instead of a sentence (2026-12-11).
        return {}, f"the selftest could not be read ({type(exc).__name__})" + (f": {tail}" if tail else ""), [], 0
    out = {}
    for r in d.get("results", []):
        out[r["gate"]] = (bool(r.get("refused")),
                          f"its seeded case in scripts/zt_selftest.py refused: {r.get('seeded', '')}")
    for name, why in (d.get("uncovered") or {}).items():
        out[name] = (False, why)
    # A gate that runs its own refusal cases before the tree is proven by them: if a case stops refusing, the
    # gate exits non-zero and the loop goes red. That is the same evidence a seeded selftest case gives, and it
    # is stronger than a column that reads "unproven" because the case happens to live in the gate.
    for name, cmd, *_ in GATES:
        if "--prove" in cmd and name not in out:
            out[name] = (True, "its own refusal cases run inside the gate (--prove), so a rule change that "
                               "stops refusing turns it red")
    # The same evidence for a gate that is itself the case run, checked against the loop's own argv so the entry
    # cannot outlive the wiring it describes.
    for name, (script, why) in OWN_CASES.items():
        if name in out:
            continue
        cmd = next((c for n, c, *_ in GATES if n == name), [])
        if not any(os.path.basename(str(part)) == script for part in cmd):
            out[name] = (False, "the rule that proves this gate by its own cases names %s, and the loop no longer "
                                "runs it" % script)
            continue
        out[name] = (True, why)
    # How many gates the suite actually reported, so the loop can tell "this gate has no case" from "this run's
    # suite did not reach this gate". On 2026-12-10 the loop printed "no seeded case for this check" against
    # `state-now-direct` while `zt_selftest.py --case state-now-direct` reported it PASS on the same commit: the
    # case existed and proved the gate, and the line said the opposite. A reader who learns to skip that line also
    # skips the gates whose greens really are unbroken, so the two states get two sentences.
    return out, "", list(d.get("findings") or []), len(d.get("results") or [])


CAPTURE_ON_FAIL = {"sha-cite"}
GATE_LOG = os.path.join(tempfile.gettempdir(), "gate-log")


def capture_failure(root, name, cmd, rc, env):
    """Write what a failing gate actually saw, so the next red comes with evidence instead of a memory.

    The file holds the exit code, the full stdout and stderr of one fresh run of the same command, the commit the
    tree is on, and the fixture directories the check leaves behind. It is written under /tmp/gate-log rather than
    into the tree: a capture in the tree would make the worktree dirty and stop the push it exists to explain.
    """
    os.makedirs(GATE_LOG, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
    path = os.path.join(GATE_LOG, "%s-%s.log" % (name, stamp))
    try:
        head = subprocess.run(["git", "-C", root, "rev-parse", "HEAD"], capture_output=True, text=True, timeout=30)
        out = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=300, env=env)
        fixtures = sorted(glob.glob(os.path.join(tempfile.gettempdir(), "%s-prove-*" % name.split("-")[0])))
        with open(path, "w", encoding="utf-8") as f:
            f.write("gate: %s\ncommand: %s\nfirst exit code: %s\ncommit: %s\nwhen: %s\n"
                    % (name, " ".join(cmd), rc, head.stdout.strip(), datetime.datetime.now().isoformat()))
            f.write("\n--- re-run exit code: %s\n" % out.returncode)
            f.write("\n--- stdout ---\n%s\n--- stderr ---\n%s\n" % (out.stdout, out.stderr))
            f.write("\n--- fixture directories left behind ---\n%s\n" % ("\n".join(fixtures) or "none"))
    except Exception as error:  # a capture that cannot be written must not become the failure
        return "could not capture: %s" % error
    return path


def red_segment(red, quiet):
    """The text after `Red:` in the state file. The word none is impossible when anything is wrong.

    On 2026-12-09 the audit read a state file whose Red segment said "none" while an advisory gate had failed and
    another gate had never been measured. The names were in a second sentence, so the first sentence - the one a
    reader and `self-claims` both read - said the run was clean. Main ruled at 22:19: the advisory failure and the
    unmeasured gate must be named in the same sentence that reports the reds, and the word none must be impossible
    when either exists. So: a blocking red names itself; no blocking red but something else wrong says so in words
    that cannot be read as clean; and "none" is left for the one case where it is true.
    """
    if red:
        return ", ".join(red)
    if quiet:
        return "no blocking red, and the run is not clean"
    return "none"


def self_proved(argv, ok):
    """A gate whose own argv carries `--prove` runs its planted cases inside itself, so its exit code is the proof.

    The proof map reads one document - `zt_selftest.py --json` - and that document carries the cases zt_selftest
    plants, not the cases each gate runs for itself. On 2026-12-16 that made 41 gates that prove themselves on every
    push read as `[UNPROVEN: no seeded case for this check]`, including gates whose fail-mode entry in gate-modes.py
    says in as many words that their planted cases are the only tree-level mode they have. A gate that ran its cases
    and passed has been shown to refuse; a gate that ran them and failed is red, and nothing is recorded proven for
    it here - the `ok` is the whole point, and the case below pins both directions.
    """
    return bool(ok) and "--prove" in list(argv)


SELF_PROOF_NOTE = ("its own `--prove` case table ran inside this gate and held (the proof map reads zt_selftest's "
                   "document only, and that document does not carry this gate's cases)")


def prove_self_proof():
    """Cases for `self_proved`: the rule is only worth anything if both directions are pinned."""
    cases = [
        ("a gate that ran its own cases and passed is proven", ["x.py", "--prove"], True, True),
        ("a gate that ran its own cases and failed is not proven", ["x.py", "--prove"], False, False),
        ("a gate with no --prove is not proven by passing", ["x.py", "--check"], True, False),
        ("a bare argv cannot claim a proof", [], True, False),
    ]
    failed = 0
    for name, argv, ok, want in cases:
        got = self_proved(argv, ok)
        if got != want:
            failed += 1
            print("FAIL  %s: self_proved(%r, %r) = %r, wanted %r" % (name, argv, ok, got, want))
        else:
            print("ok    %s" % name)
    print("\nself-proof: %d of %d case(s) behaved" % (len(cases) - failed, len(cases)))
    return 1 if failed else 0


def prove_red_segment():
    """Seeded cases for the Red segment: each is a state this line must not describe as clean."""
    cases = [
        ("a blocking red names itself", ["attempt-gate"], [], "attempt-gate"),
        ("no blocking red and nothing else wrong may say none", [], [], "none"),
        ("an advisory failure with no blocking red may not say none", [], ["1 advisory gate(s) FAIL (corpus-guard)"],
         "not clean"),
        ("an unmeasured gate with no blocking red may not say none", [], ["1 gate(s) not measured (push-base)"],
         "not clean"),
        ("a blocking red does not swallow the advisory failure", ["attempt-gate"],
         ["1 advisory gate(s) FAIL (corpus-guard)"], "attempt-gate"),
    ]
    held = 0
    for name, red, quiet, want in cases:
        got = red_segment(red, quiet)
        ok = (want in got) and not (want != "none" and got.strip() == "none")
        if want == "none":
            ok = got == "none"
        held += 1 if ok else 0
        print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  (got %r)" % got))
    print("gate-loop/red-segment  prove  %d/%d cases hold" % (held, len(cases)))
    return 0 if held == len(cases) else 1



def red_at_base(names, base_ref):
    """Which of these gates are already red at `base_ref`, measured in a throwaway worktree of it.

    A gate that is red at the base commit is estate debt the pushing lane did not create. Until 2026-12-12 the
    pre-push hook refused every push while any blocking gate was red, so two reds nobody in this lane could fix
    (target-methodology's open problems, target-recon's owed run pages) held back a commit that touched neither -
    and a hook that blocks every push while the estate is red is how the branch falls behind. That is the same
    class as a stage reading absence as a pass: the refusal stopped meaning "this push is bad".

    So the base is measured rather than assumed. Only the gates that are red here are re-run there, so the cost is
    the red gates and not a second full loop. A gate green at the base and red here is this push's own red and
    still refuses. Returns (red_names, "") or (None, reason) when the base could not be measured, because an
    unmeasured baseline is not a pass either.
    """
    cmds = {n: c for n, c, *_ in GATES}
    tmp = tempfile.mkdtemp(prefix="zt-base-")
    wt = os.path.join(tmp, "wt")
    try:
        add = subprocess.run(["git", "worktree", "add", "--detach", wt, base_ref],
                             capture_output=True, text=True)
        if add.returncode != 0:
            return None, (add.stderr or add.stdout).strip().splitlines()[-1][:200] if (add.stderr or add.stdout).strip() else "git worktree add failed"
        red = []
        for n in names:
            cmd = cmds.get(n)
            if not cmd:
                return None, f"{n} is not in this loop's gate list"
            # A gate that does not exist at the base commit has no inheritance to claim. Running the head's command
            # in the base worktree used to make its absent script exit 2, and that missing file read as a red, so a
            # gate could never block the one push that introduces it. Found on 2026-12-15 by the harness bucket:
            # module-evidence was new, red at the head, and reported as "already red at origin/main".
            script = next((a for a in cmd[1:] if isinstance(a, str) and a.endswith(".py")), None)
            if script and not os.path.isfile(os.path.join(wt, script)):
                continue
            r = subprocess.run(cmd, cwd=wt, capture_output=True, text=True)
            if r.returncode != 0:
                red.append(n)
        return red, ""
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", wt], capture_output=True, text=True)
        shutil.rmtree(tmp, ignore_errors=True)


def prove_base_inheritance():
    """The case the inheritance rule was missing: a gate that does not exist at the base has nothing to inherit.

    Found on 2026-12-15 while landing the harness bucket. `module-evidence` was added by that branch, went red at the
    head because one module had no evidence row, and the loop reported it as "already red at origin/main ... inherited".
    It could not have been: the gate did not exist there. What happened is that `red_at_base` ran the head's command
    inside the base worktree, the script was not in that tree, python exited 2 for the missing file, and the missing
    file read as a red. A gate absent at the base could therefore never block the one push that introduces it, which
    is backwards: the stronger the gate, the more reliably it would be waved through.

    The two cases here are a control and the defect, on a throwaway repository:
      absent-at-base-is-not-inherited   a gate whose script is not in the base commit is not inherited
      red-at-base-is-inherited          a gate that is red in the base commit is still inherited
    """
    global GATES
    cases = []
    tmp = tempfile.mkdtemp(prefix="zt-base-prove-")
    try:
        def sh(*args):
            return subprocess.run(args, cwd=tmp, capture_output=True, text=True)
        sh("git", "init", "-q", "-b", "main")
        sh("git", "config", "user.email", "case@instinct.invalid")
        sh("git", "config", "user.name", "case")
        os.makedirs(os.path.join(tmp, "scripts"))
        open(os.path.join(tmp, "scripts", "oldgate.py"), "w").write("import sys\nsys.exit(1)\n")
        open(os.path.join(tmp, "a.txt"), "w").write("base\n")
        sh("git", "add", "-A")
        sh("git", "commit", "-q", "-m", "base: the old gate exists and is red here")
        base = sh("git", "rev-parse", "HEAD").stdout.strip()
        open(os.path.join(tmp, "scripts", "newgate.py"), "w").write("import sys\nsys.exit(1)\n")
        sh("git", "add", "-A")
        sh("git", "commit", "-q", "-m", "head: a new gate lands, and it is red")

        saved = GATES
        here = os.getcwd()
        GATES = [("newgate", [sys.executable, "scripts/newgate.py"], True, "planted: absent at the base"),
                 ("oldgate", [sys.executable, "scripts/oldgate.py"], True, "planted: red at the base")]
        try:
            os.chdir(tmp)                      # red_at_base adds its worktree from the cwd, as the loop calls it
            red, why = red_at_base(["newgate", "oldgate"], base)
        finally:
            os.chdir(here)
            GATES = saved
        if red is None:
            print("FAIL  absent-at-base-is-not-inherited  the base could not be measured: %s" % why)
            print("FAIL  red-at-base-is-inherited  the base could not be measured: %s" % why)
            return 1
        cases.append(("absent-at-base-is-not-inherited", "newgate" not in red,
                      "red at base reads %r" % (red,)))
        cases.append(("red-at-base-is-inherited", "oldgate" in red,
                      "red at base reads %r" % (red,)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    held = 0
    for name, ok, detail in cases:
        held += 1 if ok else 0
        print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  (" + detail + ")"))
    print("gate-loop/base-inheritance  prove  %d/%d cases hold" % (held, len(cases)))
    return 0 if held == len(cases) else 1


def duplicate_gate_names(gates):
    """The gate names that appear more than once, sorted. Empty is the only clean answer.

    Every verdict this loop writes is keyed by gate name, and `closing_counts` walks `order` - the names in list
    order - so a name that appears twice is counted twice in the closing line and keeps only one verdict in the
    state. Found on 2026-12-15: `scope-authority` was both the scope-object selftest and the cross-repository
    authority comparison, so the selftest's green sat where the authority gate's CANNOT-CHECK belonged, and the
    one number a reader trusts was built from a list holding the same gate twice.
    """
    names = [g[0] for g in gates]
    return sorted({n for n in names if names.count(n) > 1})


def main(argv):
    ap = argparse.ArgumentParser(prog="gate-loop")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--print", dest="show", action="store_true")
    ap.add_argument("--prove-base-inheritance", dest="prove_base_inheritance", action="store_true",
                    help="run the two planted cases for the rule that a gate absent at the base has nothing to inherit")
    ap.add_argument("--prove-red-segment", dest="prove_red_segment", action="store_true",
                    help="run the seeded cases for the Red segment this loop writes into the state file")
    ap.add_argument("--prove-self-proof", dest="prove_self_proof", action="store_true",
                    help="run the cases for self_proved: a gate that ran its own --prove cases and passed is proven, "
                         "and one that ran them and failed is not")
    ap.add_argument("--slow-only", dest="slow_only", action="store_true",
                    help="run only the gates kept out of the per-push path (%s)" % ", ".join(sorted(SLOW)))
    ap.add_argument("--pre-push", dest="pre_push", action="store_true",
                    help="run the gate list as a refusal before a push: no state is written and the loop's own "
                         "pushed-ref check is skipped, because the commit being pushed is unpushed by definition")
    ap.add_argument("--baseline", default="origin/main",
                    help="the commit a pre-push run compares its blocking reds against: a gate that is red here and "
                         "red at the baseline is inherited estate debt and does not refuse the push, while a gate that "
                         "is green there and red here still does (default: origin/main)")
    ap.add_argument("--all-gates", dest="all_gates", action="store_true",
                    help="run every gate, including any named in _shared/GATE-SUSPENDED.txt")
    a = ap.parse_args(argv)
    # Two gates with one name is the defect this line exists for: every verdict below is keyed by name, so the
    # second entry's verdict replaces the first's, and `closing_counts` walks `order` and names the shared name
    # twice - a count that reconciles while the content is mangled. Found on 2026-12-15: `scope-authority` was two
    # gates, the scope-object selftest and the cross-repository authority comparison, and the selftest's green sat
    # in the state file where the authority gate's CANNOT-CHECK belonged.
    _dupes = duplicate_gate_names(GATES)
    if _dupes:
        print("FAIL  gate-loop  two gates share one name: %s - the state is keyed by name, so one verdict "
              "overwrites the other and the closing count names it twice" % ", ".join(_dupes))
        return 1
    # A suspended gate is still a gate and is still in this list. It is filtered here, once, by name, from a file that
    # carries the measurement that justified suspending it - so restoring one is a line deleted, not a rule rewritten,
    # and the file says what it would take to restore it. 2026-12-10: the list was suspended because it refused 95 of
    # 144 attempt files on a header shape documented for a directory attempts do not live in, and a gate that refuses
    # the only artefact we are trying to produce teaches a lane to route around every gate beside it.
    _sus = os.path.join(os.path.abspath(a.repo), "_shared", "GATE-SUSPENDED.txt")
    if os.path.isfile(_sus) and not a.all_gates:
        _names = set()
        for _line in open(_sus, encoding="utf-8"):
            _line = _line.split("#", 1)[0].strip()
            if _line:
                _names.add(_line.split()[0])
        _kept = [g for g in GATES if g[0] not in _names]
        _dropped = [g[0] for g in GATES if g[0] in _names]
        if _dropped:
            print("gate-loop: suspended by _shared/GATE-SUSPENDED.txt (%d): %s" % (len(_dropped), ", ".join(_dropped)))
            print("gate-loop: suspended gates are not run and are not reported as green; --all-gates runs them anyway")
            GATES[:] = _kept
    if a.prove_base_inheritance:
        return prove_base_inheritance()
    if a.prove_red_segment:
        return prove_red_segment()
    if a.prove_self_proof:
        return prove_self_proof()
    root = os.path.abspath(a.repo)
    jpath = os.path.join(root, STATE_JSON)
    prev_state, prev = {}, {}
    if os.path.isfile(jpath):
        try:
            prev_state = json.load(open(jpath, encoding="utf-8"))
            prev = prev_state.get("gates", {})
        except (ValueError, OSError):
            prev_state, prev = {}, {}

    if a.show:
        if not os.path.isfile(jpath):
            # A fresh clone has no state file: it is written by the loop on every run and is never committed
            # (`state-file-guard` refuses a commit that carries it). Without this line every row below reads
            # `never-run [UNPROVEN: no seeded case]` and a reader concludes that no gate has ever been shown to
            # refuse anything, which is wrong by however many the state file would have said.
            print("gate-loop: %s is not in this tree, so no gate here has a recorded run and every row below reads "
                  "`never-run`. That is this checkout missing the loop's own record, not %d gates having failed to "
                  "prove themselves: the state file is written by every run and is never committed, so a fresh clone "
                  "has none. Run the loop here (or read the state file from the tree that ran it) before quoting "
                  "these rows as proof or as its absence."
                  % (STATE_JSON, len(GATES)))
        for name, _, blocking, _ in GATES:
            g = prev.get(name, {})
            # The proof is printed with the state, not left in the JSON: a reader who has to open the JSON to find
            # out whether a green was ever broken reads the column as decoration, and then reads the next one that
            # way too.
            pr = g.get("proof") or {}
            tag = (f"[proven: {pr.get('note')}]" if pr.get("seeded")
                   else f"[UNPROVEN: {pr.get('note') or 'no seeded case for this check'}]")
            print(f"{name:18} {g.get('status', 'never-run'):10} since {g.get('failing_since') or '-':26} "
                  f"{'blocking' if blocking else 'advisory':9} {tag}")
        return 0

    now = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    run_id = f"{now}-{os.getpid()}"

    # Pin the tree for the duration of the run. Several lanes commit into this repository while the loop is
    # running, and a gate that reads the working tree can go red because a file changed underneath it - which
    # happened three times on 2026-12-07 and makes a red gate unreadable. The gates judge one commit: the one
    # HEAD pointed at when the run started. The state files are still written into the real repository.
    pinned = None
    head_sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True)
    head_sha = head_sha.stdout.strip() if head_sha.returncode == 0 else ""
    if head_sha:
        pinned = tempfile.mkdtemp(prefix="gate-loop-pin-")
        p = subprocess.run(["git", "-C", root, "worktree", "add", "--detach", pinned, head_sha],
                           capture_output=True, text=True)
        if p.returncode != 0:
            print(f"pin: the run could not be pinned to {head_sha[:8]} ({p.stderr.strip().splitlines()[-1:] }); "
                  f"the gates read the working tree, so a commit landing mid-run can turn a gate red")
            pinned = None

    # A run that was killed leaves `finished_at: null` behind. The next run records it as interrupted
    # rather than reading the state as a clean previous success - the failure mode that lets a dead
    # commit step look like a quiet day.
    interrupted = list(prev_state.get("interrupted_runs", []))
    if prev_state.get("run_id") and not prev_state.get("finished_at"):
        interrupted.append({"run_id": prev_state["run_id"], "started_at": prev_state.get("started_at"),
                            "note": "started and never finished: killed, or the state was never committed"})
    if not a.pre_push:
        with open(jpath, "w", encoding="utf-8") as fh:
            json.dump({"loop": "gate-loop/1", "run_id": run_id, "started_at": now, "finished_at": None,
                       "in_progress": [g[0] for g in GATES], "interrupted_runs": interrupted,
                       "gates": prev}, fh, indent=2)
            fh.write("\n")

    proof, proof_err, findings, reported = proof_map(root)
    gates, red, stop_reason = {}, [], None
    # The selftest's findings get a row of their own, not a sentence in the closing line: a root file nobody expected
    # is information a reader has to be able to see beside the gates it affected (main's ruling, 2026-12-10 03:53).
    for f in findings:
        names = ", ".join(f.get("unknown_root_files") or [])
        print(f"{'selftest-finding':18} {'FINDING':9}        {names} - {f.get('note', '')}")
    gate_env = dict(os.environ)
    # The memory checkout is a sibling of the real repository, not of the pinned copy.
    gate_env.setdefault("STATE_NOW_REPO", os.path.join(os.path.dirname(root), "agent-reference"))
    # Gates that must read the real repository rather than the pinned commit: pushed-ref-clean judges whether
    # the loop's own state files are committed and pushed, and those are written into the real tree.
    REAL_TREE = {"pushed-ref-clean"}
    if a.slow_only:
        selected = [g for g in GATES if g[0] in SLOW]
    elif a.pre_push:
        selected = [g for g in GATES if g[0] not in SLOW]
    else:
        selected = list(GATES)
    for idx, (name, cmd, blocking, why) in enumerate(selected):
        cwd = root if (name in REAL_TREE or not pinned) else pinned
        rc, tail, secs = run(list(cmd), cwd, env=gate_env)
        before = prev.get(name, {})
        ok = rc == 0
        # 6 is a gate saying it measured what it could and could not count some of its rows: a shallow
        # checkout with no history, or a lane on its first reading. That is the same third status as 2 and
        # never a pass: `scripts/agent-table.py` returns it for a `moved()` row it cannot date.
        unmeasured = (rc == 2 and name in UNMEASURED_OK) or rc == 6
        status = "pass" if ok else ("not-measured" if unmeasured else "fail")
        gates[name] = {
            "status": status,
            "exit_code": rc,
            "blocking": blocking,
            "why": why,
            "summary": tail,
            "last_run_at": now,
            "seconds": secs,
            "last_pass_at": now if ok else before.get("last_pass_at"),
            "failing_since": (before.get("failing_since") or now) if status == "fail" else None,
            "consecutive_failures": int(before.get("consecutive_failures", 0)) + 1 if status == "fail" else 0,
        }
        if status == "fail" and blocking:
            red.append(name)
        proven, note = proof.get(SELFTEST_ALIAS.get(name, name), (None, ""))
        if proven is None and self_proved(cmd, ok):
            proven, note = True, SELF_PROOF_NOTE
        if proven:
            gates[name]["proof"] = {"seeded": True, "note": note}
            tag = f"[proven: {note}]"
        elif proven is False:
            gates[name]["proof"] = {"seeded": False, "note": note}
            tag = f"[UNPROVEN: no seeded case - {note}]"
        else:
            if note:
                why = note
            elif proof_err:
                why = proof_err
            elif reported:
                # The suite ran and said nothing about this gate. That is a suite that stopped before it reached
                # it, or a gate added to the loop after the suite's last case - not a gate nobody has ever seeded.
                why = ("the selftest reported %d case(s) and not this gate, so this run proved nothing about it; "
                       "that is not the same as the gate having no case" % reported)
            else:
                why = "no seeded case for this check"
            gates[name]["proof"] = {"seeded": False, "note": why}
            tag = f"[UNPROVEN: {gates[name]['proof']['note']}]"
        # A green whose proof nobody has ever seen broken is not a pass. Before this line the loop printed
        # "PASS  [UNPROVEN: the selftest could not be read (JSONDecodeError)]" on all 70 rows for 3h20m on
        # 2026-12-10, so a run that proved nothing was indistinguishable from a run that proved everything, and the
        # one row a reader learns to skip is the row that would have told them. Main's ruling at 03:53: never PASS
        # beside UNPROVEN; a row whose proof map is empty is NOT-PROVEN, not PASS. It is still not a red - push.py
        # ruling 2 says an unproven gate cannot block a push - so the exit code is unchanged.
        if status == "pass" and not gates[name]["proof"].get("seeded"):
            status = "not-proven"
            gates[name]["status"] = status
        label = {"pass": "PASS", "fail": "FAIL", "not-measured": "NOT-MEASURED",
                 "not-proven": "NOT-PROVEN"}[status]
        print(f"{name:18} {label} {secs:5.1f}s  {tag} {tail}")

        # A failure no longer ends the list (owner's order, 2026-12-09). One intermittent sha-cite red printed
        # "8 of 42 gate(s) pass, 1 blocking red" and stopped the run, hiding thirty-four gates behind a flake that
        # did not reproduce one second later. Every gate is run and reported; the closing line carries the
        # failures, and a gate that genuinely cannot run says so itself rather than being skipped on a guess.
        if status == "fail" and name in CAPTURE_ON_FAIL:
            captured = capture_failure(root, name, list(cmd), rc, gate_env)
            print(f"{name:18} {'':5}  failure captured to {captured}")

    # The tree check judges the pushed ref, not the working tree. This repo is a shared working tree
    # with several lanes writing into it at once, so "zero dirty paths" is red whenever anyone is
    # mid-edit and green only when nothing is happening - the opposite of a useful signal. What the
    # loop can actually assert is that its own record reached the pushed ref: the files it writes are
    # committed, and it has left no unpushed commit behind. Another lane's work in progress is not
    # this gate's business.
    # The loop's own state files are written by this run and committed after it, so they are not
    # evidence of anything here; the unpushed-commit count is what catches a commit that never left
    # the runner, and the interrupted-run marker in the state catches a run that died mid-way.
    if not a.pre_push:
        # A pre-push run cannot satisfy this: the commit it is about to push is unpushed, which is the
        # one thing the check reads. It is a fact about a push that happened, not a refusal before one.
        dirty_owned = []
        head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=root, capture_output=True, text=True)
        up = subprocess.run(["git", "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}"], cwd=root,
                            capture_output=True, text=True)
        upstream = up.stdout.strip()
        ahead = None
        not_measured_reason = None
        if not upstream:
            not_measured_reason = ("no upstream is configured for this checkout, so there is no pushed ref to "
                                   "compare against")
        else:
            remote, _, branch = upstream.partition("/")
            env_git = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="/bin/false")
            ls = subprocess.run(["git", "ls-remote", "--heads", remote, branch], cwd=root,
                                capture_output=True, text=True, env=env_git)
            tip = (ls.stdout or "").split()[0] if (ls.returncode == 0 and (ls.stdout or "").strip()) else None
            if not tip:
                not_measured_reason = (
                    "the remote `%s` could not be read from here (%s), so commits counted against the local `%s` ref "
                    "do not say what has left this checkout"
                    % (remote, ((ls.stderr or "").strip().splitlines() or ["no answer"])[-1][:140], upstream))
            else:
                # The real remote tip, not the local ref. A stale local ref made a pushed branch read as 149 unpushed
                # commits on 2026-12-09: a red about the clone, which teaches a reader that red is noise.
                OWN = {"_shared/GATE-STATE.json", "_shared/GATE-STATE.md"}
                revs = subprocess.run(["git", "rev-list", "%s..HEAD" % tip], cwd=root, capture_output=True, text=True)
                ahead = 0
                for sha in (revs.stdout or "").split():
                    files = subprocess.run(["git", "show", "--name-only", "--format=", sha], cwd=root,
                                           capture_output=True, text=True).stdout.split()
                    if not files or not set(files) <= OWN:
                        ahead += 1
        problems = []
        if dirty_owned:
            problems.append(f"{len(dirty_owned)} of the loop's own files are uncommitted: "
                            + ", ".join(l.split()[-1] for l in dirty_owned[:5]))
        if ahead:
            problems.append(f"{ahead} unpushed commit(s) ahead of {upstream} that are not the loop's own state")
        if not_measured_reason:
            status, summary = "not-measured", not_measured_reason
        elif problems:
            status, summary = "fail", "; ".join(problems)
        else:
            status = "pass"
            summary = ("the loop's own files are committed and nothing but the loop's own state is unpushed at "
                       + (head.stdout.strip() or "?"))
        clean = status == "pass"
        # Its proof is unbroken by construction - proving it would mean pushing a broken commit - so it can never
        # print PASS (main's ruling, 2026-12-10 03:53). The check result is still the check result: `clean` keeps
        # driving last_pass_at and the exit code, and only the status word says what its green is worth.
        if clean:
            status = "not-proven"
        before = prev.get("pushed-ref-clean", {})
        gates["pushed-ref-clean"] = {
            "status": status,
            "blocking": True,
            "why": "measures that the loop's own record reached the pushed ref - not that other lanes' work in progress is absent",
            "summary": summary,
            "last_run_at": now,
            "last_pass_at": now if clean else before.get("last_pass_at"),
            "failing_since": None if clean else (before.get("failing_since") or now),
            "consecutive_failures": 0 if clean else int(before.get("consecutive_failures", 0)) + 1,
            "exit_code": 0 if clean else (6 if status == "not-measured" else 1),
            "proof": {"seeded": False, "note": "no seeded case: proving it would mean pushing a broken commit, "
                                               "so its green is unbroken rather than proven"},
        }
        if status == "fail":
            red.append("pushed-ref-clean")
        print(f"{'pushed-ref-clean':18} "
              f"{ {'pass': 'PASS', 'fail': 'FAIL', 'not-measured': 'NOT-MEASURED', 'not-proven': 'NOT-PROVEN'}[status] }"
              f"        [UNPROVEN: {gates['pushed-ref-clean']['proof']['note']}] {summary}")

    if pinned:
        subprocess.run(["git", "-C", root, "worktree", "remove", "--force", pinned], capture_output=True, text=True)

    lease_line = leases_line(root)
    if a.pre_push:
        order = [g[0] for g in selected]
        passed, blocked, advisory, unmeasured, unproven, unrun = closing_counts(gates, order)
        counted = (len(passed) + len(blocked) + len(advisory) + len(unmeasured) + len(unproven)
                   + len(unrun))
        if counted != len(order):
            print(f"pre-push: the closing counts cover {counted} of {len(order)} gate(s), so this line cannot be "
                  f"trusted. Nothing was pushed and no state was written.")
            return 1
        problems = []
        if advisory:
            problems.append(f"{len(advisory)} advisory gate(s) FAIL ({', '.join(advisory)}); an advisory failure does "
                            f"not refuse a push and it is not a pass")
        if unmeasured:
            # An unread subject is not a third kind of red, and it must not read like one. On
            # 2026-12-09 knowledge-sync could not read its mirror - Tawffik/hunt-method-layer is
            # private and no token is in the environment - and the closing line folded it into
            # "could not be measured", which a reader takes as a failing gate with a vague cause.
            # The estate's honest line is two findings and one unread subject, so the label says
            # NOT-MEASURED and the gate's own last line travels with it as the reason.
            def _reason(n):
                lines = [l.strip() for l in (gates.get(n, {}).get("summary") or "").splitlines() if l.strip()]
                s = lines[-1] if lines else ""
                return (s[:150] + "...") if len(s) > 150 else s

            named = "; ".join(f"{n} NOT-MEASURED" + (f" - {_reason(n)}" if _reason(n) else "") for n in unmeasured)
            problems.append(f"{len(unmeasured)} gate(s) NOT-MEASURED ({named}); an unread subject is not a pass and "
                            f"it is not a red")
        if unproven:
            # A row whose proof nobody has ever seen broken is not a pass, and it is not a red either (push.py
            # ruling 2). It is named here so a push that goes out says what it could not prove, rather than
            # reading as a clean run.
            why = proof_err or "no seeded case for this check"
            problems.append(f"{len(unproven)} gate(s) NOT-PROVEN ({', '.join(unproven[:6])}"
                            + (f" and {len(unproven) - 6} more" if len(unproven) > 6 else "")
                            + f") - the proof column says {why}; a green nobody has seen break is unbroken, not "
                            f"proven")
        if unrun:
            # The detail lines above print every gate that never ran; the closing line names a few and counts the
            # rest, because on 2026-12-09 a clone stopped at the first gate and the honest line carried 30 names.
            shown = ", ".join(unrun[:6]) + (f" and {len(unrun) - 6} more" if len(unrun) > 6 else "")
            problems.append(f"{len(unrun)} gate(s) never ran ({shown})")
        tail = (" " + "; ".join(problems) + ".") if problems else ""
        if unrun:
            print(f"pre-push: {len(passed)} of {len(order)} gate(s) pass, {len(blocked)} blocking red - "
                  f"{', '.join(blocked)}.{tail} Nothing was pushed and no state was written."
                  + (f" The list stopped because {stop_reason}." if stop_reason else ""))
            return 1
        if blocked:
            inherited, why = red_at_base(blocked, a.baseline)
            if inherited is None:
                print(f"pre-push: {len(passed)} of {len(order)} gate(s) pass, {len(blocked)} blocking red - "
                      f"{', '.join(blocked)}.{tail} The baseline {a.baseline} could not be measured ({why}), and an "
                      f"unmeasured baseline is not a pass, so nothing was pushed and no state was written.")
                return 1
            new_red = [n for n in blocked if n not in inherited]
            if new_red:
                print(f"pre-push: {len(passed)} of {len(order)} gate(s) pass, {len(new_red)} blocking red this push "
                      f"creates - {', '.join(new_red)}; already red at {a.baseline} and inherited rather than counted: "
                      f"{', '.join(inherited) or 'none'}.{tail} Nothing was pushed and no state was written."
                      + (f" The list stopped because {stop_reason}." if stop_reason else ""))
                return 1
            print(f"pre-push: {len(passed)} of {len(order)} gate(s) pass. {len(inherited)} blocking gate(s) are red "
                  f"here and were already red at {a.baseline} - {', '.join(inherited)} - inherited estate debt this "
                  f"push does not make worse, so the push may go.{tail} No state was written and the loop's own "
                  f"pushed-ref check was skipped - it cannot run before a push.")
            return 0
        if problems:
            print(f"pre-push: {len(passed)} of {len(order)} gate(s) pass.{tail} No blocking gate is red, so the push "
                  f"may go; what is listed above is advisory and does not refuse it. No state was written and the "
                  f"loop's own pushed-ref check was skipped - it cannot run before a push.")
            return 0
        print(f"pre-push: all {len(order)} gate(s) pass, so the push may go. No state was written and the loop's own "
              f"pushed-ref check was skipped - it cannot run before a push.")
        return 0

    # The state carries three states, not two. `red` alone means "no blocking failure", which every reader
    # takes as "clean" - and a gate that was never measured is not clean, it is unmeasured. So the file says
    # which it is in a word a reader cannot mistake, names the unmeasured gates, and counts all three.
    order_now = [g[0] for g in GATES]
    counts_passed = sum(1 for k in order_now if gates.get(k, {}).get("status") == "pass")
    counts_unmeasured = sorted(k for k in order_now if gates.get(k, {}).get("status") == "not-measured")
    counts_unproven = sorted(k for k in order_now if gates.get(k, {}).get("status") == "not-proven")
    counts_failed = sorted(k for k in order_now
                           if gates.get(k, {}).get("status") not in ("pass", "not-measured", "not-proven"))
    # A name in `not_measured` with no reason beside it is indistinguishable from a gate that silently stopped
    # reading: a reader cannot tell "declined to judge" from "broken". So the reason each gate printed travels
    # with its name, verbatim, in the state file and on the markdown line.
    not_measured_reasons = {k: (gates.get(k, {}).get("summary") or "no reason printed") for k in counts_unmeasured}
    # The verdict names every exception it has. A run where the proof column died says so in the same word a reader
    # looks for, because "clean" beside 70 NOT-PROVEN rows is the line this change exists to make impossible.
    exceptions = (["unproven"] if counts_unproven else []) + (["unmeasured"] if counts_unmeasured else [])
    verdict = ("red" if red else
               (("clean-except-" + "-and-".join(exceptions)) if exceptions else "clean"))
    state = {"loop": "gate-loop/1", "run_id": run_id, "started_at": now, "finished_at": now,
             "interrupted_runs": interrupted, "red": red, "stopped": stop_reason, "leases": lease_line,
             "verdict": verdict,
             "counts": {"passed": counts_passed, "failed": counts_failed,
                        "not_measured": counts_unmeasured, "not_proven": counts_unproven,
                        "out_of_scope": ["pushed-ref-clean"] if not red else []},
             "not_measured_reasons": not_measured_reasons,
             "not_proven_reason": proof_err or ("every row's proof map was read and these gates have no seeded case"
                                                if counts_unproven else None),
             "findings": findings,
             "summary": ("%d of %d gate(s) pass%s%s; red: %s"
                         % (counts_passed, len(order_now),
                            ("; failed: " + ", ".join(counts_failed)) if counts_failed else "",
                            ("; not proven: %d (%s)" % (len(counts_unproven),
                                                        (proof_err or "no seeded case")[:160])
                             if counts_unproven else ""),
                            ", ".join(red) if red else "none")),
             "gates": gates}
    with open(jpath, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2)
        fh.write("\n")

    order = [g[0] for g in GATES]
    passed, blocked, advisory, unmeasured, unproven, unrun = closing_counts(gates, order)
    quiet = []
    if advisory:
        quiet.append(f"{len(advisory)} advisory gate(s) FAIL ({', '.join(advisory)})")
    if unmeasured:
        quiet.append(f"{len(unmeasured)} gate(s) not measured ({', '.join(unmeasured)})")
    if unproven:
        quiet.append(f"{len(unproven)} gate(s) not proven ({', '.join(unproven[:6])}"
                     + (f" and {len(unproven) - 6} more" if len(unproven) > 6 else "") + ")")
    if unrun:
        quiet.append(f"{len(unrun)} gate(s) never ran ({', '.join(unrun)})")
    quiet_line = (" " + "; ".join(quiet) + ". Advisory, not measured and not proven are not passes.") if quiet else ""
    # A summary line that says "Red: none" beside an advisory failure and a gate that was never measured is a line
    # that cannot fail, and the audit of 2026-12-09 found exactly that here: the names sat in a second sentence, so the
    # first sentence read clean. They belong inside the Red segment, where a reader looks for the colour.
    red_text = red_segment(red, quiet)
    # The not-measured names go inside the Red segment itself, not into a second sentence: self-claims reads the
    # segment up to its first full stop, so a name in the sentence after it reads as absent - which is how an
    # unmeasured gate disappeared into a line that looked clean.
    if counts_unmeasured:
        red_text += " (%d not measured: %s)" % (len(counts_unmeasured), ", ".join(counts_unmeasured))
    # A row that is neither a pass nor a red belongs in the Red segment too, for the same reason: self-claims reads
    # the segment up to its first full stop, so a row named only in the table reads as absent. The reason travels
    # with the count and its full stops are removed, because a full stop in here would end the segment.
    np_all = list(counts_unproven) + [n for n in ("pushed-ref-clean",)
                                      if gates.get(n, {}).get("status") == "not-proven"]
    if np_all:
        shown = ", ".join(np_all[:6]) + (f" and {len(np_all) - 6} more" if len(np_all) > 6 else "")
        red_text += (" (%d not proven: %s - %s)"
                     % (len(np_all), shown, (proof_err or "no seeded case").replace(".", ";")[:160]))
    # `pushed-ref-clean` is measured only by a full run and reads as not-measured inside a push's own view; it
    # belongs in the segment too, because self-claims reads the table beside the segment and a name that appears
    # in one and not the other is the defect it exists to catch.
    only_full = [n for n in ("pushed-ref-clean",) if gates.get(n, {}).get("status") == "not-measured"]
    if only_full:
        red_text += " (measured only by a full run: %s)" % ", ".join(only_full)
    if quiet:
        red_text += " (%s)" % "; ".join(quiet)
    lines = ["# Gate state - written by `scripts/gate-loop.py`, do not edit", "",
             f"Last run: {now}. Verdict: {verdict}. Red: {red_text}. "
             f"Counts: {counts_passed} of {len(order_now)} pass"
             + (f", failed {', '.join(counts_failed)}" if counts_failed else "")
             + (f", not measured {', '.join(counts_unmeasured)}" if counts_unmeasured else "")
             + ((f", not proven {', '.join(counts_unproven[:6])}"
                 + (f" and {len(counts_unproven) - 6} more" if len(counts_unproven) > 6 else ""))
                if counts_unproven else "")
             + ("".join(f" [{k}: {v}]" for k, v in not_measured_reasons.items()) if not_measured_reasons else "")
             + ". `pushed-ref-clean` is measured only by a full run, never by a pre-push one."
             + (" Advisory and not measured are not passes." if quiet else ""), "",
             f"**The accepted gate is this loop, run locally: `python3 scripts/gate-loop.py --repo .`, "
             f"{len(GATES)} gates plus its own pushed-ref check.** CI in the cloud is deferred until there is a runner (a paid plan, or the "
             "repository going public) - the owner's decision, 2026-12-07. `harness.yml` and `measure.yml` no longer "
             "fire on push, because a run that could not get a runner was reporting a red that was not a gate "
             "result.", "",
             "`not-measured` is a third status, not a failure: the gate had nothing to read here (no mirror "
             "checkout, no token), so it compared nothing. It never appears in `Red`, and it is never counted as a "
             "pass.", "",
             "`not-run` is a fourth status: a blocking gate failed before this one was reached, so it judged nothing "
             "this cycle and last cycle's verdict is not carried forward.", "",
             "`not-proven` is a fifth status, and it is the one this file was missing for 3h20m on 2026-12-10: the "
             "gate's own check exited 0, and the row's proof could not be established - the proof map was empty, or "
             "this gate has no seeded case. It is never printed beside PASS, it is never counted as a pass, and it is "
             "not a red either, because a green nobody has seen break is unbroken rather than proven. If every row "
             "reads `not-proven`, the proof column itself is broken and the reason is in the Red segment.", ""]
    if stop_reason:
        lines[2] += f" The list stopped because {stop_reason}."
    if interrupted:
        lines += [f"**{len(interrupted)} run(s) started and never finished** - the state file was left with no",
                  "`finished_at`, which is what a killed run or an unpushed commit looks like. Newest first:", ""]
        for r in interrupted[-5:]:
            lines.append(f"- {r['run_id']} started {r.get('started_at') or '?'}: {r['note']}")
        lines.append("")
    lines += [
             "| Gate | Status | Proof | Since | Last passed | Blocking | What it protects |",
             "| --- | --- | --- | --- | --- | --- | --- |"]
    for name, _, blocking, why in GATES + [("pushed-ref-clean", None, True, gates["pushed-ref-clean"]["why"])]:
        g = gates[name]
        since = g.get("failing_since") or "-"
        pr = g.get("proof") or {"seeded": False, "note": "no seeded case for this check"}
        proof_cell = "proven" if pr.get("seeded") else f"**unproven** - {pr.get('note', '')}"
        lines.append(f"| {name} | {g['status']} | {proof_cell} | {since} | {g.get('last_pass_at') or 'never'} | "
                     f"{'yes' if blocking else 'no'} | {why} |")
    lines += ["", "A gate that is `fail` with a `Since` older than a day is a gate nobody has looked at.", "",
              "`not-measured` means the gate could not compare anything in this run, and the `Since` column is empty "
              "for it because nothing failed.", "",
              "`proven` means a seeded defect has turned that gate red - in `scripts/zt_selftest.py`, in the gate's own",
              "`--prove` cases, or in the case table the gate itself is (`scope-selftest`, `scope-gate-selftest`);",
              "`unproven` means its green is only a green nobody has broken - read it as unbroken, not as verified.", ""]
    with open(os.path.join(root, STATE_MD), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))

    head = subprocess.run(["git", "-C", root, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", root, "status", "--porcelain"], capture_output=True, text=True).stdout.strip()
    print("measured commit: %s%s" % (head or "(not a git checkout)", "" if not dirty else "  WITH UNCOMMITTED CHANGES"))
    print(f"state: {STATE_JSON} and {STATE_MD}. red: {', '.join(red) if red else 'none'}"
          + (f". not proven: {len(counts_unproven)}" if counts_unproven else ""))
    # The count of what this estate says it is holding, printed at exit and written into the state file. A run
    # that cannot read the register says so instead of printing zero: a zero it did not measure is the one
    # number that would make a held browser invisible.
    print(lease_line)
    return 1 if red else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

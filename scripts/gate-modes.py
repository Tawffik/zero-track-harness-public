#!/usr/bin/env python3
"""gate-modes - two ways a gate silently stops being able to fail, checked structurally.

Both have happened here in one day, and each cost a gate:

  1. **A gate invoked in a mode that cannot return non-zero.** `knowledge-lint.py --report` prints the
     same counts as `--gate` and exits 0 whatever it finds, so as a gate it could not say no. The same
     shape is `--write` on a generator whose check mode is what compares the tree: it repairs the
     defect it was supposed to report. The mode is not a style choice, it is the gate's exit path, so
     it is written down here per script with the reason, and this check fails when the loop's own
     GATES list uses a mode that is not the fail mode.

  2. **An exit code read through a pipe, or into a name a shell cannot parse.** `cmd | tail` reports
     tail's status, so a red gate reads green; and `gate-loop-exit=1` is not an assignment in bash, so
     the value a workflow meant to record is a command not found. A `run:` block that pipes a gate, or
     writes a hyphenated name into GITHUB_ENV, is refused here.

Nothing in this file runs a gate. It reads `scripts/gate-loop.py` and `.github/workflows/*.yml` and
judges the shape of the invocation, which is why it can run in a staged copy of the tree.

    python3 scripts/gate-modes.py --repo .          # exit 1 on any defect
"""
from __future__ import annotations

import argparse
import ast
import os
import re
import sys

# script -> (flags that must be there, flags that must never be there, flags the loop must not use, why).
# The two forbid lists are different: a workflow whose job is to regenerate may write, but the loop is a
# verdict and must compare, so `--write` there repairs the thing it was asked about.
# A writer mode is not a verdict and cannot be asked to carry one: `assign-loop.py --assign` writes the queue and
# exits 0 on a night that assigned nothing. The rule for these is the job's, not the line's - the same job must also
# run the fail mode. Written down here on 2026-12-12, when the line-scoped rule flagged loop.yml's writer step for
# doing exactly what it is for.
WRITERS = {
    "assign-loop.py": ["--assign"],
}

MODES = {
    "zt-evidence-seam-selftest.py": ([], [], [],
                                    "its own argv is the case table: it seeds nine cases - no verdict, a status nobody writes, a "
                                    "verdict that is a list, another link's verdict, a FAIL verdict, a queue row of an unreadable "
                                    "shape, a row too short for its claim cells - and exits 1 the moment one stops being refused. "
                                    "It has no mode flag, so the bare call is the fail mode"),
    "make_timeline.py": (["--prove"], [], [],
                         "`--prove` runs the gate's own four band cases first and returns their exit code, so a case that stops "
                         "holding turns the gate red; the plain run writes the timeline, which is a repair and not a verdict"),
    "master-hash-check.py": (["--prove"], [], [],
                             "`--prove` runs the gate's refusal cases before judging the series master hashes; without it the "
                             "gate reports and exits 0, which is a reading rather than a verdict"),
    "counts-reconcile.py": (["--prove"], [], [],
                            "`--prove` runs the five recorded counts against the checks that recompute them and exits 1 when one "
                            "disagrees; the bare run prints the table"),
    "attempt-cite.py": (["--prove-and-check"], [], ["--boundary-advisory", "--check", "--prove"],
                        "`--prove-and-check` runs the five planted refusal cases in both directions and then the tree check, so "
                        "the gate keeps both ways of failing. `--boundary-advisory` reports the boundary: field on every attempt "
                        "and exits 0 by design - it is a reading of how many attempts carry the field, and the loop stopped "
                        "running it as a gate on 2026-12-16 because a mode that cannot refuse is not a gate. Run it by hand "
                        "when you want the count"),
    "scorecard.py": (["--prove"], [], [],
                     "`--prove` runs the scorecard's own planted cases first and returns their exit code, so a case that "
                     "stops holding turns the gate red; the plain run prints the seven stages and exits 0 whatever it "
                     "finds, which is a report and not a verdict. The stage rows stay advisory by main's ruling - a "
                     "scorecard that refused on a stage number would refuse every target that has not reached stage 4 - "
                     "so the fail mode is the proof, not the reading"),
    "recon_gate.py": (["--all-triage"], [], [],
                      "`--all-triage` judges every programme's triage queue and exits 1 on a promotion outside that "
                      "programme's allowlist; with no programme named it does the same, so the loop's plain call "
                      "measures the whole tree rather than erroring; `--prove` runs its seven planted cases, "
                      "including an off-allowlist promotion that must be refused"),
    "archive-check.py": ([], [], [],
                         "refuses by default when the archive is behind the record (exit 1) and exits 3 CANNOT CHECK "
                         "when there is no configured path, no manifest or no record query - a 3 is not a pass; `--prove` "
                         "runs its six planted cases and then judges, which is what the loop runs; `--prove-only` is the "
                         "cases with no record and no archive, and `--fetch` is the record read with nothing judged"),
    "skill-load.py": (["--check"], [], [],
                      "`--check` exits 1 on a post-rule attempt carrying no receipt, or a receipt naming a file the index "
                      "does not list, and 3 when there is nothing to measure; the plain report mode exits 0 whatever it "
                      "finds, so the loop must run `--check` - which is what gate-loop does since r44"),
    "assign-loop.py": (["--check"], [], [],
                       "`--check` is the mode that exits 1 on an idle lane with queued work, on a task marked done whose "
                       "own measurement disagrees, and on a task that cannot be carried by its benchmark; `--prove` runs "
                       "its six planted cases in both directions instead of judging the queue"),
    "attempt-cite.py": (["--prove-and-check"], [], [],
                        "`--prove-and-check` is the mode the loop runs since r44: it runs the five planted refusal cases "
                        "in both directions first and then the tree check that exits 1 on an attempt whose body cites no "
                        "estate reference, 3 when there are no attempts at all - so the gate keeps both ways of "
                        "failing, and this rule names the flag that carries them instead of the `--check` it replaced"),
    "dupe_gate.py": (["--check"], [], [],
                     "`--check` is the mode that exits 1 on a report with no usable duplicate check. "
                     "`--allow-own-record-gap` is passed in the loop on purpose (main's ruling, 2026-12-09): it turns "
                     "one class of error, a DUPECHECK.md with no own-record line, into a gap printed on every run, and "
                     "the loop still exits 1 on every other class"),
    "read-order.py": (["--prove"], [], [],
                      "`--prove` runs its five planted cases and then resolves the tree; the tree check exits 1 on a path "
                      "the order names that does not exist at origin/main, on a template that matches no file, and on an "
                      "entry-point document the order omits, and exits 2 when there is no git ref to resolve against - "
                      "a tarball cannot be measured, which is neither a pass nor a red"),
    "scope-authority-selftest.py": ([], [], [],
                                    "its own argv is the case table: scripts/scope-authority-selftest.py builds a tree "
                                    "per case and exits 1 the moment a case stops holding, so it needs no flag to reach "
                                    "its refusal. It was missing from this map until 2026-12-15, and the reason it was "
                                    "easy to miss is the defect beside it: the loop listed it under the name "
                                    "`scope-authority`, which is also the name of the cross-repository authority gate, "
                                    "so the state file could hold one of the two verdicts and this check named the "
                                    "selftest by the other gate's name"),
    "scope-one-authority.py": (["--prove"], [], [],
                                "refuses (exit 1) a file named authoritative_scope.yaml in this repository, a file whose "
                                "opening lines claim the title, or more than one such file across both trees; `--prove` "
                                "runs its four planted cases first"),
    "stage-knowledge.py": (["--check"], [], [],
                            "refuses (exit 1) when _knowledge/STAGE-KNOWLEDGE.md no longer matches the requirements "
                            "it declares for the seven stages; `--stage S3` prints one stage for the lane brief"),
    "findings-memory.py": (["gate"], [], [],
                           "refuses (exit 1) a write with no host, class, lane or evidence, and a tree whose "
                           "FINDINGS.jsonl repeats a key; `gate` runs its fourteen planted cases first, "
                           "including the same finding written twice through two lanes"),
    "verifier-count.py": (["--check", "--prove"], [], [],
                          "refuses (exit 1) when gates/VERIFIER-COUNT.json no longer matches the verifier package - the "
                          "module count, the module names, the gate checks, their names and the falsifier - so a "
                          "renamed module with the same count is refused; refuses (exit 2) to write the file at all "
                          "when there is no checkout to count from, because a count of zero would overwrite the "
                          "number; and says `UNVERIFIED: the committed count was read, not compared` instead of "
                          "`ok: matches` on a box with no checkout, because a green that claims a comparison it did "
                          "not make is the defect. `--prove` runs its fourteen planted cases and then judges the "
                          "tree, which is the mode the loop runs since 2026-12-15. The class index is not compared "
                          "here - that is `knowledge-class-axis.py --check` - and this sentence claimed it without "
                          "reading it until 2026-12-15"),
    "registry-counts.py": (["--prove"], ["--json"], [],
                          "`--prove` plants five cases in a throwaway copy - a second number, a lost pointer, a file "
                          "that calls itself the registry, a claimant missing from the tree and a clean tree - and "
                          "fails if any of them does not fire, then judges the real tree; `--json` prints the model "
                          "and exits 0 or 1, which is a report shape and not the gate's exit path"),
    "lane-brief.py": (["prove"], [], [],
                      "refuses (exit 2) to open a programme with no STATE.md, or when the plan is missing or has no "
                      "section for the lane's stage, and (exit 1) to close on an empty decision, no evidence or a "
                      "missing evidence path; `prove` runs its twenty-eight planted cases in a throwaway repo before "
                      "it judges anything"),
    "read-paths.py": (["--prove"], [], [],
                      "refuses (exit 1) when a memory file, a chat transcript or a repository path a participant "
                      "opens is missing or empty; `--prove` runs its five planted cases in a throwaway tree before "
                      "it prints the matrix for this one"),
    "report-rule.py": (["--prove"], [], [],
                      "refuses (exit 1) a lane row or a lane brief whose first clause is submission mechanics, "
                      "payout rails, KYC, review times or report format, and passes a row that mentions the report "
                      "further in or states what the path pays; `--prove` runs its five planted cases in a "
                      "throwaway tree before it judges this one"),
    "timeline-append.py": (["--prove"], [], [],
                          "refuses (exit 1) a row with no citation, a citation that is not a message id or a "
                          "chat timestamp, a citation already in the timeline, a row older than the watermark, and a "
                          "voice note with no transcript - which it records instead of dropping; `--prove` runs its "
                          "sixteen planted cases in a throwaway tree before it reports the watermark"),
    "timeline-path.py": (["--prove"], [], [],
                        "fails (exit 1) when the timeline path stops resolving, when a second file claims to be "
                        "the timeline, or when the lane brief, the roster, the brief script or a room lane stops "
                        "naming the one path, and exits 2 when there is no `_shared/TIMELINE-PATH.json`; `--prove` "
                        "runs its nine planted cases in a throwaway tree before it judges this one"),
    "scope-record-consistency.py": (["--prove"], [], [],
                                    "refuses by default (exit 1) when a programme's record holds a host its prose "
                                    "scope page never names, and exits 2 when there is no programmes/ directory; "
                                    "`--prove` runs its two planted cases, a prose page that names the host and one "
                                    "that drops it, before it judges"),
    "scope-authority.py": (["--prove"], [], [],
                           "refuses by default (exit 1) when an enabled pattern in scope/authoritative_scope.yaml is "
                           "named by no record it claims to come from, and exits 2 when there is no BugBountyCI checkout "
                           "to compare against - a 2 is not-measured and never a pass; `--prove` runs its two planted "
                           "cases, a record that names the pattern and one that stops naming it, before it judges"),
    "committer-gate.py": ([], [], [],
                          "refuses by default a commit committed by the GitHub web editor whose message carries no "
                          "`Agent-written: true` and which is not in the dated baseline (exit 1), and refuses a "
                          "baseline row that no longer resolves; 3 is cannot-check, not a pass. There is no report "
                          "mode to be run in by mistake, which is why the loop calls it bare"),
    "record-claims.py": ([], [], [],
                         "refuses by default when any of its four records disagrees with the file it names (exit 1), and "
                         "exits 0 only when all four hold; it has no report mode to be run in by mistake, which is why "
                         "the loop can call it bare - `--only` narrows the claims and is not a mode that cannot fail"),
    "self-claims.py": ([], [], [],
                       "refuses by default a manifest that does not match its files, a Red line that disagrees with the "
                       "gate table, a quoted line count that has moved, and an unverified repository name; it has no write "
                       "path, so it cannot repair what it refuses"),
    "rulings-rows.py": ([], [], [],
                      "refuses by default a rule with no row in `_shared/HIS-RULINGS.md` and a row citing a rule "
                      "that does not exist; it has no write path, so it cannot repair what it refuses"),
    "handover-gate.py": ([], [], [],
                        "refuses by default when the handover section of `_shared/NEXT.md` is absent, empty, or carries "
                        "a quote with no message id; it has no write path, so it cannot repair what it refuses"),
    "harness-scope-gate.py": ([], [], [],
                              "exits 1 by default on a state file that reached a third-party host without naming its "
                              "links and its scope; it has no write path, so it cannot repair what it refuses"),
    "state-source-gate.py": (["--prove"], [], [],
                             "refuses by default a register row the pushed diff changed that records a state and names "
                             "none of page, mail, vault or brief, and prints NOT APPLICABLE when the push touched "
                             "neither register; `--prove` runs its three cases (a classed change passes, an unclassed "
                             "change refuses naming the row, no-register push not applicable) and then judges, which is "
                             "what the loop runs"),
    "lifecycle-claims.py": (["--prove"], [], [],
                            "refuses by default a Gate line naming a gate the loop does not carry, one it carries with "
                            "blocking: False, and a stage with no Gate line at all; `--prove` runs its four planted cases "
                            "and then judges the tree, which is the mode the loop runs so the proof is re-established on "
                            "every push rather than once at authoring time"),
    "gen_start_here.py": (["--check"], [], [], "`--check` is the only mode that reports a stale START-HERE"),
    "radar_board.py": (["--check"], ["--write"], [],
                       "`--check` exits 1 when the committed board no longer matches the scope objects it is "
                       "derived from; `--write` would repair the board instead of reporting it, so the loop "
                       "never passes it"),
    "gen-state-selftest.py": ([], [], [],
                              "its own argv is the case table: ten planted cases over scripts/gen_state.py in a "
                              "throwaway tree, with the all-generated control; it exits 1 the moment one stops holding, "
                              "and 0 only when all ten behave"),
    "zt_scope_selftest.py": ([], [], [],
                           "its cases assert behaviour and it exits non-zero the moment one does not hold; it has no mode flag"),
    "finding-cite.py": (["--strict"], [], [],
                        "`--strict` is the mode that exits 1 on a finding with no library row citation; the "
                        "script has no write path, so it cannot repair what it refuses"),
    "one-entry.py": ([], [], [],
                     "exits 1 by default on a second claim or a missing pointer, and has no write path"),
    "knowledge-measure-gen.py": (["--write"], [], [],
                                  "`--write` recomputes the class-axis row of MEASURE.md from the cells; without it the "
                                  "script reports what it would write and touches nothing. The judgement stays with "
                                  "knowledge-scoreboard.py --check, which recomputes the same cells independently"),
    "scope-verdict-selftest.py": ([], [], [],
                                   "its cases assert behaviour and it exits non-zero the moment one does not hold; it has "
                                   "no mode flag"),
    "scope-gate-selftest.py": ([], [], [],
                               "its cases assert behaviour and it exits non-zero the moment one does not hold; it has "
                               "no mode flag"),
    "harness-run-selftest.py": ([], [], [],
                                "its cases assert the runner's own verdicts - a control run, exit 0 with nothing "
                                "written, exit 2, a missing script - and it exits 1 the moment one stops being "
                                "refused; it has no mode flag and no write path"),
    "link-verdict-selftest.py": ([], [], [],
                                 "its own argv is the case table and it has no mode flag: it runs a control and a "
                                 "refusal command through scripts/link_verdict.py for each of queue, hunt, report "
                                 "and dupe, plus the dupe not-measured case, and exits 1 the moment any artifact "
                                 "records a status, exit code or stdout hash that does not match the command that "
                                 "produced it; it also exits 1 when a chain entry in _shared/harness-links.json is "
                                 "not wired to its own verdict artifact. It has no write path, so it cannot repair "
                                 "what it refuses. Proved on 2026-12-10 by breaking one wiring line in a scratch "
                                 "copy and watching it exit 1 with that link named"),
    "zt_corpus.py": ([], [], [],
                    "exits 1 on any miss by default and has no write path, so it cannot repair the guard it is asking"),
    "check.py": (["--check"], [], [],
                 "`--check` is the mode that refuses a stale snapshot; the default prints the register and exits 0"),
    "snapshot-shrink.py": ([], [], [],
                           "exits 1 by default on a snapshot more than a tenth smaller than the previous one for the "
                           "same source, naming the platform, both counts and the file; it has no write path, so it "
                           "cannot repair the snapshot it refuses"),
    "index_lint.py": ([], [], [], "the gate is its default mode; a lint with no write path cannot repair"),
    "rules_index.py": ([], [], ["--write"],
                       "in the loop `--check` compares; `--write` repairs the index it was asked about"),
    "clock_check.py": ([], [], [], "exits 1 by default when a derived file moves with the date"),
    "evidence_header.py": ([], [], [], "exits 1 by default on an evidence file with no map row and no primitive"),
    "lane-register-join.py": ([], [], [],
                              "exits 1 on a dated contradiction by default and has no write path; exit 2 is no lane "
                              "file to read, which the loop records as not-measured rather than as a pass"),
    "knowledge-join-gate.py": ([], [], [],
                               "exits 1 on any disagreement by default and has no write path, so it cannot "
                               "repair the claim it was asked about; exit 2 is the join saying nothing was "
                               "comparable, which is not a pass"),
    "knowledge-return.py": (["--prove"], ["--write"], [],
                            "the return edge: exits 1 when any attempt's primitive resolves to no row, when a verdict "
                            "cannot be landed, or when its own refusal cases stop holding (`--prove`); `--write` is "
                            "the mode that lands the verdicts, which is the repair, and it too exits 1 on a refused "
                            "attempt or a debt entry that no longer matches"),
    "knowledge-sign.py": (["--check", "--prove"], [], [],
                          "`--check` exits 1 on a row whose signed evidence cell its own `Result` cell does not carry, "
                          "and `--prove` runs the gate's own seeded cases first, so the loop's mode is the one that "
                          "both refuses and proves it can; there is no write path, because the repair is a sentence "
                          "about what a run did and no generator can write it"),
    "knowledge-scoreboard.py": (["--check"], [], [],
                                "`--check` is the mode that exits 1 on a scoreboard that is absent, undated, "
                                "older than its bar, or that states a count the cells do not support; the default "
                                "prints the figures and exits 0, and it has no write path to repair what it refuses"),
    "swallow.py": (["--prove", "--fail-on-guarded"], ["--out"], [],
                    "`--prove` runs the planted refusals first - a guarded swallow exits 1, a clean workflow exits 0, a "
                    "swallow the baseline carries exits 0, a baseline row whose swallow is gone exits 1, and a missing "
                    "feed exits 3 rather than 1 - so it is the gate; `--out` writes the report; it has no write path to "
                    "repair what it refuses, because the repair is a workflow edit in another repo"),
    "method-instance.py": (["--prove"], [], [],
                            "`--prove` is the mode that runs the planted refusal cases first, so a rule change that "
                            "stops refusing exits 1 instead of passing quietly; the check itself exits 1 on an "
                            "instance that restates the base and 2 when there is no instance to measure, and the "
                            "script has no write path, so it cannot repair what it refuses"),
    "target-methodology.py": (["--prove"], ["--diff"], ["--write"],
                              "`--prove` runs the two seeded refusals first and then the tree, so it is the gate: it "
                              "exits 1 on a step with no kill, a step with fewer than two outcomes, a finding with no "
                              "response, and a named debt line whose file no longer carries the defect; `--diff` writes "
                              "the generated set to a temporary directory and compares it against a hand-written set, "
                              "and `--write` writes the six files into `programmes/<slug>/`"),
    "target-plan.py": (["--prove"], ["--report"], ["--write"],
                       "`--prove` runs the refusals first and then the tree, so it is the gate: it exits 1 on a plan "
                       "that no longer matches the tree it was assembled from, on a target whose type has no sentence "
                       "behind it, on a surface the index groups no rows under, on a row no row file holds, on a tool "
                       "path the tree does not have, and on two targets handed the same plan; the five refusals run "
                       "first - a type that is not one of the six, a type whose deciding sentence is not "
                       "in its source byte for byte, a surface the index does not group, a row no row file holds, a tool "
                       "path the tree does not have - so a rule change that stops refusing exits 1 instead of passing "
                       "quietly; `--report` prints what it would write and exits 0; `--write` regenerates the plan it "
                       "refused"),
    "operating-rules.py": (["--strict"], [], [],
                           "`--strict` is the mode that exits 1 on a lane brief that does not name the operating "
                           "rules; the default reports and exits 0, and it has no write path to repair a brief"),
    "target-recon.py": (["--strict"], [], [],
                        "`--strict` is the only flag that turns the refusal into an exit code: a programme that holds an "
                        "ATTACK-PLAN.md and no dated run page under `programmes/<slug>/recon/` exits 1 with it and 0 "
                        "without it, and the script has no write path, so it cannot write the run page a lane owes; "
                        "`--prove` plants the six refusal cases and is run by hand, not by the loop"),
    "target-analysis.py": (["--strict"], [], [],
                           "`--strict` is the only flag that turns the refusal into an exit code: a programme with "
                           "attempt files and no complete analysis file exits 1 with it and 0 without it, and the "
                           "script has no write path, so it cannot write the map a lane owes"),
    "daily-file.py": (["--strict"], [], [],
                      "`--strict` is the only flag that turns the refusal into an exit code: an absent day file or "
                      "a decision line citing nothing exits 1 with it and 0 without it, and the script has no "
                      "write path, so it cannot write the day's decisions for it"),
    "programme-files.py": (["--strict"], [], [],
                           "`--strict` is the only flag that turns the refusal into an exit code: a programme "
                           "directory missing SCOPE.md, EXCLUSIONS.md or LIFECYCLE.md exits 1 with it and 0 without "
                           "it, and the script has no write path, so it cannot write the files a programme owes"),
    "exclusion-quotes.py": (["--prove"], [], [],
                            "`--prove` runs the seven seeded cases first and then judges the tree, so a rule change that "
                            "stops refusing turns this red on the case written to see it; `--strict` is implied in that "
                            "mode, and the script has no write path - it reads programme folders and refuses"),
    "attempt-verdict.py": (["--prove"], [], [],
                           "`--prove` runs the eight seeded cases first and then judges the tree, so a rule change that "
                           "starts refusing honest attempts, stops refusing closures, or reads a file's confession that "
                           "it ran no control as a control, turns this red on the case written to see it; `--strict` is "
                           "implied in that mode and the script writes nothing"),
    "lifecycle-rows.py": ([], [], [],
                          "refuses by default an attempt its programme's LIFECYCLE.md does not name, and has no write "
                          "path: the status cell is a lane's verdict about its own measurement, so a generator here would "
                          "be writing other lanes' conclusions"),
    "programme-records.py": ([], [], [],
                            "refuses by default a programme that holds a scope and no STATE.md, and has no write path: "
                            "the record is the holding lane's own statement about its target, so a generator here "
                            "would be inventing another lane's record"),
    "knowledge-catalogue.py": (["--check"], [], ["--write"],
                                "`--check` compares the two generated files byte for byte against the rows they "
                                "index and exits 1 on any drift; `--write` regenerates them, which is the repair"),
    "run_register.py": (["--check"], [], [],
                        "`--check` is the only mode that reports a stale register; `--write` regenerates it"),
    "push-base.py": (["--check"], [], [],
                     "`--check` exits 1 when the remote tip is not an ancestor of HEAD, and 6 when the remote cannot "
                     "be read - a push that was not checked is not a pass, so it cannot exit 0 either"),
    "zt_queue.py": (["--check"], [], [],
                    "`--check order` and `--check claim` both exit 1 on a refused row - a step run out of turn, a "
                    "done step with no register row, a step held twice or held past the bar. There is no bare "
                    "`--check`: the loop names the check it runs, so neither half can pass as the other"),
    "zt_gate.py": ([], [], ["--write"],
                   "in `--write` the gate regenerates the derived files it is meant to compare, so a stale "
                   "LEDGER/LANE-BRIEF pair is repaired before anyone sees it"),
    "zt_bind.py": (["--strict"], [], [], "`--strict` is the only flag that turns a refusal into an exit code"),
    "ahead.py": (["--fail-on-stale"], [], [],
                 "`--fail-on-stale` is the only thing that reports a stale register"),
    # scope-gate.py fails by default: exit 2 on a violation, 4 when the scope cannot judge. It has no
    # report-only mode, and giving it one would be the --report shape this check exists to refuse.
    "scope-gate.py": ([], [], ["--report"], "exits 2 on a violation and 4 when a scope cannot judge; there is no report-only mode"),
    "knowledge-lint.py": (["--gate"], ["--report"], [],
                          "`--report` prints the same counts and exits 0 whatever it finds"),
    "knowledge-class-axis.py": (["--check", "--prove"], ["--write"], ["--write"],
                                "`--check` exits 1 on a class file whose generated class-axis block is missing or "
                                "stale, on a row claimed by two class files, and on a row that is neither claimed "
                                "nor listed as unclaimed; `--prove` runs the three refusal cases first, so a rule "
                                "change that stops refusing exits 1 instead of passing quietly; `--write` is the "
                                "repair, and the loop must never repair the block it was asked to judge"),
    "knowledge-wiring.py": (["--gate", "--prove"], [], [],
                            "`--gate` exits 1 on a pointer a lane would fail to find: an entry point that does not "
                            "name the index, an index that does not name a class file, a class file naming a C id "
                            "that is not a row, a pipeline whose next action names no class file, a README count "
                            "the cells do not support; `--prove` seeds each of those five in a temporary tree and "
                            "requires the refusal before it judges this one, and the gate has no write path, so it "
                            "cannot repair what it refuses"),
    "knowledge-serve.py": (["--repo", "--prove"], [], [],
                           "the chain's reading link, in three states: 0 read and recorded, 1 the lint, the wiring or a "
                           "return-edge refusal that is the tree's fault, 2 nothing could be measured - no _knowledge, "
                           "or a return edge that exited 2 - which is never a pass. `--prove` runs its fifteen planted "
                           "cases first, one per state and both directions, so removing the NOT MEASURED state again "
                           "turns the link red on the case written to see it; the link's argv in "
                           "_shared/harness-links.json carries the flag since 2026-12-15. It writes "
                           "_shared/KNOWLEDGE-SERVE.md on every run, which is the evidence artifact it is asked for "
                           "rather than a repair of what it judged"),
    "gen_state.py": (["--check"], ["--write"], [],
                     "`--check` is the mode that exits 1 when `_shared/STATE.md` no longer matches the facts region it "
                     "is generated from; `--write` is the repair and would replace the comparison with the thing it is "
                     "compared against, so the loop never passes it; `--audit` prints the fact lines and judges nothing"),
    "heard_stamp.py": (["--check"], [], [],
                       "`--check` exits 1 on a HEARD.md whose stamp is older than its two-hour bar, and 2 when the stamp "
                       "is missing or unreadable - a third state the loop records as not-measured, never as fresh; the "
                       "script has no write path, because the page is rebuilt by a wake and not by a gate"),
    "check-r8-idle-programme.py": (["--check"], [], [],
                                   "`--check` is the mode that exits 1 on a programme that is dormant with live "
                                   "submission rows, or idle with a declared artefact that is not in the tree and no "
                                   "lane carrying it; the default prints the table and exits 0"),
    "module-evidence-gate.py": (["--prove"], [], [],
                                "`--prove` runs the gate's own seeded cases first and then judges the tree, so a rule "
                                "change that stops refusing turns this red; it exits 1 on a module with no dated evidence "
                                "row, on a baseline entry that no longer resolves (M5), and with `--strict` on any "
                                "baseline entry at all - the baseline is debt that has to reach zero"),
    "secret_scan.py": ([], [], [], "exits 1 on a credential shape by default"),
    "conflict_scan.py": ([], [], [], "exits 1 on a conflict marker by default"),
    "bounty-cadence.py": ([], [], [], "advisory: reports, does not gate"),
    "zt_measure.py": ([], [], [], "advisory: reports, does not gate"),
    "gate-modes.py": (["--repo"], [], [], "this check"),
    "sha-cite.py": (["--prove"], [], [],
                    "`--prove` runs the repository-naming and unresolvable-hash refusal cases before the tree, "
                    "so a rule change that stops refusing cannot pass by leaving the notes clean"),
    "scope-backing.py": (["--prove"], [], [],
                         "`--prove` runs the refusal cases before the tree: a scope naming hosts with no asset row "
                         "behind them must be refused and the hosts named, the same case with a row must not be "
                         "refused, and the placeholder row must back nothing; a rule change that stops refusing "
                         "turns the gate red rather than leaving the ledgers clean"),
    "knowledge-sync-check.py": ([], [], [],
                               "reports drift and exits 1; the --check it calls never writes the mirror, so it "
                               "cannot repair the drift it was asked about"),
    "state-now-gate.py": ([], [], [],
                          "passes through the memory lane's exit code: 0 clean, 1 stale or malformed, 2 not "
                          "measurable, so it can return non-zero and the loop records not-measured separately"),
    "harness-map.py": (["--check"], [], [], "`--check` compares the map to the tree; `--write` would repair it"),
    "table-fragment.py": ([], [], [], "exits 1 on a fragment by default and has no write path, so it cannot "
                          "repair the file it was asked about"),
    "check-map-ids.py": ([], [], [], "exits 1 on an id that does not resolve and has no write path: it "
                        "cannot repair the map it was asked about"),
    "agent-table.py": ([], ["--write"], [], "exits 1 on a refusal with --strict, and on any red row with `--alarms-only` or with `--block-on-alarms`; its `--write` path writes the benchmark and alarm records rather than the table it judges"),
    "agent-table-selftest.py": ([], [], [], "its cases assert behaviour and it exits non-zero the moment one does not hold; it has no mode flag"),
    "harness-run.py": (["--print"], [], [], "`--print` reads the committed chain state: exit 3 when nothing has run, exit 1 when the last run did not pass, so it can say no without re-running the chain and contacting the hosts `fetch` names"),
    "day-scope.py": (["--prove"], [], [],
                     "`--prove` plants four cases first - a plan naming one target, two targets with a third programme's attempt, two targets with nothing outside them, and a stale plan - so a rule change that stops refusing turns this red; the gate refuses a day whose plan names no target, more than two, or a target no programme "
                     "resolves, and a day whose attempt files belong to programmes the plan does not name; it exits 2 "
                     "when the plan is stale or absent, which is not a pass, and it has no write path"),
    "attempt-depth.py": (["--prove"], [], [],
                         "`--prove` plants four cases first - seven minutes with no negative, the same with a written negative, an attempt before the rule, and a date with no window - so a rule change that stops refusing turns this red; the gate refuses an attempt on or after 2026-12-10 that closes under twelve hours with no "
                         "written negative, or that records no duration at all; it exits 2 when there is no attempt to "
                         "judge and has no write path, so it cannot write the duration an attempt owes"),
    "programme-tier.py": (["--prove"], [], [],
                          "`--prove` plants four cases first - a live header above a dated close, the corrected header, a web3 programme live with no park lift, and the same with one - so a rule change that stops refusing turns this red; the gate refuses a `tier:` line that disagrees with the programme's own record, and a "
                          "web3 programme that reads live with no dated line lifting his park; a missing tier line is "
                          "counted and named rather than refused, and the script has no write path"),
    "state-file-guard.py": ([], [], [],
                            "refuses by default a commit whose whole content is the loop's own state files, and a "
                            "staged one; it has no write path, so it cannot repair the commit it refuses. Added to the "
                            "gate list on 2026-12-10 without a row here, which this check caught on its next run"),
    "gen_resume.py": (["--check"], ["--write"], [],
                      "`--check` compares RESUME.md against the tree it is generated from; `--write` regenerates it, "
                      "which is the repair, and a loop that repaired the page it was asked to judge would never report "
                      "it stale. Nothing ran this generator until 2026-12-10, which is why RESUME.md was stale"),
    "gen_state_now.py": (["--check"], ["--write"], [],
                         "`--check` refuses a stamp behind the commit that carries STATE-NOW.md; `--write` writes the "
                         "stamp as the moment of the rewrite, so a loop that wrote it would be stamping its own clock "
                         "instead of measuring the file's history"),
    "payload-presence-check.py": ([], ["--allow-absent"], ["--allow-absent"],
                                  "exits 1 by default on a row stating a payload no capture it cites carries; "
                                  "`--allow-absent` prints the same finding and exits 0, which is the shape this check "
                                  "exists to refuse. Until 2026-12-10 the exit-0 report was the only path it had, so it "
                                  "named an absent payload and passed"),
    "state-now-check.py": (["--root"], [], [],
                           "exits 1 by default on a STATE-NOW.md that is stale, over its line cap or missing a section, "
                           "and on an undated line in DECISIONS.md; it takes `--root`, not `--repo`, and `--over-bar` is "
                           "the estate push's mode rather than the loop's"),
    "patch-base.py": (["--prove"], [], [],
                      "`--prove` runs its seven planted refusal cases, which is the only tree-level mode: a bare run "
                      "prints NO PATCH and exits 0, so a row without it would pass by doing nothing, and `--patch` "
                      "judges one patch and belongs on the path that applies one"),
    "section-parity.py": ([], [], [],
                          "exits 1 when the incoming generator's output drops a section RESUME.md carries by name, 3 "
                          "CANNOT CHECK when there is no feed to generate from - a 3 is not a pass - and it has no "
                          "write path, so it cannot write the section it refuses to lose"),}

HYPHEN_NAME = re.compile(r'\b([A-Za-z0-9_]+-[A-Za-z0-9_-]+)=')
GITHUB_ENV = re.compile(r'>>\s*"?\$GITHUB_ENV"?')
ENV_REF = re.compile(r'\$\{\{\s*env\.([A-Za-z0-9_-]+)\s*\}\}')


def gates_from_loop(repo):
    """The loop's own gate list, read from the source rather than imported."""
    path = os.path.join(repo, "scripts", "gate-loop.py")
    if not os.path.isfile(path):
        return None, [f"no {path}: the loop that this check exists for is not here"]
    tree = ast.parse(open(path, encoding="utf-8").read())

    class Subst(ast.NodeTransformer):
        """`sys.executable` is the only non-literal in the list; it is the interpreter, not the mode."""

        def visit_Attribute(self, node):
            return ast.copy_location(ast.Constant(value="python"), node)

    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "GATES" for t in node.targets):
            try:
                return ast.literal_eval(ast.fix_missing_locations(Subst().visit(node.value))), []
            except ValueError as e:
                return None, [f"GATES is not a literal list ({e}), so its modes cannot be checked"]
    return None, ["no GATES assignment in scripts/gate-loop.py"]


def check_modes(gates):
    out = []
    for entry in gates:
        name, cmd = entry[0], entry[1]
        script = os.path.basename(cmd[1]) if len(cmd) > 1 else ""
        if script not in MODES:
            out.append(f"`{name}` runs `{script}`, which has no fail mode written down here: add it to MODES "
                       f"with the flag that makes it able to return non-zero")
            continue
        need, forbid, forbid_loop, why = MODES[script]
        for f in need:
            if f not in cmd:
                out.append(f"`{name}` runs `{script}` without `{f}`: {why}")
        for f in forbid:
            if f in cmd:
                out.append(f"`{name}` runs `{script}` with `{f}`: {why}")
        for f in forbid_loop:
            if f in cmd:
                out.append(f"`{name}` runs `{script}` with `{f}`: {why}")
    return out


def check_names(gates):
    """Two gates with one name: the loop keys its state by name, so one verdict overwrites the other."""
    out, seen = [], {}
    for entry in gates:
        seen[entry[0]] = seen.get(entry[0], 0) + 1
    for name, n in sorted(seen.items()):
        if n > 1:
            out.append(f"`{name}` is the name of {n} gate(s) in scripts/gate-loop.py: the loop keys its state by "
                       f"name, so one verdict overwrites the other and the closing count names it twice - give the "
                       f"second entry its own name")
    return out


def job_of(lines):
    """{line number: job name} for a workflow, so a rule can be written against the job rather than the line."""
    out, job, inside = {}, "", False
    for n, line in enumerate(lines, 1):
        if re.match(r"^jobs:\s*$", line):
            inside = True
            continue
        if inside and re.match(r"^\S", line):
            inside = False
        if inside:
            m = re.match(r"^  ([A-Za-z0-9_-]+):\s*$", line)
            if m:
                job = m.group(1)
        out[n] = job
    return out


def check_workflow_modes(repo, gate_scripts):
    """A workflow may regenerate, but it may not drop the flag that lets the gate refuse."""
    out = []
    d = os.path.join(repo, ".github", "workflows")
    if not os.path.isdir(d):
        return out
    for name in sorted(os.listdir(d)):
        if not name.endswith((".yml", ".yaml")):
            continue
        text = open(os.path.join(d, name), encoding="utf-8").read().splitlines()
        jobs = job_of(text)
        writer_calls, checked = {}, {}
        for n, line in enumerate(text, 1):
            for script in gate_scripts:
                if script not in MODES:
                    continue
                # The script has to be the file the command runs, not a suffix of a longer name:
                # `claim_check.py` is a different script from `check.py`, and a rule that reads it as
                # `check.py` demands a `--check` flag that script does not have. Only whole path
                # components count, and the flags are what follows the matched name.
                m = re.search(r"\bpython3?\s+(?:\S*/)?" + re.escape(script) + r"(?=\s|$|['\"])", line)
                if not m:
                    continue
                cmd = line[m.end():].split("#")[0].split()
                need, forbid, _loop, why = MODES[script]
                writer = [f for f in WRITERS.get(script, []) if f in cmd]
                if writer:
                    # A writer is judged with its job, not on its own line: see the note over WRITERS.
                    job = jobs.get(n, "?")
                    writer_calls.setdefault((job, script), []).append((n, writer[0]))
                # A step whose job is to regenerate is not a verdict: it may write. What it may never do
                # is use the mode that prints the same numbers and exits 0.
                for f in ([] if ("--write" in cmd or writer) else need):
                    if f not in cmd:
                        out.append(f".github/workflows/{name}:{n} runs `{script}` without `{f}`: {why}")
                for f in forbid:
                    if f in cmd:
                        out.append(f".github/workflows/{name}:{n} runs `{script}` with `{f}`: {why}")
                if "--check" in cmd:
                    checked.setdefault((jobs.get(n, "?"), script), []).append(n)
        for (job, script), calls in sorted(writer_calls.items()):
            if (job, script) in checked:
                continue
            need, _forbid, _loop, why = MODES[script]
            lines = ", ".join(str(n) for n, _f in calls)
            out.append(f".github/workflows/{name}: job `{job}` runs `{script} {calls[0][1]}` at line {lines} and "
                       f"never runs `{need[0]}` in the same job: the writer is not a verdict, so the job must also "
                       f"run the fail mode - {why}")
    return out


def check_workflows(repo, gate_scripts):
    out = []
    d = os.path.join(repo, ".github", "workflows")
    if not os.path.isdir(d):
        return out
    for name in sorted(os.listdir(d)):
        if not name.endswith((".yml", ".yaml")):
            continue
        path = os.path.join(d, name)
        for n, line in enumerate(open(path, encoding="utf-8").read().splitlines(), 1):
            for script in gate_scripts:
                if script not in line:
                    continue
                tail = line.split(script, 1)[1]
                if re.search(r"\|\s*\w", tail) or "$(" in tail:
                    out.append(f".github/workflows/{name}:{n} reads `{script}`'s exit code through a pipe or a "
                               f"command substitution: the status is the last command's, not the gate's")
            if GITHUB_ENV.search(line):
                for m in HYPHEN_NAME.finditer(line):
                    out.append(f".github/workflows/{name}:{n} writes `{m.group(1)}` into GITHUB_ENV: bash cannot "
                               f"assign a name with a hyphen, so the value a later step reads is empty")
            for m in ENV_REF.finditer(line):
                if "-" in m.group(1):
                    out.append(f".github/workflows/{name}:{n} reads `env.{m.group(1)}`: a hyphenated name is not "
                               f"an environment variable")
    return out


def prove():
    """The shapes this rule must refuse, and the one it must not. Returns the exit code."""
    import tempfile
    bad = []
    head = "jobs:\n  loop:\n    steps:\n      - name: assign\n        run: |\n"
    writer = '          python3 scripts/assign-loop.py --repo . --assign --run "$GITHUB_RUN_ID"\n'
    checker = "          python3 scripts/assign-loop.py --repo . --check\n"
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, ".github", "workflows"))
        open(os.path.join(d, ".github", "workflows", "x.yml"), "w", encoding="utf-8").write(head + writer)
        defects = check_workflow_modes(d, ["assign-loop.py"])
        if not defects or "never runs `--check`" not in defects[0]:
            bad.append("a job that writes the queue and never runs --check was not refused")
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, ".github", "workflows"))
        open(os.path.join(d, ".github", "workflows", "x.yml"), "w", encoding="utf-8").write(head + writer + checker)
        defects = check_workflow_modes(d, ["assign-loop.py"])
        if defects:
            bad.append("a job that runs --assign and then --check was refused: " + defects[0])
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, ".github", "workflows"))
        open(os.path.join(d, ".github", "workflows", "x.yml"), "w", encoding="utf-8").write(
            head + "          python3 scripts/assign-loop.py --repo . --prove\n")
        defects = check_workflow_modes(d, ["assign-loop.py"])
        if not defects:
            bad.append("a job that ran only --prove, which judges no queue, was not refused")
    dupes = check_names([("a", ["python", "x.py"], True, ""), ("a", ["python", "y.py"], True, "")])
    if not dupes:
        bad.append("two gates sharing one name were not refused")
    distinct = check_names([("a", ["python", "x.py"], True, ""), ("b", ["python", "y.py"], True, "")])
    if distinct:
        bad.append("two gates with distinct names were refused: " + distinct[0])
    if bad:
        print("gate-modes/1  PROVE DEFECTS (%d)" % len(bad))
        for b in bad:
            print("  " + b)
        return 1
    print("gate-modes/1  PROVE CLEAN  five planted cases: a job that runs the writer and never --check is refused, "
          "the same job with --check is clean, a job that runs only --prove is refused, two gates sharing one name "
          "are refused, and two gates with distinct names are not")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="gate-modes")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--prove", action="store_true", help="run the planted cases before the tree")
    a = ap.parse_args(argv)
    if a.prove:
        return prove()
    gates, defects = gates_from_loop(a.repo)
    if gates is not None:
        defects += check_names(gates)
        defects += check_modes(gates)
        scripts = {os.path.basename(g[1][1]) for g in gates if len(g) > 1 and len(g[1]) > 1}
        defects += check_workflows(a.repo, scripts)
        defects += check_workflow_modes(a.repo, scripts)
    if defects:
        print(f"gate-modes/1  DEFECTS ({len(defects)})")
        for d in defects:
            print(f"  {d}")
        return 1
    # The count carries its scope. On 2026-12-10 two tools in this estate printed different gate counts for the same
    # tree - 77 here and 64 somewhere else - and neither line said what it was counting, so "the gates are green" meant
    # two different things to two readers. This number is the length of the GATES list in scripts/gate-loop.py, and it
    # says so; a number that counts something else has to say that too rather than borrowing this word.
    print(f"gate-modes/1  CLEAN  {len(gates)} gate(s) - the length of the GATES list in scripts/gate-loop.py, which is "
          f"what the loop runs: each runs in a mode that can return non-zero, and no workflow reads a gate's exit code "
          f"through a pipe or into a name bash cannot parse")
    return 0


if __name__ == "__main__":
    sys.exit(main())


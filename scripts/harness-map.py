#!/usr/bin/env python3
"""harness-map - what runs, from where, and what nothing runs.

The estate's own answer to "is this real or is it claimed". Three questions, each answered from the
tree rather than from prose:

  * every gate in the loop, what it is for, and whether a seeded defect has ever turned it red;
  * every script, and what invokes it: the loop, a workflow, another script, or a documented command;
  * every script that nothing invokes, which is a script that will rot without anyone noticing.

    python3 scripts/harness-map.py --repo . --write     # rewrite _shared/HARNESS-MAP.md
    python3 scripts/harness-map.py --repo . --check     # exit 1 if the file is stale; prints tools with no caller
"""
from __future__ import annotations

import argparse
import hashlib
import ast
import glob
import json
import os
import re
import sys

IMPORT = re.compile(r"^\s*(?:import|from)\s+([A-Za-z0-9_]+)")


def command_re(script):
    """A line that tells a person to run this script: an interpreter, then a path to it.

    A document naming a script is not a caller. A document that says `python3 scripts/foo.py ...` is an
    instruction to a person, which is a different thing and a real way for a tool to be used; the map
    records it as run by hand, with the document and the command, rather than as wired.
    """
    return re.compile(r"(?:python3?|bash|sh|node)\s+[^\n`'\"]*scripts/" + re.escape(script))

# A tool with no caller and a tool with no input look identical from the tree, and they are not the same
# thing. These two read files off local disk, and the files they exist for cannot be fetched from where
# this runs: the Superdrug bundles are refused by Akamai from a datacenter egress (Access Denied on www.,
# api. and media.), so the corpus is only readable inside the signed-in browser page and nine megabytes
# cannot come back through a tool result. Recorded here so nobody reads the count as dead code.
# A third state, and the reason is the point: a tool whose caller simply is not running today is not dead
# code and is not waiting on an input either. The reason is written here so the count is legible.
UNUSED = {
    "heard.py": "the producer of `_shared/HEARD.md`, the page the half-hour timeline job reads when it exists. It takes a dump of the observation database as input (`--in dump.json`), so there is no run the loop can make without one; the job that holds the dump runs it. Not wired, and it says so rather than being called by something to look wired. Written by the chat lane, 2026-12-12 01:23.",
    "land-lane.py": "the landing route for a lane that cannot push: it copies a file a lane hands over, commits it with the lane and the sha256 in the message, and pushes through the pre-push gates. A person runs it when a lane hands a file over, which is the only moment it has anything to do; wiring it as a gate would mean a gate with no input. Written by the chat lane, 2026-12-12.",
    "visibility-gate.py": "built on 2026-12-10 to refuse making a repository public while its history carries a credential shape. It is not wired into the loop because the loop runs on the tree and the decision it guards is made at the repository, not at a push - and the repository is private, so nothing it would refuse can happen tonight. Wiring it belongs with the decision to change visibility, which is main's and not a lane's",
    "hubstaff-census.py": "a one-off count, not a gate: how many requests the Hubstaff attempt record can point at, per file, which produced the 44 pointable requests over 27 paths against a ceiling of 107. It is kept because that number is quoted in the lane's report and a reader should be able to re-derive it, and it is not wired because a census of a finished lane is not a check that should refuse a push",
    "row-prose-claims.py": "built and proven on 2026-12-10 with four planted cases, and NOT wired into the loop: main decides that, and it says so rather than being called by something to look wired. It reads `programmes/swisscom/BOARD.md` and refuses a terminal row whose next action describes work in progress - the shape the board generator itself carried until 18:17, when it printed that a legitimately closed row being listed as closed was the defect",
    "wp-callable-hunt.py": "no WordPress lane is live today, and the 3,097-plugin pool it would hunt is in "
                           "bounty-research",
    "payload-presence-check.py": "an audit report, not a gate - its own docstring says the exit code is 0 either way "
                                 "and that making it a gate needs the absences triaged first. Nothing calls it, and it "
                                 "names one absence today (C22 cites X34 for a payload absent from that capture), so "
                                 "wiring it as a blocking gate would make the loop red on a row nobody has judged yet",
    "zt_cdp.py": "the CDP reference transport, and T2 - the transport it exists for - is recorded as unavailable: the "
                  "cloud browser exposes no CDP header-override surface, and a locally launched headless Chrome is the "
                  "datacenter scripted client the edge refuses. The records are "
                  "programmes/superdrug/plan/2026-12-09-web-xss-request-sheet.md section 1 (\"why T2 is not available\") "
                  "and programmes/superdrug/EDGE-ACCESS.md line 17 (the scripted client refused with an Akamai 403). "
                  "It is kept, not deleted, because it is the contract a transport would be built on "
                  "(FINISH-LINES.md, the attributed transport row): a script that holds a measured gap is not an "
                  "orphan. It also writes a HAR 1.2 record of each "
                  "session (`--har DIR --session NAME`), so a two-session or two-tenant pass leaves the request as "
                  "well as the reply; the redaction and refusal rules are in its docstring and `--prove` runs "
                  "them offline",
    "push.py": "called by people and by the page, never by another script: it is the documented way to push, and a "
               "caller inside scripts/ would be one more thing that could be edited to skip the gate",
    "link-verdict.py": "invoked only through the four harness chain entries to capture their exact command result",
    "link-verdict-selftest.py": "the harness loop runs its seeded control/refusal tests as a blocking gate",
    "confirmed-by-check.py": "a measurement tool for local class records, not part of the target-to-report gate",
    "printed-request-check.py": "a measurement tool for local class request-shape records, not part of the target-to-report gate",
    "agent-registry-check.py": "asks whether every row in `_shared/AGENT-TASKS.md` names an agent that exists - the shape that let wakes fire with no agent behind them. It cannot run on a push: it needs the scheduler's own answer as `--tasks-json`, and a push has no scheduler (it exits 2 CANNOT CHECK without that file). What would wire it is a lane that holds the task list running it and committing the answer.",
    "asset-inventory-diff.py": "compares a programme's asset list today against yesterday. It needs two days of asset files, which only a running recon lane holds; nothing calls it and no push has the second day.",
    "branch-cleanup-plan.py": "builds a branch-cleanup list that can prove what it is about. A person runs it before pruning branches; a push has nothing to prune.",
    "branch-cleanup-apply.py": "deletes the branches a plan lists, re-proving each at the moment of deletion. It acts on the remote, so it is never a push-time check.",
    "cross-lane-dupe.py": "the duplicate check between lanes that the drawing claimed and the estate did not have. It needs two lanes' queues at once, which no push holds.",
    "cvss_test.py": "the CVSS arithmetic checked against published scores. It exits 0 today (0 failures) and nothing runs it, so the arithmetic is proven only when a person types it - a one-line gate that nobody has wired.",
    "programme-readme.py": "writes one README per programme from the programme's own files. It writes, so it is a person's run rather than a gate.",
    "programme-record.py": "names the two files a programme is missing when a finding cannot become a submission. It reports, and nothing consumes the report.",
    "target-replace.py": "drops a target he cannot enter and puts another in its place, by rule. That is a decision about the record, not a check on a push.",
    "technique-source-check.py": "asks whether the URL a techniques block cites is the programme's own policy page. It exits 0 today, with 10 programmes carrying no block to check.",
    "techniques_audit.py": "audits every programme record for a techniques block and exits 6 today: 42 of 52 carry one and 10 fail closed. Wiring it would make the loop red on those 10, which is a decision about the records rather than about this map.",
    "test_asset_events.py": "the cases that prove the door, the key and the audit trail. It takes no `--repo` and is run as a test file, and no runner in this repository calls it.",
}
INPUTS = {
    "corpus-index.py": "needs a local bundle tree - the bundles are not reachable from a datacenter egress "
                       "(Akamai returns Access Denied on www., api. and media.), so the corpus is only readable "
                       "inside the signed-in browser page and 9 MB cannot come back through a tool result",
    "yara-scan.py": "needs a local bundle tree - it scans files on disk, and the files it would scan are the "
                    "same ones that cannot be fetched from a datacenter egress",
    "mcp/rank2.py": "needs an MCP server to talk to; until then it is not callable in a gate, and it is not "
                    "scheduled, which is why the owner's ruling of 2026-12-12 08:11 left its inter-request sleep "
                    "at the _shared/PACING.json default rather than exempting it (stated in _shared/TOOL-SURFACE.md)",
}


def gates(repo):
    path = os.path.join(repo, "scripts", "gate-loop.py")
    tree = ast.parse(open(path, encoding="utf-8").read())

    class Subst(ast.NodeTransformer):
        def visit_Attribute(self, node):
            return ast.copy_location(ast.Constant(value="python"), node)

    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "GATES" for t in node.targets):
            return ast.literal_eval(ast.fix_missing_locations(Subst().visit(node.value)))
    return []


def proof(repo):
    """gate -> (proven, note), from the loop's own rule rather than a second copy of it.

    The map and the loop answer one question about one tree, and two copies of a rule drift. On 2026-12-09 they
    had: the map read 29 gates proven against the loop's 33, because it knew none of the three doors the loop had
    grown - the alias from `start-here` to the selftest's `gen-start-here` case, a gate whose own argv is its case
    table, and `--prove` - and it read the wrong key out of the selftest's record, so every row it did prove
    printed `yes - ` with nothing named after the dash. So this asks the loop for its map: a gate the loop prints
    `[proven: ...]` for is proven here, with the loop's own reason after the dash, and a gate the loop cannot
    prove is unproven here by construction. `--check` still compares this file against the tree, so a map left
    behind by a rule change is refused rather than read.
    """
    import importlib.util
    path = os.path.join(repo, "scripts", "gate-loop.py")
    spec = importlib.util.spec_from_file_location("gate_loop_for_map", path)
    if spec is None or spec.loader is None:
        return {}
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if not hasattr(module, "proof_map"):
        raise RuntimeError("%s has no proof_map(): the map reads the loop's proof rule from there rather than "
                           "keeping a second copy of it" % os.path.relpath(path, repo))
    raw, _why, _findings, _reported = module.proof_map(repo)
    # The loop resolves its own aliases at lookup time (`start-here` is proven by the selftest's `gen-start-here`
    # case), so the map asks for the same name the loop does rather than reading the selftest's keys directly.
    alias = getattr(module, "SELFTEST_ALIAS", {})
    out = {}
    for name, *_rest in getattr(module, "GATES", []):
        proven, note = raw.get(alias.get(name, name), (False, "no seeded case for this check"))
        out[name] = (bool(proven), note)
    return out


def module_paths(repo):
    """Every module under `scripts/`, by path relative to it: the set the module rule counts.

    This read `scripts/*.py` until 2026-12-16, so the map could not see the seven modules in `scripts/mcp/`,
    `scripts/recon/` and `scripts/tests/` that `module-evidence-gate.py` counts, and two instruments in the
    same tree answered "how many scripts" with 208 and 215. A map with a hole is the defect it exists to
    report, so the set here is the tree's, and `__init__.py` is excluded for the same reason the module rule
    excludes it: it is not a module that can run.
    """
    out = []
    base = os.path.join(repo, "scripts")
    for dirpath, _dirs, files in os.walk(base):
        for fn in files:
            if not fn.endswith(".py") or fn == "__init__.py":
                continue
            out.append(os.path.relpath(os.path.join(dirpath, fn), base).replace(os.sep, "/"))
    return sorted(out)


def references(repo, mentions=None, manual=None):
    """script -> list of places it runs, from the tree only.

    `mentions` collects documents that name a script, and `manual` collects scripts a document tells a
    person to run, with the document and the command. Neither is a caller: they are recorded so a row
    can say which of the three it is - wired, run by hand, or nothing at all.
    """
    scripts = module_paths(repo)
    base_of = {os.path.basename(s): s for s in scripts}
    refs = {s: [] for s in scripts}
    for name, cmd, _blocking, why in gates(repo):
        for part in cmd:
            key = base_of.get(os.path.basename(str(part)))
            if key:
                refs[key].append(f"gate `{name}` - {why}")
    for wf in sorted(glob.glob(os.path.join(repo, ".github", "workflows", "*.y*ml"))):
        text = open(wf, encoding="utf-8").read()
        for s in scripts:
            if f"scripts/{s}" in text:
                refs[s].append(f"workflow `{os.path.basename(wf)}`")
    # A script run through subprocess names itself in a string, not in an import, and the map read that as an
    # orphan: scripts/lease.py is called by scripts/gate-loop.py and was reported as "nothing invokes it" on
    # 2026-12-07, which would have pushed it towards being deleted or excused. A string constant naming the file
    # is a reference. A comment is not, so this reads the AST rather than the text.
    for here in scripts:
        path = os.path.join(repo, "scripts", here)
        if here == "harness-map.py":
            continue          # this file's INPUTS/UNUSED tables name scripts by string; the record of a
            #                   state is not a caller, and counting it made every declared tool read
            #                   "run by harness-map.py" instead of showing its stated reason
        try:
            tree = ast.parse(open(path, encoding="utf-8").read())
        except SyntaxError:
            continue
        named = set()
        # A docstring is a string constant, so reading every constant made a script that another script only
        # writes about look wired: four rows read "run by X" on 2026-12-09 where X's only mention of it was in
        # its own docstring. Prose is not a caller whichever file it sits in, so docstrings are excluded here.
        prose = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                body = getattr(node, "body", [])
                if (body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant)
                        and isinstance(body[0].value.value, str)):
                    prose.add(id(body[0].value))
        # A path held in a variable is data a script compares or prints, not a call. On 2026-12-09 patch-base.py
        # carried `REAL_PATH = "scripts/target-plan.py"` as a prove fixture, and this map printed "run by
        # patch-base.py" against target-plan.py: a generated line asserting a call that does not exist. The map is
        # read as evidence, so a mention held in a variable is excluded the same way a docstring is.
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant) \
                    and isinstance(node.value.value, str):
                prose.add(id(node.value))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in prose:
                named.add(node.value)
        for target in scripts:
            if here == target:
                continue
            if f"scripts/{target}" in named or os.path.basename(target) in named:
                refs[target].append(f"run by `{here}`")

    for here in scripts:
        mod = os.path.basename(here)[:-3].replace("-", "_")
        for other in scripts:
            if other == here:
                continue
            for line in open(os.path.join(repo, "scripts", other), encoding="utf-8").read().splitlines():
                m = IMPORT.match(line)
                if m and m.group(1) == mod:
                    refs[here].append(f"imported by `{other}`")
                    break
    import subprocess
    md = subprocess.run(["git", "-C", repo, "ls-files", "*.md"], capture_output=True, text=True).stdout.split()
    for doc in md:
        if doc.endswith("HARNESS-MAP.md"):
            continue          # the map is this tool's output; counting it as a caller would make every row wired
        try:
            text = open(os.path.join(repo, doc), encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        for s in scripts:
            if f"scripts/{s}" not in text:
                continue
            if mentions is not None:
                mentions.setdefault(s, []).append(f"named in `{doc}`")
            if manual is not None and s not in manual:
                for line in text.splitlines():
                    m = command_re(s).search(line)
                    if m:
                        tail = line[m.start():]
                        cut = tail.find("`")
                        if cut > 0:
                            tail = tail[:cut]
                        cmd = " ".join(tail.split())
                        # a sentence's full stop is not part of the command; the dot in "--repo ." is
                        if len(cmd) > 1 and cmd.endswith(".") and cmd[-2] != " ":
                            cmd = cmd[:-1]
                        manual[s] = (doc, cmd[:140])
                        break
    return refs


def fingerprint(repo):
    """What this file exists to catch: the gate set and the script inventory, by identity and not by body.

    A map that goes stale because a gate's body changed is a map that is red most days, and a check nobody can
    keep green is a check nobody reads. So `--check` compares this fingerprint - gate name, blocking flag and
    command, plus every script basename - and a change inside a gate is a prose drift, reported and not failed.
    A gate that is added, removed, renamed or re-commanded still changes the fingerprint, which is the whole
    point (ruling by main, 2026-12-09).
    """
    lines = []
    for name, cmd, blocking, _why in gates(repo):
        lines.append("gate|%s|%s|%s" % (name, "blocking" if blocking else "advisory", " ".join(cmd)))
    for script in sorted(references(repo)):
        lines.append("script|%s" % script)
    body = "\n".join(lines)
    return lines, hashlib.sha256(body.encode("utf-8")).hexdigest()


MARKER = "<!-- harness-map-fingerprint: %s -->"


def render(repo):
    mentions, manual = {}, {}
    refs = references(repo, mentions, manual)
    pr = proof(repo)
    _fp_lines, fp = fingerprint(repo)
    L = ["# HARNESS-MAP", "", MARKER % fp,
         "",
         "The line above is the identity this file is checked against: every gate by name, blocking flag and command,",
         "and every script. `--check` fails when that set changes and reports prose drift without failing, so a change",
         "inside a gate does not turn this file red.", "",
         "Generated by `scripts/harness-map.py --write` from the tree, not written by hand. Every row is a path",
         "that exists at the commit this file was built from; a row naming something that is not there is the",
         "defect this file exists to prevent.", "",
         "## Gates, in the order the loop runs them", "",
         "| Gate | What it refuses | Proven by a seeded defect |", "| --- | --- | --- |"]
    for name, cmd, blocking, why in gates(repo):
        proven, note = pr.get(name, (False, "no seeded case for this check"))
        L.append(f"| `{name}` | {why} | {'yes - ' + note if proven else 'NO - ' + (note or 'unproven')} |")
    waiting = [s for s in refs if s in INPUTS and not refs[s]]
    unused = [s for s in refs if s in UNUSED and not refs[s]]
    # A script a person runs deliberately is not an orphan and is not wired: it is a manual tool, and the
    # document that tells a person to run it, with the command, is the record. A bare mention is neither.
    by_hand = [s for s in refs if not refs[s] and s in manual and s not in INPUTS and s not in UNUSED]
    orphans = [s for s, r in refs.items()
               if not r and s not in INPUTS and s not in UNUSED and s not in manual]
    L += ["", "## Scripts", "",
          "| Script | Runs from |", "| --- | --- |"]
    for s in sorted(refs):
        if s in INPUTS and not refs[s]:
            where = "waiting on an input, not on a caller: " + INPUTS[s]
        elif s in UNUSED and not refs[s]:
            where = "unused for now, with the reason: " + UNUSED[s]
        elif not refs[s] and s in manual:
            doc, command = manual[s]
            where = (f"run by hand: `{command}` in `{doc}` - no gate, workflow or import reaches it, and a "
                     "document that tells a person to run it is the record, not a caller")
        else:
            where = "; ".join(dict.fromkeys(refs[s])) or "**nothing runs this**"
            if not refs[s] and mentions.get(s):
                where += " - " + ", ".join(dict.fromkeys(mentions[s])) + ", but a mention is not a caller"
        L.append(f"| `scripts/{s}` | {where} |")
    L += ["", f"**tools waiting on an input: {len(waiting)}**"
          + (": " + ", ".join(f"`scripts/{s}`" for s in waiting) if waiting else ""),
          "", f"**tools unused with a stated reason: {len(unused)}**"
          + (": " + ", ".join(f"`scripts/{s}`" for s in unused) if unused else ""),
          "", f"**tools a person runs by hand, with the document and the command: {len(by_hand)}**"
          + (": " + ", ".join(f"`scripts/{s}`" for s in by_hand) if by_hand else ""),
          "", f"**tools with nothing running them and nobody told to: {len(orphans)}**"
          + (": " + ", ".join(f"`scripts/{s}`" for s in orphans) if orphans else ""), "",
          "## Workflows", ""]
    for wf in sorted(glob.glob(os.path.join(repo, ".github", "workflows", "*.y*ml"))):
        L.append(f"- `.github/workflows/{os.path.basename(wf)}`")
    L.append("")
    return "\n".join(L), orphans, by_hand


def main(argv=None):
    ap = argparse.ArgumentParser(prog="harness-map")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    text, orphans, by_hand = render(a.repo)
    path = os.path.join(a.repo, "_shared", "HARNESS-MAP.md")
    if a.write:
        open(path, "w", encoding="utf-8").write(text)
        print(f"wrote {path}: {len(gates(a.repo))} gate(s), {len(references(a.repo))} script(s), "
              f"orphans {len(orphans)}, run by hand {len(by_hand)}")
        return 0
    have = open(path, encoding="utf-8").read() if os.path.isfile(path) else ""
    _fp_lines, fp = fingerprint(a.repo)
    found = re.search(r"<!-- harness-map-fingerprint: ([0-9a-f]{64}) -->", have or "")
    if not found or found.group(1) != fp:
        print("harness-map/1  DEFECT  the gate or script set changed since this file was written: run "
              "`python3 scripts/harness-map.py --repo . --write` and commit it")
        if not found:
            print("  the file carries no fingerprint line, so it predates this check")
        return 1
    if have != text:
        print("harness-map/1  NOTE  the prose has drifted from the tree (a gate's body or a document changed); "
              "run `--write` when convenient - this is not a failure, the gate set is unchanged")
    # A tool a lane runs by hand has no caller in the tree; that is the third state, derived from the
    # document that tells a person to run it, and it is printed here rather than left as a count. The
    # counts below are the same three lists the file prints, so a number and its list cannot disagree.
    refs_now = references(a.repo)
    waiting = [s for s in refs_now if s in INPUTS and not refs_now[s]]
    unused = [s for s in refs_now if s in UNUSED and not refs_now[s]]
    if orphans:
        # The states above are the ways a script can be reachable in intent without a caller: waiting on an
        # input, unused with a reason, or run by hand under a document that says how. Anything else is a
        # script nothing runs, nobody is told to run, and nobody has said why - the claim-shaped thing this
        # file exists to find.
        print(f"harness-map/1  DEFECT  {len(orphans)} script(s) that nothing invokes, nobody is told to run, and "
              f"no stated reason for: "
              + ", ".join(f"scripts/{s}" for s in orphans)
              + " - wire it, tell a person to run it in a document, or record why in INPUTS/UNUSED in "
                "scripts/harness-map.py")
        return 1
    print(f"harness-map/1  CLEAN  {len(gates(a.repo))} gate(s) - the same GATES list in scripts/gate-loop.py that the "
          f"loop runs - and {len(references(a.repo))} script(s); "
          f"tools waiting on an input: {len(waiting)}; tools unused with a stated reason: {len(unused)}; "
          f"tools a person runs by hand: {len(by_hand)}; tools with nothing running them and nobody told to: 0")
    return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())

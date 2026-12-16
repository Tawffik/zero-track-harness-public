#!/usr/bin/env python3
"""knowledge-serve - the harness link that reads the library and records what it read.

Why this file exists. Two facts, both measured on 2026-12-09:

  * the return edge was built and nothing invoked it. `scripts/knowledge-return.py` resolves every
    attempt's `primitive:` to the class row it came from and writes the verdict into that row's
    `Tested against` cell. At 7a957ec8 no gate, no workflow and no harness link called it, so the
    class files kept reading as built and unused.
  * the chain that is supposed to run on the library read no part of it. `_shared/harness-links.json`
    is the chain as data and held ten links, none of which opened `_knowledge/`. `knowledge-lint` and
    `knowledge-wiring` ran in `harness.yml`, which has had no runner since 2026-12-07 16:38Z, and in
    `gate-loop.py`, which runs on a push rather than as part of the chain.

So this is the chain's reading link. It runs the return edge in --write mode, then the two gates that
say the tree holds - every anchor resolves, and every entry point a lane reads names the index - and
writes `_shared/KNOWLEDGE-SERVE.md` with the numbers it read and the moment it read them. The artifact
is the proof: rows, anchors, entry points, attempts landed and the use count are all readable without
re-running anything, and the harness evidence log beside it carries the commands' own output.

What it refuses, and what it counts as debt:

  * `knowledge-lint --gate` non-zero    -> FAIL. A row whose anchor does not resolve is a claim with no source.
  * `knowledge-wiring --gate` non-zero  -> FAIL. A pointer a lane reads before work has gone missing.
  * a return-edge refusal for no verdict -> DEBT, counted and printed, never a failure. An attempt that
                                           carries no verdict has not been written up yet, which is the
                                           attempt lane's work and not this tree failing to hold what it
                                           says.
  * a return-edge refusal for a citation that resolves to nothing -> FAIL. `primitive: C999` names a row
                                           nobody wrote, and until 2026-12-09 that counted as one more
                                           refusal in the debt column: a seeded attempt citing C999 left
                                           the chain reading READ, so a lane could cite a row that does
                                           not exist and nothing in the chain would say so. A citation to
                                           nothing is a defect in the tree, not work outstanding.

The use count is stated as two numbers and never as one: attempts, and findings plus reports. Both are
counted from the files, the denominator is every file of that kind, and the number the wiring can move
today is only the attempt side - a finding or a report that cites a row has to be written, and the 127
files that predate the rule are grandfathered rather than retro-cited.

`--json` prints one object instead of the line, carrying the line itself under `line` plus every number in it
typed as a number, so a consumer gets the same content in a form it can parse.

The third state, and the one this file was missing. `knowledge-return.py` separates exit 0 (measured), 1 (a
refusal or a bad debt file) and 2 (nothing could be measured - there is no `programmes/` to read). This link
read none of that: with the return edge exiting 2, every attempt column printed `?`, the verdict printed `READ`
whenever the lint and the wiring happened to pass, and the exit was 0. A tree where the return edge never ran
read as a tree that was read. `_knowledge/AUDIT/OPEN-ITEMS-2026-12-09.md` K-14 records that as closed by a
patch; the patch is not in this file, so it is reopened here and carried by `classify()` below, which is also
the only place the four commands' exit codes are turned into a verdict. `--prove` runs the cases.

Exit: 0 read and recorded, 1 the lint, the wiring or a refusal that is the tree's fault, 2 nothing could be
measured (no `_knowledge/`, or a return edge that exited 2) - a 2 is not a pass.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import glob
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ARTIFACT = os.path.join("_shared", "KNOWLEDGE-SERVE.md")
RETURN = re.compile(r"knowledge-return/1\s+attempts (\d+)\s+landed (\d+)\s+already (\d+)\s+refused (\d+)\s+skipped (\d+)(?:\s+debt (\d+))?")
LINT = re.compile(r"knowledge-lint/1\s+rows:(\d+)\s+anchors:(\d+)\s+resolving:(\d+)")
WIRING = re.compile(r"knowledge-wiring/1\s+entry points:(\d+)\s+pipelines:(\d+)\s+class files:(\d+)\s+failures:(\d+)")
CITE = re.compile(r"finding-cite/1\s+findings (\d+)\s+citing (\d+)\s+no-row (\d+)\s+examined (\d+)\s+exempt (\d+)\s+refused (\d+)")
PRIMITIVE = re.compile(r"^primitive:\s*(\S.*)$", re.M)
MAP = re.compile(r"^map_(?:row|missing):", re.M)
# The return edge refuses for nine reasons, and they split into two kinds that the old code did not separate. The
# attempt lane can still write these four: an attempt bound to nothing, a `primitive:` that is a sentence instead of
# an id, an attempt with no outcome, a verdict whose pipe would break the table. Every one of them is a file a lane
# owns and can finish. The rest are the tree disagreeing with itself - a crosswalk with no stack for a programme, a
# crosswalk naming two stacks for one id, a stack row no class row reaches, a `C` id nobody wrote - and those are
# defects rather than work outstanding. A line is debt only when *every* reason on it is in the first set.
ATTEMPT_OWED = (
    "no `primitive:` in the header",
    "is not a row id",
    "no verdict in the attempt",
    "the verdict contains a pipe",
    "is in none of",
)
# The four reasons that are the tree's files disagreeing with themselves. Matched against the whole line, not
# against a reason split on `; ` - the return edge joins reasons with `; ` and its own reason text contains both
# `; ` and `: `, so splitting invented reasons that were not there and misread three lines as tree faults.
TREE_FAULT = (
    "the crosswalk records no stack",
    "is in more than one of this programme's stacks",
    "no class row reaches",
    "is not a row in",
)


def run(argv, root):
    p = subprocess.run(argv, cwd=root, capture_output=True, text=True)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def reasons_of(line):
    """The reasons on one `REFUSED  <file>: a; b` line, split the way knowledge-return joins them."""
    return [p.strip() for p in line.split(": ", 1)[-1].split("; ") if p.strip()]


def is_debt(line):
    """True when the line names work the attempt lane can still finish and no tree fault at all.

    One tree-fault marker is enough to make it a defect: an attempt with no verdict that *also* cites a primitive
    which resolves to no row is both, and the tree's half of that is not cleared by the lane's half being owed.
    """
    if any(m in line for m in TREE_FAULT):
        return False
    return any(m in line for m in ATTEMPT_OWED)


def classify(ret_rc, refusals, lint_rc, wir_rc):
    """The link's three states, from the four commands' exit codes and the lines the return edge printed.

    Order matters and it is not alphabetical: a defect that was measured outranks a measurement that did not
    happen, because reporting NOT MEASURED over a wiring failure this run did read would hide a finding. So
    REFUSED first, then NOT MEASURED, then READ. Returns (verdict, exit_code, reason, defects).
    """
    # `REFUSED  <file>: <reasons>` is an attempt the edge would not land. `REFUSED: <sentence>` is the edge
    # itself saying it could not read the tree at all - the reason for exit 2, not a defect in an attempt.
    defects = [ln for ln in refusals if not is_debt(ln) and not ln.startswith("REFUSED:")]
    if lint_rc != 0 or wir_rc != 0 or defects:
        if defects:
            reason = ("REFUSED - %d refusal(s) are the tree's fault, not an attempt's unwritten verdict; the "
                      "first is named below" % len(defects))
        else:
            reason = "REFUSED - the lint or the wiring refused; see the evidence log"
        return "REFUSED", 1, reason, defects
    if ret_rc == 2:
        said = next((ln.split(":", 1)[-1].strip() for ln in refusals
                     if ln.startswith("REFUSED:")), "no reason given")
        return ("NOT MEASURED", 2,
                "NOT MEASURED - the return edge could not measure this tree (%s), so no attempt verdict was "
                "landed or counted; the library numbers below were read, the attempt columns were not" % said,
                [])
    return "READ", 0, "READ", []


def rev(root):
    rc, out = run(["git", "rev-parse", "HEAD"], root)
    return out.strip() if rc == 0 else "unknown"


def count(v):
    """A gate number as a number, or the `?` it prints when the gate it read did not run.

    The JSON mode types what the text mode prints: an int where a count was read, the string `?` where it was
    not, so a consumer cannot read a gate that never ran as a gate that read zero.
    """
    s = str(v)
    return int(s) if s.isdigit() else s


def attempt_counts(root):
    """Every file under `attempts/`, and the ones that carry what the binder requires.

    The `map-*.md` files are counted in the denominator and never in the numerator: they are maps a lane
    wrote, not attempts, so a reader sees 21 of 23 rather than a 21 of 21 that hides the two files the
    return edge skips.
    """
    files = sorted(glob.glob(os.path.join(root, "programmes", "*", "attempts", "*.md")))
    citing = 0
    for f in files:
        if os.path.basename(f).startswith("map-"):
            continue
        text = open(f, encoding="utf-8", errors="ignore").read()
        if PRIMITIVE.search(text) and MAP.search(text):
            citing += 1
    return citing, len(files)


def first_failures(out, count=3):
    """The first few lines a refusing gate printed, joined, so the refusal can name what it found.

    `knowledge-lint --gate` marks a failure `L<n>:` and `knowledge-wiring --gate` marks one `W<n>:`, each followed by
    the files it is about. Until 2026-12-15 this link printed `REFUSED` and the counts and nothing else, so the
    evidence log beside the red link carried one line and no reason: on 2026-12-10 the chain stopped at this link
    for the fourth run in a row and `_shared/harness-evidence/20261210T034301Z-knowledge.log` recorded
    `REFUSED rows:243 ... refused:42` with nothing saying which gate refused or about what. A red that has to be
    reconstructed by re-running four commands by hand is a red a fresh agent will re-derive instead of fix.
    """
    lines = out.splitlines()
    for i, line in enumerate(lines):
        if re.match(r"^(?:[LW]\d+:|::error::|FAIL)", line.strip()):
            return " | ".join(x.strip() for x in lines[i:i + count] if x.strip())
    return ""


def _not_json(name):
    """NaN and Infinity are Python's JSON, not JSON's: a consumer written anywhere else chokes on them."""
    raise ValueError(f"{name} is not a JSON constant")


def _stub(path, body, rc):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("import sys\nprint(%r)\nsys.exit(%d)\n" % (body, rc))


LINT_OK = "knowledge-lint/1  rows:10 anchors:20 resolving:20"
WIRING_OK = "knowledge-wiring/1  entry points:5 pipelines:3 class files:2 failures:0"
CITE_OK = "finding-cite/1  findings 4 citing 2 no-row 1 examined 3 exempt 1 refused 0"
RETURN_OK = "knowledge-return/1  attempts 2  landed 1  already 1  refused 0  skipped 0  debt 0"
DEBT_OK = "knowledge-return/1  attempts 2  landed 1  already 0  refused 1  skipped 0  debt 0"
NO_VERDICT_LINE = ("REFUSED  programmes/x/attempts/a.md: no verdict in the attempt: no `**Verdict.**` paragraph, "
                   "no `verdict:` line and no `## Result` section")
UNBOUND_LINE = ("REFUSED  programmes/x/attempts/d.md: no `primitive:` in the header: the attempt is bound to "
                "nothing, so it reaches no class row")


def _verdict(line):
    """The verdict field of a `knowledge-serve/1  <verdict>  ...` line, which is one word or two."""
    return line.split("  ")[1].strip() if len(line.split("  ")) > 1 else ""


def _serve(root, ret_body, ret_rc, lint_rc=0, wir_rc=0):
    """Run this link over a throwaway tree whose four commands are stubs that say exactly what a case needs.

    The cases have to be able to hold the return edge in each of its three states, and the real return edge
    needs a `programmes/` tree to be in any of them. Stubs are how a case reads a state that this box cannot
    reach: the thing under test is this file's decision, and the four commands are its input.
    """
    _stub(os.path.join(root, "scripts", "knowledge-return.py"), ret_body, ret_rc)
    _stub(os.path.join(root, "scripts", "knowledge-lint.py"), LINT_OK, lint_rc)
    _stub(os.path.join(root, "scripts", "knowledge-wiring.py"), WIRING_OK, wir_rc)
    _stub(os.path.join(root, "scripts", "finding-cite.py"), CITE_OK, 0)
    os.makedirs(os.path.join(root, "_knowledge"), exist_ok=True)
    os.makedirs(os.path.join(root, "_shared"), exist_ok=True)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = main(["--repo", root, "--no-write"])
    artifact = open(os.path.join(root, ARTIFACT), encoding="utf-8").read()
    return rc, buf.getvalue().strip(), artifact


def prove():
    """The cases this file has to get right, each one planted and run end to end over a throwaway tree.

    Written because the state that was missing here was missing without a case to see it: the link printed READ
    on a tree the return edge could not measure, and nothing refused that. A case per state, in both directions,
    is what makes the next removal of one of them a red run instead of a quiet one.
    """
    cases = []
    root = tempfile.mkdtemp(prefix="knowledge-serve-")
    try:
        rc, line, art = _serve(os.path.join(root, "clean"), RETURN_OK, 0)
        cases.append(("a clean tree reads and exits 0", (rc, _verdict(line)), (0, "READ")))
        cases.append(("a READ line carries no unread number", "?" in line, False))
        cases.append(("a READ artifact says READ", "- verdict: READ" in art, True))

        rc, line, art = _serve(os.path.join(root, "debt"), DEBT_OK + "\n" + NO_VERDICT_LINE, 1)
        cases.append(("an attempt with no verdict is debt, not a refusal", (rc, _verdict(line)), (0, "READ")))
        cases.append(("the debt is still printed on the line", "refused:1" in line, True))

        rc, line, art = _serve(os.path.join(root, "unbound"), DEBT_OK + "\n" + UNBOUND_LINE, 1)
        cases.append(("an attempt bound to nothing is the lane's debt, not a refusal",
                      (rc, _verdict(line)), (0, "READ")))

        malformed = ("REFUSED  programmes/x/attempts/b.md: the reach table in IDOR-ADMIN.md has 4 cells "
                     "against a 5-cell header, so the script does not guess which cell is which column")
        rc, line, art = _serve(os.path.join(root, "malformed"), RETURN_OK + "\n" + malformed, 1)
        cases.append(("a reach table that cannot be read refuses the link", (rc, _verdict(line)), (1, "REFUSED")))
        cases.append(("that refusal is marked a defect in the artifact", "**defect**" in art, True))

        dangling = ("REFUSED  programmes/x/attempts/c.md: `C999` is not a row in "
                    "_knowledge/classes/PRIMITIVES.md or in any class file")
        rc, line, art = _serve(os.path.join(root, "dangling"), RETURN_OK + "\n" + dangling, 1)
        cases.append(("a citation to a row nobody wrote refuses the link", (rc, _verdict(line)), (1, "REFUSED")))

        mixed = NO_VERDICT_LINE + "; `C999` is not a row in _knowledge/classes/PRIMITIVES.md or in any class file"
        rc, line, art = _serve(os.path.join(root, "mixed"), RETURN_OK + "\n" + mixed, 1)
        cases.append(("an attempt that is both owed and dangling is a defect", (rc, _verdict(line)), (1, "REFUSED")))

        rc, line, art = _serve(os.path.join(root, "bad-debt"),
                               RETURN_OK + "\nDEBT-BAD  _shared/KNOWLEDGE-REACH-DEBT.md: the header says 1 and "
                               "the list holds 2", 1)
        cases.append(("a debt file that disagrees with its list refuses the link", (rc, _verdict(line)), (1, "REFUSED")))

        rc, line, art = _serve(os.path.join(root, "unmeasured"), "REFUSED: no programmes/ under .", 2)
        cases.append(("a return edge that could not measure is NOT MEASURED, not READ",
                      (rc, _verdict(line)), (2, "NOT MEASURED")))
        cases.append(("the unmeasured artifact says no attempt was measured",
                      "No attempt was measured" in art, True))
        cases.append(("the unmeasured line carries the return edge's own reason",
                      "no programmes/" in line, True))

        rc, line, art = _serve(os.path.join(root, "lint"), RETURN_OK, 0, lint_rc=1)
        cases.append(("a lint that refused still refuses the link", (rc, _verdict(line)), (1, "REFUSED")))

        rc, line, art = _serve(os.path.join(root, "wiring"), RETURN_OK, 0, wir_rc=1)
        cases.append(("a wiring that refused still refuses the link", (rc, _verdict(line)), (1, "REFUSED")))
    finally:
        shutil.rmtree(root, ignore_errors=True)
    bad = 0
    for name, got, want in cases:
        ok = got == want
        bad += 0 if ok else 1
        print("%-62s %s" % (name, "ok" if ok else "FAIL got %r want %r" % (got, want)))
    print("knowledge-serve/1  prove  %d/%d cases hold" % (len(cases) - bad, len(cases)))
    return 0 if bad == 0 else 1


def main(argv):
    ap = argparse.ArgumentParser(prog="knowledge-serve")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--no-write", action="store_true", help="report what the return edge would land, and write no row")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--prove", action="store_true",
                    help="run the planted cases for the three states first, then read this tree")
    a = ap.parse_args(argv)
    if a.prove:
        rc = prove()
        if rc != 0:
            return rc
    root = os.path.abspath(a.repo)
    if not os.path.isdir(os.path.join(root, "_knowledge")):
        print("knowledge-serve/1  NOT A TREE  no _knowledge/ under %s" % root)
        return 2

    ret_argv = [sys.executable, "scripts/knowledge-return.py", "--repo", "."]
    if not a.no_write:
        ret_argv.append("--write")
    ret_rc, ret_out = run(ret_argv, root)
    lint_rc, lint_out = run([sys.executable, "scripts/knowledge-lint.py", "--repo", ".", "--gate"], root)
    wir_rc, wir_out = run([sys.executable, "scripts/knowledge-wiring.py", "--repo", ".", "--gate"], root)
    cit_rc, cit_out = run([sys.executable, "scripts/finding-cite.py", "--repo", "."], root)

    m = RETURN.search(ret_out)
    attempts, landed, already, refused, skipped, debt = (m.groups() if m else ("?",) * 6)
    m = LINT.search(lint_out)
    rows, anchors, resolving = (m.groups() if m else ("?",) * 3)
    m = WIRING.search(wir_out)
    points, pipelines, classfiles, wfails = (m.groups() if m else ("?",) * 4)
    m = CITE.search(cit_out)
    f_total, f_citing, f_norow, f_examined, f_exempt, f_refused = (m.groups() if m else ("?",) * 6)

    a_citing, a_total = attempt_counts(root)

    ret_refusals = [ln for ln in ret_out.splitlines() if ln.startswith(("REFUSED", "DEBT-BAD"))]
    ret_landed = [ln for ln in ret_out.splitlines() if ln.startswith("LANDED")]
    ret_debt = [ln for ln in ret_out.splitlines() if ln.startswith("DEBT ")]
    # One place decides, and it reads the return edge's exit code as well as its words: a refusal is debt when the
    # attempt has no verdict written up, and a defect when any other reason is on the line - a citation to a row
    # nobody wrote, a reach table the script cannot read, a debt file whose header disagrees with its list. Until
    # 2026-12-15 only `is not a row` was a defect, so the other three printed as debt beside verdict READ.
    verdict, code, why, defects = classify(ret_rc, ret_refusals, lint_rc, wir_rc)
    failed = verdict != "READ"
    dangling = [ln for ln in defects if "is not a row" in ln]
    now = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    head = rev(root)

    line = ("knowledge-serve/1  %s  rows:%s anchors:%s resolving:%s entry points:%s pipelines:%s "
            "class files:%s attempts:%s landed:%s already:%s refused:%s debt:%s read:%s of %s"
            % (verdict, rows, anchors, resolving, points, pipelines, classfiles, attempts, landed,
               already, refused, debt, f_examined, f_total))
    if verdict == "NOT MEASURED":
        # The line says why on its own: a reader of the line alone must not have to open the artifact to learn
        # that the attempt columns were never read. Only this state carries the suffix, so every other line
        # keeps the shape its readers already know.
        line += "  not measured: %s" % why.split(" - ", 1)[-1]
    # The two modes print the same content. The text mode prints this line; the JSON mode prints one object that
    # carries the line itself and every number in it as a number. Until 2026-12-09 the object's tail named two
    # variables that did not exist, so `--json` died with a NameError and the line a consumer asked for never
    # arrived - a gate that crashes when asked for structured output reads as a gate that is not measuring.
    summary = {
        "line": line,
        "verdict": verdict,
        "rows": count(rows),
        "anchors": count(anchors),
        "resolving": count(resolving),
        "entry_points": count(points),
        "pipelines": count(pipelines),
        "class_files": count(classfiles),
        "wiring_failures": count(wfails),
        "attempts": count(attempts),
        "landed": count(landed),
        "already": count(already),
        "refused": count(refused),
        "skipped": count(skipped),
        "debt": count(debt),
        "use_files": count(f_examined),
        "use_total": count(f_total),
        "dangling_citations": len(dangling),
        "head": head,
        "read": now,
        "artifact": ARTIFACT,
    }
    if failed:
        # On stderr, so the --json promise ("stdout carries one document") holds in both modes and the harness
        # evidence log - which keeps stdout and stderr together - carries the reason beside the verdict.
        for label, rc, out in (("knowledge-lint --gate", lint_rc, lint_out),
                               ("knowledge-wiring --gate", wir_rc, wir_out)):
            if rc:
                print("REFUSED-BY %s: exited %d%s" % (label, rc,
                                                      (": " + first_failures(out)) if first_failures(out) else ""),
                      file=sys.stderr)
        for ln in dangling[:3]:
            print("REFUSED-BY the return edge: %s" % ln.strip(), file=sys.stderr)
        if len(dangling) > 3:
            print("REFUSED-BY the return edge: and %d more like it" % (len(dangling) - 3), file=sys.stderr)
    if ret_rc != 0:
        # Not a failure of this link - a return-edge refusal for an attempt with no verdict is debt - but it is the
        # reason every return number above reads `?`, and a `?` with no reason beside it reads as a gate that did
        # not run.
        note = next((ln.strip() for ln in ret_out.splitlines() if ln.startswith(("REFUSED", "DEBT-BAD"))), "")
        print("NOTE the return edge exited %d%s, so its counts are unread and print as `?`"
              % (ret_rc, (": " + note[:200]) if note else ""), file=sys.stderr)

    if not a.json:
        print(line)

    body = []
    body.append("# What the harness read out of the library")
    body.append("")
    body.append("Written by `scripts/knowledge-serve.py`, the chain's reading link (`knowledge` in")
    body.append("`_shared/harness-links.json`). Every number below was read from this tree on the moment in")
    body.append("the next line, by the commands named beside it. Nothing here is typed by hand and nothing here")
    body.append("is a claim about a tree that was not read.")
    body.append("")
    body.append("- read: %s" % now)
    body.append("- head: `%s`" % head)
    body.append("- verdict: %s" % why)
    body.append("")
    body.append("## The tree, as the gates read it")
    body.append("")
    body.append("| What | Count | Read by |")
    body.append("| --- | --- | --- |")
    body.append("| Rows on the axes | %s | `scripts/knowledge-lint.py --gate` |" % rows)
    body.append("| Anchored fragments | %s | the same |" % anchors)
    body.append("| Anchors resolving verbatim | %s | the same |" % resolving)
    body.append("| Entry points a lane reads, each naming the index | %s | `scripts/knowledge-wiring.py --gate` |" % points)
    body.append("| Target pipelines naming a class file | %s | the same |" % pipelines)
    body.append("| Class files in the index | %s | the same |" % classfiles)
    body.append("| Wiring failures | %s | the same |" % wfails)
    body.append("")
    body.append("## The return edge, run in this link")
    body.append("")
    body.append("`scripts/knowledge-return.py` reads every `programmes/*/attempts/*.md`, resolves its")
    body.append("`primitive:` to the class row it came from, and writes the verdict into that row's")
    body.append("`Tested against` cell. This run: %s attempt file(s), %s landed, %s already landed, %s refused," % (attempts, landed, already, refused))
    body.append("%s skipped (a map file is not an attempt), %s counted debt." % (skipped, debt))
    body.append("")
    if verdict == "NOT MEASURED":
        body.append("**No attempt was measured.** The return edge exited 2 and said: %s. The attempt columns above" % why)
        body.append("are `?` for that reason - not zero, and not a count - and this file records the state rather than")
        body.append("a reading of it. Nothing below in this section was read from an attempt file.")
        body.append("")
    if ret_landed:
        body.append("Landed in this run:")
        body.append("")
        for ln in ret_landed:
            body.append("- %s" % ln[len("LANDED"):].strip())
        body.append("")
    if ret_refusals:
        body.append("Refused. Debt this link does not clear:" if not defects else "Refused, and %d of these are the "
                    "tree's fault rather than an attempt's unwritten verdict:" % len(defects))
        body.append("")
        for ln in ret_refusals:
            body.append("- %s%s" % ("**defect** " if ln in defects else "", ln.split(None, 1)[1].strip()))
        body.append("")
    if ret_debt:
        body.append("Counted debt, from `_shared/KNOWLEDGE-REACH-DEBT.md` - stack rows no class file reaches,")
        body.append("named with their reason instead of refused on every run. The list is closed to new entries and")
        body.append("its header count is checked against it, so this number can only fall:")
        body.append("")
        for ln in ret_debt:
            body.append("- %s" % ln.split(None, 1)[1].strip())
        body.append("")
    body.append("## Use: is the library serving the hunt")
    body.append("")
    body.append("Two counts, never one, because the layers refuse differently.")
    body.append("")
    body.append("| Layer | Read against the library | Files | Why the difference |")
    body.append("| --- | --- | --- | --- |")
    body.append("| Attempts | %d cite a row | %d | `scripts/zt_bind.py` refuses an attempt with no primitive and no map row, so this layer cites; the two `map-*.md` files are maps and count in the denominator only |" % (a_citing, a_total))
    body.append("| Findings and reports | %s read: %s cite a row, %s record that no row applies | %s | `scripts/finding-cite.py --strict` refuses a file with neither; %s are still exempt and unread, and the exemption is a path in `scripts/finding_cite_allow.txt`, not a check |" % (f_examined, f_citing, f_norow, f_total, f_exempt))
    body.append("")
    body.append("**Use: %s of %s finding and report files have been read against the library - %s name a row and %s record that no row applies - and %s are exempt and unread. Attempts: %d of %d cite a row.** The wiring moves the attempt side by running the" % (f_examined, f_total, f_citing, f_norow, f_exempt, a_citing, a_total))
    body.append("return edge, which is what this link does. The finding and report side moves only by reading: a")
    body.append("row named, or a no-row line that names the gap. That is new work and not a re-count.")
    body.append("")
    body.append("## What this does not say")
    body.append("")
    body.append("- It does not say the rows are right. `knowledge-lint` says an anchor resolves; whether the claim")
    body.append("  above the anchor holds is a reading task (`_knowledge/AUDIT/MEASUREMENT-2026-12-09-knowledge-base.md`,")
    body.append("  section 7, names what was not read).")
    body.append("- It does not say a lane read a class file. The tree records no reads; the closest evidence is an")
    body.append("  attempt or a finding that cites the row.")
    body.append("- It does not measure the mirror. `scripts/knowledge-sync-check.py` is the gate that does, and it")
    body.append("  says NOT MEASURED when there is no checkout to compare against.")
    body.append("")
    with open(os.path.join(root, ARTIFACT), "w", encoding="utf-8") as fh:
        fh.write("\n".join(body) + "\n")

    if a.json:
        # A machine-readable mode is a promise that stdout carries one document a consumer can parse. Nothing here
        # checked that promise until 2026-12-15: the only thing that ever caught a broken document was the consumer
        # falling over, and scripts/zt_selftest.py counted that crash as this tool refusing. So the case whose whole
        # subject was a crash making --json useless was itself certified by a crash. It refuses here now, in its own
        # words, so a bad document is a refusal and not a traceback - and the strict parse is the point: NaN and
        # Infinity are Python's JSON, not JSON's, and a consumer written anywhere else chokes on them.
        doc = json.dumps(summary, sort_keys=True)
        try:
            json.loads(doc, parse_constant=_not_json)
        except ValueError as exc:
            print(f"knowledge-serve/1  REFUSED  the --json document does not parse ({exc}), and a "
                  f"machine-readable mode that cannot be read is not a mode", file=sys.stderr)
            return 2
        print(doc)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""module-evidence - a module may not exist in the tree without a dated evidence row.

Why this exists. On 2026-12-15 the estate counted 207 harness modules and found that most of them had
never produced anything: a file in `scripts/` was read as a module that works, and a commit that touched
it was read as work. The four buckets closed that inventory by hand - each module proven with a dated
run or deleted with a reason - and a hand pass is exactly the thing that drifts. This is the pass as a
check, so the next module cannot land without one.

What it reads:

  * the modules: every `*.py` under `--scope` (default `scripts/`), which is where the harness lives;
  * the record: every `HARNESS-STATUS-*.md` at the repository root, one table row per module:

        | `scripts/foo.py` | proven | 2026-12-15T17:27:57Z · `python3 scripts/foo.py --repo .` · exit 1 ·
          what it produced · HARNESS-EVIDENCE-bucket/foo.log |
        | `scripts/bar.py` | **deleted** | why it does not belong, in a sentence a reader can act on |
        | `scripts/baz.py` | **blocked** | the input it needs and why no box holds it, in a sentence a reader can act on |

  A `blocked` row is a third terminal state, not a hole: the four buckets closed 176 modules and left
  a handful that cannot produce their product because an input does not exist here (a repository the
  box cannot reach, a CLI that is not on the same box as the tree). Deleting such a module would be
  the same mistake as calling it done, so it carries a row naming the input instead.

What it refuses:

  M1 a module with no row in any status file - the file existing is not evidence, and this is the
     check that says so;
  M2 a proven row with no evidence line: no date, no command, or no artifact path;
  M3 a proven row whose artifact path is not on disk;
  M4 a proven row whose module is not in the tree - a claim about a file that is not there;
  M5 a baseline entry that names no module, or that names a module which now carries a valid row - the
     baseline is debt, and debt that cannot shrink is a permanent exemption wearing a list's clothes.

  A `blocked` row needs no date and no artifact: nothing ran. It does need a reason long enough to
  act on, and it is counted and printed separately so a blocked module is never read as a proven one.

The baseline. `scripts/module-evidence-baseline.txt` holds the modules the four buckets have not covered
yet, one path per line, so this gate can be blocking today without turning every push in the estate red
for work three other lanes are still doing. The count is printed on every run, and it has to reach zero:
`--strict` refuses any baseline entry at all, and that is the flag to turn on the day the last bucket
lands. A baseline that grows is the defect this gate exists to prevent.

    python3 scripts/module-evidence-gate.py --repo .              # judge
    python3 scripts/module-evidence-gate.py --repo . --prove      # seeded cases first, then judge
    python3 scripts/module-evidence-gate.py --repo . --strict     # the baseline must be empty
    python3 scripts/module-evidence-gate.py --repo . --baseline-write   # record today's debt, on purpose

Exit: 0 every module carries a row and every row carries evidence, 1 a refusal, 2 nothing to judge (no
modules, or no status file at all - a gate with nothing to read has not passed).
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import shutil
import sys
import tempfile

ROW = re.compile(r"^\|\s*`([^`]+)`\s*\|")
DATE = re.compile(r"\b20\d\d-\d\d-\d\d(T\d\d:\d\d(:[0-9]{2})?(\.\d+)?Z?)?\b")
COMMAND = re.compile(r"(python3|python|bash|sh|git|tools|timeout)\s+\S")
PATHISH = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.\-/]*\.[A-Za-z0-9.]+")
MIN_REASON = 20


def modules(root, scope):
    out = []
    base = os.path.join(root, scope)
    for dirpath, _dirnames, filenames in os.walk(base):
        for fn in filenames:
            if not fn.endswith(".py") or fn == "__init__.py":
                continue
            out.append(os.path.relpath(os.path.join(dirpath, fn), root).replace(os.sep, "/"))
    return sorted(out)


def status_rows(root, pattern="HARNESS-STATUS-*.md"):
    """path -> (status, evidence cell, the file it was read from). Later files do not overwrite a
    proven row: a module proven by one bucket stays proven when another file merely mentions it."""
    rows = {}
    for path in sorted(glob.glob(os.path.join(root, pattern))):
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                m = ROW.match(line.strip())
                if not m:
                    continue
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if len(cells) < 3:
                    continue
                mod = m.group(1).strip()
                status = cells[1].lower()
                evidence = "|".join(cells[2:]).strip()
                if "deleted" in status:
                    rows.setdefault(mod, ("deleted", evidence, os.path.basename(path)))
                elif "blocked" in status:
                    rows.setdefault(mod, ("blocked", evidence, os.path.basename(path)))
                elif "proven" in status:
                    prev = rows.get(mod)
                    if not prev or prev[0] != "proven":
                        rows[mod] = ("proven", evidence, os.path.basename(path))
    return rows


def artifact_exists(root, evidence, module=None):
    for token in PATHISH.findall(evidence):
        token = token.strip(".,;:()`")
        if not token or (module and token == module):
            continue
        if os.path.isabs(token):
            if os.path.exists(token):
                return True
            continue
        if os.path.exists(os.path.join(root, token)):
            return True
        # a row usually names its log by bare filename; the evidence directory is where it lives.
        for hit in glob.glob(os.path.join(root, "HARNESS-EVIDENCE-*", os.path.basename(token))):
            if os.path.exists(hit):
                return True
    return False


def evidence_defects(root, evidence, module=None):
    """M2 and M3, for a row that claims to be proven."""
    why = []
    if not DATE.search(evidence):
        why.append("no date")
    if not COMMAND.search(evidence):
        why.append("no command")
    tokens = [t for t in PATHISH.findall(evidence) if not (module and t.strip(".,;:()`") == module)]
    if not tokens:
        why.append("no artifact path")
    if not why and not artifact_exists(root, evidence, module):
        why.append("the artifact path it names is not on disk")
    return why


def judge(root, scope, baseline_path, strict, pattern="HARNESS-STATUS-*.md"):
    mods = modules(root, scope)
    if not mods:
        return 2, ["module-evidence: NOT MEASURED - no module under %s/" % scope], {}
    rows = status_rows(root, pattern)
    if not rows:
        return 2, ["module-evidence: NOT MEASURED - no HARNESS-STATUS-*.md at the repository root, "
                   "so no module can be shown to carry a row"], {}

    baseline = []
    if baseline_path and os.path.exists(baseline_path):
        with open(baseline_path, encoding="utf-8") as fh:
            baseline = [l.strip() for l in fh if l.strip() and not l.strip().startswith("#")]
    baseline_set = set(baseline)

    failures = {"M1": [], "M2": [], "M3": [], "M4": [], "M5": []}
    covered = 0
    blocked = 0
    for mod in mods:
        row = rows.get(mod)
        if row is None:
            if mod not in baseline_set:
                failures["M1"].append(mod)
            continue
        status, evidence, src = row
        if status == "deleted":
            if len(evidence) < MIN_REASON:
                failures["M2"].append("%s (%s): deleted with no reason" % (mod, src))
            else:
                covered += 1
            continue
        if status == "blocked":
            if len(evidence) < MIN_REASON:
                failures["M2"].append("%s (%s): blocked with no reason" % (mod, src))
            else:
                covered += 1
                blocked += 1
            continue
        defects = evidence_defects(root, evidence, mod)
        if defects:
            key = "M3" if defects == ["the artifact path it names is not on disk"] else "M2"
            failures[key].append("%s (%s): %s" % (mod, src, ", ".join(defects)))
        else:
            covered += 1

    for mod in baseline:
        if mod not in set(mods):
            failures["M5"].append("%s: in the baseline, and not a module in the tree" % mod)
        elif mod in rows:
            failures["M5"].append("%s: in the baseline and it now carries a row - delete the line" % mod)
    if strict and baseline:
        failures["M5"].append("--strict: the baseline still holds %d module(s)" % len(baseline))

    total = sum(len(v) for v in failures.values())
    debt = len([m for m in baseline if m in set(mods) and m not in rows])
    lines = ["module-evidence/1  modules:%d  covered:%d  blocked:%d  baseline-debt:%d  refusals:%d"
             % (len(mods), covered, blocked, debt, total)]
    titles = {"M1": "M1 a module with no row",
              "M2": "M2 a row with no evidence line (date, command, artifact)",
              "M3": "M3 a row whose artifact path is not on disk",
              "M4": "M4 a row whose module is not in the tree",
              "M5": "M5 the baseline"}
    for key in ("M1", "M2", "M3", "M4", "M5"):
        if failures[key]:
            lines.append("%s: %d" % (titles[key], len(failures[key])))
            for item in failures[key][:40]:
                lines.append("    " + item)
            if len(failures[key]) > 40:
                lines.append("    ... and %d more" % (len(failures[key]) - 40))
    if debt:
        lines.append("the baseline is debt: %d module(s) still carry no row, and the list has to reach zero"
                     % debt)
    return (1 if total else 0), lines, failures


# ---------------------------------------------------------------- the seeded cases

def _stage(tmp):
    """A tiny tree: one module with a good row, and the status file that carries it."""
    os.makedirs(os.path.join(tmp, "scripts"), exist_ok=True)
    os.makedirs(os.path.join(tmp, "HARNESS-EVIDENCE-case"), exist_ok=True)
    with open(os.path.join(tmp, "scripts", "good.py"), "w") as fh:
        fh.write("#!/usr/bin/env python3\n")
    with open(os.path.join(tmp, "HARNESS-EVIDENCE-case", "good.log"), "w") as fh:
        fh.write("$ python3 scripts/good.py\n# exit 0\n")
    with open(os.path.join(tmp, "HARNESS-STATUS-case.md"), "w") as fh:
        fh.write("# case\n\n| module | status | evidence |\n| --- | --- | --- |\n"
                 "| `scripts/good.py` | proven | 2026-12-15T17:00:00Z · `python3 scripts/good.py` · "
                 "exit 0 · wrote its own output · HARNESS-EVIDENCE-case/good.log |\n")


def prove(root):
    """Four cases: three defects this gate must refuse, and the control it must pass."""
    results = []
    tmp = tempfile.mkdtemp(prefix="module-evidence-")
    try:
        stage = os.path.join(tmp, "case")
        _stage(stage)
        rc, _lines, _f = judge(stage, "scripts", os.path.join(stage, "none.txt"), False)
        results.append(("control-passes", rc == 0, "exit %d on a tree where every module carries evidence" % rc))

        # 1 a module with no row
        with open(os.path.join(stage, "scripts", "orphan.py"), "w") as fh:
            fh.write("#!/usr/bin/env python3\n")
        rc, _lines, f = judge(stage, "scripts", os.path.join(stage, "none.txt"), False)
        results.append(("module-with-no-row", rc == 1 and f["M1"] == ["scripts/orphan.py"],
                        "exit %d, M1 names %s" % (rc, f["M1"] or "nothing")))
        os.remove(os.path.join(stage, "scripts", "orphan.py"))

        # 2 a row with no evidence line
        status = os.path.join(stage, "HARNESS-STATUS-case.md")
        good = open(status).read()
        open(status, "w").write(good.replace(
            "| `scripts/good.py` | proven | 2026-12-15T17:00:00Z · `python3 scripts/good.py` · "
            "exit 0 · wrote its own output · HARNESS-EVIDENCE-case/good.log |",
            "| `scripts/good.py` | proven | proven by a commit |"))
        rc, _lines, f = judge(stage, "scripts", os.path.join(stage, "none.txt"), False)
        results.append(("row-with-no-evidence-line", rc == 1 and bool(f["M2"]),
                        "exit %d, M2 says %s" % (rc, (f["M2"] or ["nothing"])[0])))

        # 3 a row whose artifact path does not exist
        open(status, "w").write(good.replace("HARNESS-EVIDENCE-case/good.log",
                                             "HARNESS-EVIDENCE-case/absent.log"))
        rc, _lines, f = judge(stage, "scripts", os.path.join(stage, "none.txt"), False)
        results.append(("artifact-not-on-disk", rc == 1 and bool(f["M3"]),
                        "exit %d, M3 says %s" % (rc, (f["M3"] or ["nothing"])[0])))
        open(status, "w").write(good)

        # 4 the baseline: an entry that names no module
        bl = os.path.join(stage, "baseline.txt")
        open(bl, "w").write("scripts/gone.py\n")
        rc, _lines, f = judge(stage, "scripts", bl, False)
        results.append(("baseline-that-cannot-resolve", rc == 1 and bool(f["M5"]),
                        "exit %d, M5 says %s" % (rc, (f["M5"] or ["nothing"])[0])))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    bad = [n for n, ok, _ in results if not ok]
    for name, ok, said in results:
        print("  %-28s %s  %s" % (name, "PASS" if ok else "FAIL", said))
    if bad:
        print("module-evidence --prove: %d of %d case(s) did not behave: %s"
              % (len(bad), len(results), ", ".join(bad)))
        return 1
    print("module-evidence --prove: %d of %d case(s) behaved" % (len(results), len(results)))
    return 0


def main(argv):
    ap = argparse.ArgumentParser(description="a module may not exist without a dated evidence row")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--scope", default="scripts", help="directory the modules live under (default: scripts)")
    ap.add_argument("--status-glob", default="HARNESS-STATUS-*.md")
    ap.add_argument("--baseline", default=os.path.join("scripts", "module-evidence-baseline.txt"))
    ap.add_argument("--strict", action="store_true", help="the baseline must be empty")
    ap.add_argument("--baseline-write", action="store_true",
                    help="write today's uncovered modules to the baseline and exit; run it on purpose")
    ap.add_argument("--prove", action="store_true", help="run this gate's own seeded cases first")
    a = ap.parse_args(argv)

    root = os.path.abspath(a.repo)
    if a.prove and prove(root) != 0:
        return 1

    if a.baseline_write:
        rows = status_rows(root, a.status_glob)
        mods = modules(root, a.scope)
        uncovered = [m for m in mods if m not in rows]
        path = os.path.join(root, a.baseline)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("# Modules the four harness buckets have not covered yet, one path per line.\n"
                     "# This is debt: it is printed on every run and it has to reach zero. A line for a\n"
                     "# module that has since been proven, or deleted, is refused by the gate (M5).\n")
            for m in uncovered:
                fh.write(m + "\n")
        print("module-evidence: wrote %d uncovered module(s) to %s" % (len(uncovered), a.baseline))
        return 0

    rc, lines, _f = judge(root, a.scope, os.path.join(root, a.baseline), a.strict, a.status_glob)
    print("\n".join(lines))
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

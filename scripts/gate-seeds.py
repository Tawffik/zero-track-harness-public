#!/usr/bin/env python3
"""gate-seeds.py - a seeded case for every gate the loop runs that had none.

Why this exists. `docs/build/counts.py` partitions the 111 gates the loop runs into proven-by-a-named-case,
proven-by-their-own---prove-table, and no-proof-path. On 2026-12-16 the third bucket held 22 gates plus one
whose seed had no name: gates that had never been seen to refuse anything. A gate nobody has watched refuse
is a claim, not a check - that is the rule the estate learned the hard way four times in one night.

Two kinds of seed, and the distinction matters:

  * own-cases   the gate's own command runs a case table (`*selftest*.py`, or a `prove` subcommand). The
                seed is inside the script; what this file measures is that the table actually passes on this
                tree. A table that fails is a red gate, not a proven one.
  * mutated     the gate judges a file or a tree, so this file builds the thing the gate forbids: it copies
                the repository, plants the defect in the copy, runs the gate there and requires a refusal.
                The control run on the unmutated copy must pass first, or the refusal proves nothing: a gate
                that is red for an unrelated reason refuses everything and measures nothing.

Nothing here is written into the repository under test. Every mutated run happens in a throwaway copy.

    python3 scripts/gate-seeds.py --repo . --json      # measure every seed, print the record
    python3 scripts/gate-seeds.py --repo . --write     # also write gates/GATE-SEEDS.json for counts.py

Exit: 0 every seed proved, 1 a seed did not prove and is named, 2 nothing to measure.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

# gate -> (kind, detail). "own" needs no detail. "mutate" names the file to plant a defect in.
SEEDS = {
    "start-here":              ("mutate", "_shared/START-HERE.md"),
    "resume":                  ("mutate", "RESUME.md"),
    "state-now-stamp":         ("mutate", "STATE-NOW.md"),
    "state-now-direct":        ("pointer", "STATE-NOW.md"),
    "state-now":               ("pointer", "STATE-NOW.md"),
    "state-facts":             ("mutate", "_shared/STATE.md"),
    "heard-stamp":             ("retired", "RETIRED"),
    "skill-receipt":           ("bound", "_shared/SKILL-RECEIPT-DEBT.md"),
    "state-facts-selftest":    ("own", ""),
    "harness-run-selftest":    ("own", ""),
    "scope-authority-selftest": ("own", ""),
    "zt-evidence-seam-selftest": ("own", ""),
    "link-verdict-selftest":   ("own", ""),
    "scope-selftest":          ("own", ""),
    "scope-verdict-selftest":  ("own", ""),
    "scope-gate-selftest":     ("own", ""),
    "lane-brief":              ("own", ""),
    "attempt-verdict":         ("own", ""),
    "attempt-cite":            ("own", ""),
    "findings-memory":         ("own", ""),
    "recon-gate":              ("own", ""),
    "r8-idle-programme":       ("own", ""),
    "assign-loop":             ("own", ""),
}

PLANT = "\n<!-- seeded defect, 2026-12-16: a line the generator cannot have written -->\n"


def load_gates(root):
    import importlib.util
    spec = importlib.util.spec_from_file_location("gate_modes", os.path.join(root, "scripts", "gate-modes.py"))
    gm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gm)
    gates, errs = gm.gates_from_loop(root)
    if errs:
        raise SystemExit("gate-seeds: the estate's own gate loader refused: %s" % "; ".join(errs))
    return {n: cmd for n, cmd, _b, _w in gates}


def run(cmd, cwd, timeout=180):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                           stdin=subprocess.DEVNULL)
        return p.returncode, (p.stdout or "")[-1500:], (p.stderr or "")[-1500:]
    except subprocess.TimeoutExpired:
        return "timeout", "", "timed out after %ss" % timeout


def copy_tree(root, dest):
    shutil.copytree(root, dest, ignore=shutil.ignore_patterns(".git", "evidence", "__pycache__", "*.pyc"))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.repo)
    gates = load_gates(root)
    results = []
    for name, (kind, detail) in SEEDS.items():
        cmd = gates.get(name)
        if not cmd:
            results.append({"gate": name, "kind": kind, "proved": False, "why": "the loop does not carry this gate"})
            continue
        if kind == "retired":
            # A retired gate is proven retired, not proven live: it must say RETIRED in its own words and exit 0.
            # An exit 1 with a retirement note would be the red nobody can act on that the retirement exists to end.
            rc, out, err = run(cmd, root)
            said = detail in (out or "")
            results.append({"gate": name, "kind": "retired", "command": " ".join(cmd), "control_exit": rc,
                            "proved": rc == 0 and said,
                            "why": "retired in its own words and exits 0" if (rc == 0 and said)
                                   else "does not say %s and exit 0: %s" % (detail, (out or err)[-200:])})
            continue
        if kind == "bound":
            # A bounded debt is proven by exceeding its bound in a throwaway copy: the gate must refuse then, or the
            # bound is an exemption wearing a number.
            rc, out, err = run(cmd, root)
            rec = {"gate": name, "kind": "bound", "command": " ".join(cmd), "subject": detail, "control_exit": rc}
            if rc != 0:
                rec.update(proved=False, why="the control run is already red: %s" % (out or err)[-250:])
                results.append(rec); continue
            tmp = tempfile.mkdtemp(prefix="gate-seed-")
            try:
                copy_tree(root, os.path.join(tmp, "t"))
                target = os.path.join(tmp, "t", detail)
                body = open(target, encoding="utf-8").read()
                body = re.sub(r"^-\s*count:\s*\d+", "- count: 0", body, count=1, flags=re.M)
                open(target, "w", encoding="utf-8").write(body)
                rc2, out2, err2 = run(cmd, os.path.join(tmp, "t"))
                proved = rc2 not in (0, "timeout")
                rec.update(mutated_exit=rc2, proved=proved,
                           why="the gate refused once the debt passed its bound" if proved else
                               "a debt over its bound did not make the gate refuse: %s" % (out2 or err2)[-200:])
            finally:
                shutil.rmtree(tmp, ignore_errors=True)
            results.append(rec)
            continue
        if kind == "own":
            rc, out, err = run(cmd, root)
            proved = rc == 0
            results.append({"gate": name, "kind": "own-cases", "command": " ".join(cmd),
                            "control_exit": rc, "proved": proved,
                            "why": "the case table passes" if proved else "the case table failed: %s" % (out or err)[-300:]})
            continue
        # mutate: control first, then the planted defect in a throwaway copy
        rc, out, err = run(cmd, root)
        rec = {"gate": name, "kind": "mutated", "command": " ".join(cmd), "subject": detail, "control_exit": rc}
        if rc != 0:
            rec.update(proved=False, why="the control run is already red on this tree, so a refusal proves nothing: %s" % (out or err)[-300:])
            results.append(rec)
            continue
        tmp = tempfile.mkdtemp(prefix="gate-seed-")
        try:
            copy_tree(root, os.path.join(tmp, "t"))
            target = os.path.join(tmp, "t", detail)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            if kind == "pointer":
                # A pointer file is judged by what it points at, so the defect to plant is a pointer at a file
                # that is not there. Appending a line would prove nothing about the rule that matters.
                body = open(target, encoding="utf-8").read()
                body = re.sub(r"`_shared/[A-Za-z0-9._/-]+\.md`", "`_shared/SEEDED-NOT-HERE.md`", body, count=1)
                open(target, "w", encoding="utf-8").write(body)
            else:
                with open(target, "a", encoding="utf-8") as fh:
                    fh.write(PLANT)
            rc2, out2, err2 = run(cmd, os.path.join(tmp, "t"))
            proved = rc2 != 0 and rc2 != "timeout"
            rec.update(mutated_exit=rc2, proved=proved,
                       why=("the gate refused the planted line" if proved else
                            "the planted line did not make the gate refuse: %s" % (out2 or err2)[-300:]))
            results.append(rec)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    doc = {"schema": "zt-gate-seeds/1", "repo": root, "seeds": results,
           "proved": sum(1 for r in results if r["proved"]), "failed": sum(1 for r in results if not r["proved"])}
    if a.write:
        with open(os.path.join(root, "gates", "GATE-SEEDS.json"), "w", encoding="utf-8") as fh:
            json.dump(doc, fh, indent=1, sort_keys=True)
            fh.write("\n")
    if a.json:
        print(json.dumps(doc, indent=1, sort_keys=True))
    else:
        for r in results:
            print("%-28s %-10s %s  %s" % (r["gate"], r["kind"], "PROVED" if r["proved"] else "NOT PROVED",
                                          r.get("why", "")))
        print("gate-seeds: %d proved, %d not" % (doc["proved"], doc["failed"]))
    return 0 if doc["failed"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

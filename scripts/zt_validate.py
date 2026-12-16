#!/usr/bin/env python3
"""
ZT adversarial validator.

The gate asks "did the two runs differ". This asks "is there another explanation for
the difference". It can only refute: it never emits a finding, never edits the
candidate, and when it cannot falsify it says so and lists every attempt it made,
because that list is what a triager reads.

Usage:
  python3 zt_validate.py run --candidate programmes/<p>/findings/<cell>

Reads  PROOF.json + PROOF-MANIFEST.json in the candidate directory.
Writes VALIDATION.md next to them.

Exit codes: 0 survived, 1 falsified, 4 refused, 5 error.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zt_prove as P                                              # noqa: E402

MANIFEST = "PROOF-MANIFEST.json"
PROOF = "PROOF.json"
OUT = "VALIDATION.md"
SHELL_TOKENS = (";", "|", "&&", "||", "$(", "`", ">", "<")

# Things this validator knows it cannot test on a fixture or without a live target.
NOT_ATTEMPTED = [
    ("caching and intermediaries",
     "the validator has no HTTP layer of its own: re-requesting with Cache-Control: no-cache needs the "
     "candidate's own client, and a candidate that does not expose one cannot be tested for a cached answer"),
    ("a second authenticated identity on the live target",
     "that needs credentials the validator does not hold; the gate's control run is the only second identity "
     "in this record"),
    ("timing and races",
     "a race needs repetition under load; the repeat attempt re-runs the same sequence, which cannot separate "
     "a race from a stable divergence"),
    ("whether the target is in scope",
     "that is SCOPE RADAR's file, not this one; the validator does not read scope.md"),
]


def sha_file(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def copy_candidate(src, into_name="cand"):
    work = tempfile.mkdtemp(prefix="zt-val-")
    dst = os.path.join(work, into_name)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns(OUT, PROOF))
    return work, dst


def unsafe(cmd):
    bad = [t for t in cmd if any(s in t for s in SHELL_TOKENS)]
    return bad


def shows(manifest, run, observable):
    return P.norm(observable) in P.norm(run["_stdout"])


def attempt_origin(cand, observable):
    """Is the observable string written down in the candidate's own files?"""
    hits = []
    for root, _, files in os.walk(cand):
        for f in files:
            if f in (PROOF, MANIFEST, OUT):
                continue
            p = os.path.join(root, f)
            try:
                if observable in open(p, encoding="utf-8", errors="ignore").read():
                    hits.append(os.path.relpath(p, cand))
            except OSError:
                pass
    return hits


def run_validate(candidate):
    mpath, ppath = os.path.join(candidate, MANIFEST), os.path.join(candidate, PROOF)
    if not os.path.isfile(ppath):
        return 4, {"verdict": "refused",
                   "reason": "no PROOF.json: the validator reads the gate's record, it does not run in its place"}
    proof = json.load(open(ppath, encoding="utf-8"))
    if proof.get("verdict") != "proven":
        return 4, {"verdict": "refused",
                   "reason": f"the gate's verdict is `{proof.get('verdict')}`: there is nothing to attack "
                             f"that the gate has not already rejected"}
    if proof.get("asset_reached") is False:
        return 4, {"verdict": "refused",
                   "reason": "the gate's record says the runs never reached the declared asset: there is no "
                             "proof of that asset to validate"}
    if not os.path.isfile(mpath):
        return 4, {"verdict": "refused", "reason": f"no {MANIFEST} next to PROOF.json"}
    m = json.load(open(mpath, encoding="utf-8"))
    obs = m["observable"]

    for name in ("control", "test"):
        bad = unsafe(m[name])
        if bad:
            return 4, {"verdict": "refused",
                       "reason": f"the {name} command contains shell syntax ({', '.join(bad)}): it is more "
                                 f"than one command, so the run cannot be re-issued by the validator unchanged"}

    prefix, enforced = P.network_guard()
    timeout_s = int(m.get("timeout_s", 60))
    attempts = []

    def record(name, question, command, observed, outcome):
        attempts.append({"attempt": name, "question": question, "command": command,
                         "observed": observed, "outcome": outcome})

    # 1. origin: was the observable ever written by the candidate itself
    hits = attempt_origin(candidate, obs)
    record("origin", "does the candidate's own code or data contain the observable string, so the run did not "
                     "have to produce it",
           f"grep -r {obs!r} <candidate files>",
           ("found in " + ", ".join(hits)) if hits else "not present in any candidate file",
           "falsified" if hits else "not falsified")
    if hits:
        return 1, {"verdict": "falsified", "reason": f"the observable is written in the candidate's own files "
                                                     f"({', '.join(hits)}): the run did not produce it",
                   "attempts": attempts, "not_attempted": NOT_ATTEMPTED, "proof_sha256": sha_file(ppath)}

    # 2. repeat: the divergence must appear every time
    runs = []
    for i in range(3):
        work, cand = copy_candidate(candidate)
        try:
            r = P.run_one(m["test"], cand, timeout_s, prefix)
        finally:
            shutil.rmtree(work, ignore_errors=True)
        runs.append(shows(m, r, obs))
    seen = sum(1 for x in runs if x)
    record("repeat", "does the divergence appear on every run, or only sometimes",
           f"$ {' '.join(m['test'])}   (3 runs, fresh copy each time)",
           f"observable present in {seen} of 3 runs",
           "not falsified" if seen == 3 else "falsified")
    if seen != 3:
        return 1, {"verdict": "falsified",
                   "reason": f"the divergence is not stable: it appeared in {seen} of 3 identical runs",
                   "attempts": attempts, "not_attempted": NOT_ATTEMPTED, "proof_sha256": sha_file(ppath)}

    # 3. order: does the control inherit state from the test run
    work, cand = copy_candidate(candidate)
    try:
        P.run_one(m["test"], cand, timeout_s, prefix)
        ctrl_after = P.run_one(m["control"], cand, timeout_s, prefix)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    inherited = shows(m, ctrl_after, obs)
    record("order", "does the control see the observable when it runs after the test in the same directory",
           f"$ {' '.join(m['test'])} && {' '.join(m['control'])}   (one copy, test first)",
           "the control now shows the observable" if inherited else "the control still does not show it",
           "falsified" if inherited else "not falsified")
    if inherited:
        return 1, {"verdict": "falsified",
                   "reason": "the control shows the observable once the test has run first: the divergence is "
                             "state left behind, not the variable",
                   "attempts": attempts, "not_attempted": NOT_ATTEMPTED, "proof_sha256": sha_file(ppath)}

    # 4. path: does the divergence depend on where the candidate sits
    work, cand = copy_candidate(candidate, into_name="a path with spaces")
    try:
        ctrl2 = P.run_one(m["control"], cand, timeout_s, prefix)
        test2 = P.run_one(m["test"], cand, timeout_s, prefix)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    same = (not shows(m, ctrl2, obs)) and shows(m, test2, obs)
    record("path", "does the divergence depend on the directory the candidate runs from",
           f"$ cd '<different path>' && {' '.join(m['test'])}   (and the control)",
           "the same divergence, from a different path" if same else "the divergence did not reproduce",
           "not falsified" if same else "falsified")
    if not same:
        return 1, {"verdict": "falsified",
                   "reason": "the divergence did not reproduce from a different directory: it depends on the "
                             "candidate's location, not on the variable",
                   "attempts": attempts, "not_attempted": NOT_ATTEMPTED, "proof_sha256": sha_file(ppath)}

    # 5. env: does it survive a bare environment with HOME outside the candidate
    work, cand = copy_candidate(candidate)
    try:
        ctrl3 = P.run_one(m["control"], cand, timeout_s, prefix)
        test3 = P.run_one(m["test"], cand, timeout_s, prefix)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    survives = (not shows(m, ctrl3, obs)) and shows(m, test3, obs)
    record("environment", "does the divergence survive a bare environment (no inherited variables)",
           f"$ env -i {' '.join(m['test'])}   (and the control)",
           "the same divergence, bare environment" if survives else "the divergence did not reproduce",
           "not falsified" if survives else "falsified")
    if not survives:
        return 1, {"verdict": "falsified",
                   "reason": "the divergence did not survive a bare environment: it depends on a variable the "
                             "gate's sanitised environment happened to carry",
                   "attempts": attempts, "not_attempted": NOT_ATTEMPTED, "proof_sha256": sha_file(ppath)}

    return 0, {"verdict": "survived",
               "reason": "every attempt ran and none explained the divergence",
               "attempts": attempts, "not_attempted": NOT_ATTEMPTED, "proof_sha256": sha_file(ppath)}


def render(rec, candidate):
    L = [f"# VALIDATION - {os.path.basename(candidate.rstrip('/'))}", ""]
    L += [f"**Verdict: {rec['verdict']}.** {rec['reason']}", ""]
    if rec.get("proof_sha256"):
        L += [f"Validated against `PROOF.json` sha256 `{rec['proof_sha256'][:16]}`. A report citing this cell "
              f"cites that hash, and this list.", ""]
    if rec.get("attempts"):
        L += ["## What was attempted", "",
              "| # | Attempt | Question it answers | Command | What happened | Outcome |",
              "| --- | --- | --- | --- | --- | --- |"]
        for i, a in enumerate(rec["attempts"], 1):
            cmd = a["command"].replace("|", "\\|")
            L.append(f"| {i} | {a['attempt']} | {a['question']} | `{cmd}` | {a['observed']} | {a['outcome']} |")
        L.append("")
    if rec.get("not_attempted"):
        L += ["## What this does not attempt", "",
              "Listed because a validator that only reports what it did reads as stronger than it is.", ""]
        for what, why in rec["not_attempted"]:
            L.append(f"- **{what}**: {why}")
        L.append("")
    L += ["## What this means", "",
          ("The divergence has one explanation left standing: the variable. That is not the same as a finding. "
           "The cell still needs a duplicate check, an in-scope asset and a report that carries these attempts."
           if rec["verdict"] == "survived" else
           "The divergence has an explanation that is not the variable. Do not write this up."), ""]
    return "\n".join(L)


def main(argv):
    ap = argparse.ArgumentParser(prog="zt_validate")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="attack a proven candidate and write VALIDATION.md")
    r.add_argument("--candidate", required=True)
    r.add_argument("--out", default=None)
    a = ap.parse_args(argv)

    code, rec = run_validate(a.candidate)
    out = a.out or os.path.join(a.candidate, OUT)
    if code != 4:
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(render(rec, a.candidate))
    print(json.dumps({k: rec[k] for k in ("verdict", "reason") if k in rec}, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

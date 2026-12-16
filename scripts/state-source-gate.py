#!/usr/bin/env python3
"""
State-source gate: the diff-scoped half of `scripts/state-source.py`.

`state-source.py` answers the whole register at once. That is the right answer for an audit and the wrong shape for a
pre-push gate, because the registers are shared: a lane that pushes an attempt file would be refused for a row another
lane wrote an hour earlier. That is the register-freeze defect with a different name, and it is the condition main set
on wiring this in - "if this gate ever refuses a push over a row that push did not touch, it comes straight back out".

So this gate asks a narrower question: of the register rows THIS push changed, does any of them record a state and name
none of the four classes - `page`, `mail`, `vault`, `brief`? A push that touches neither register is not applicable and
passes. A push that touches one is judged only on the rows it changed.

`--prove` runs the three cases as throwaway repositories before the tree is read: a changed row naming no class must
refuse, a changed row naming a class must pass, and a push touching neither register must be not-applicable. A rule
change that stops refusing turns the gate red rather than passing on an empty diff.

Usage:
  python3 scripts/state-source-gate.py --repo . [--base origin/main] [--prove]

Exit codes: 0 clean or not applicable, 1 a row this push changed names no source class, 2 not measurable.
"""

from __future__ import annotations

import argparse
import importlib.util
import os
import re
import subprocess
import sys

REGISTERS = ("_shared/ACCOUNTS.md", "submissions/OUTCOMES.md")


def load_state_source(root: str):
    path = os.path.join(root, "scripts", "state-source.py")
    spec = importlib.util.spec_from_file_location("state_source", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def git(root: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True)


def base_ref(root: str, given: str | None) -> str | None:
    if given:
        return given if git(root, "rev-parse", "--verify", "--quiet", given).returncode == 0 else None
    for candidate in ("origin/main", "HEAD~1"):
        if git(root, "rev-parse", "--verify", "--quiet", candidate).returncode == 0:
            return candidate
    return None


def changed_rows(root: str, base: str, rel: str, mod) -> list[str]:
    """The row ids this push changed in one register, in file order.

    The diff gives line numbers in the new file; the register's own parser gives the rows and the line each was written
    on, so a changed line maps to exactly one row and a push is judged on the rows it touched and nothing else.
    """
    diff = git(root, "diff", "-U0", base, "HEAD", "--", rel)
    if diff.returncode != 0:
        return []
    wanted = set()
    for line in diff.stdout.splitlines():
        m = re.match(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@", line)
        if m:
            start = int(m.group(1))
            count = int(m.group(2) or 1)
            wanted.update(range(start, start + count))
    if not wanted:
        return []
    text = git(root, "show", "HEAD:" + rel).stdout
    raw_to_id = {}
    for row in mod.rows_text(text, rel):
        raw_to_id[row["raw"]] = row["id"]
    lines = text.splitlines()
    out = []
    for line_no in sorted(wanted):
        if 1 <= line_no <= len(lines):
            row_id = raw_to_id.get(lines[line_no - 1])
            if row_id and row_id not in out:
                out.append(row_id)
    return out


def judge(root: str, base: str) -> int:
    mod = load_state_source(root)
    touched = [r for r in REGISTERS
               if git(root, "diff", "--name-only", base, "HEAD", "--", r).stdout.strip()]
    if not touched:
        print("state-source-gate  NOT APPLICABLE  this push changed neither register (%s), so no row it wrote is "
              "judged here" % ", ".join(REGISTERS))
        return 0
    bad = []
    for rel in touched:
        text = git(root, "show", "HEAD:" + rel).stdout
        rows = {r["id"]: r["body"] for r in mod.rows_text(text, rel)}
        changed = changed_rows(root, base, rel, mod)
        if not changed:
            print("state-source-gate  %s changed, no row id read from the diff" % rel)
            continue
        for row_id in changed:
            body = rows.get(row_id)
            if body is None:
                continue
            if mod.classify(body) is None:
                bad.append("%s\t%s" % (rel, row_id))
    if bad:
        print("::error::a register row this push changed records a state and names no source class "
              "(page, mail, vault, brief):")
        for b in bad:
            print("  " + b)
        return 1
    print("state-source-gate  CLEAN  every register row this push changed names a source class")
    return 0


PROVE = []


def prove(root: str) -> int:
    """Three cases in throwaway repositories: refusal, pass, and not-applicable."""
    import tempfile
    import shutil

    failures = []

    def build(tmp: str, register_text: str, then: str):
        os.makedirs(os.path.join(tmp, "scripts"), exist_ok=True)
        os.makedirs(os.path.join(tmp, "_shared"), exist_ok=True)
        os.makedirs(os.path.join(tmp, "submissions"), exist_ok=True)
        shutil.copy(os.path.join(root, "scripts", "state-source.py"), os.path.join(tmp, "scripts"))
        shutil.copy(os.path.join(root, "scripts", "state-source-gate.py"), os.path.join(tmp, "scripts"))
        with open(os.path.join(tmp, "_shared", "ACCOUNTS.md"), "w") as fh:
            fh.write(register_text)
        with open(os.path.join(tmp, "submissions", "OUTCOMES.md"), "w") as fh:
            fh.write("# outcomes\n\n")
        for cmd in (["init", "-q", "."], ["add", "-A"],
                    ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "base"]):
            git(tmp, *cmd)
        git(tmp, "update-ref", "refs/remotes/origin/main", "HEAD")
        with open(os.path.join(tmp, "_shared", "ACCOUNTS.md"), "a") as fh:
            fh.write(then)
        for cmd in (["add", "-A"], ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "change"]):
            git(tmp, *cmd)

    head = "| Account | Handle | What it entitles us to | Status | Evidence |\n| --- | --- | --- | --- | --- |\n"
    with tempfile.TemporaryDirectory() as tmp:
        build(tmp, head + "| Alpha | a | x | Verified | Profile page read 03:17 EET |\n",
              "| Beta | b | y | Verified | `brief` says so |\n")
        rc = judge(tmp, "origin/main")
        if rc != 0:
            failures.append("a changed row naming a class passed? expected 0, got %d" % rc)
        with tempfile.TemporaryDirectory() as tmp:
            build(tmp, head + "| Alpha | a | x | Verified | Profile page read 03:17 EET |\n",
                  "| Gamma | c | z | Blocked until 18 February | |\n")
            rc = judge(tmp, "origin/main")
            if rc != 1:
                failures.append("a changed row naming no class should refuse with 1, got %d" % rc)
        with tempfile.TemporaryDirectory() as tmp:
            build(tmp, head + "| Alpha | a | x | Verified | Profile page read 03:17 EET |\n", "")
            # touch a file that is not a register
            with open(os.path.join(tmp, "scripts", "note.txt"), "w") as fh:
                fh.write("x\n")
            for cmd in (["add", "-A"], ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "other"]):
                git(tmp, *cmd)
            rc = judge(tmp, "origin/main")
            if rc != 0:
                failures.append("a push touching no register should be not-applicable and pass, got %d" % rc)
    if failures:
        print("state-source-gate  REFUSED  its own cases:")
        for f in failures:
            print("  " + f)
        return 1
    print("state-source-gate  PROVEN  3 case(s): a classed change passes, an unclassed change refuses, a push that "
          "touches no register is not applicable")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Judge only the register rows this push changed.")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--base", default=None)
    ap.add_argument("--prove", action="store_true")
    args = ap.parse_args(argv)
    root = os.path.abspath(args.repo)
    if args.prove:
        return prove(root)
    base = base_ref(root, args.base)
    if base is None:
        print("state-source-gate  NOT MEASURABLE  no base ref (origin/main or HEAD~1) in this checkout, so the diff "
              "this push changed cannot be read")
        return 2
    return judge(root, base)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

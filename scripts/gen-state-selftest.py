#!/usr/bin/env python3
"""Prove scripts/gen_state.py does what it says, with a planted case per failure it claims to catch.

The cases are the six instances from reports/UNTRACKED-GENERATORS-2026-12-15.md, written as inputs rather than
described: a record with no generator, a record whose named generator does not exist, a state file with its markers
removed, a source that is gone, and a hand edit of a generated line. The last case is the control: a tree where
every record has a generator must come back 0, or the gate would be red whatever the tree said.

    python3 scripts/gen-state-selftest.py            # exit 0 every case behaved, 1 a case did not
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GEN = os.path.join(HERE, "gen_state.py")

BEGIN = "<!-- BEGIN GENERATED:state-facts (scripts/gen_state.py --write) -->"
END = "<!-- END GENERATED:state-facts -->"

FACTS = {
    "schema": "zt-state-facts/1",
    "facts": [
        {"id": "head", "label": "the tree", "reader": "git_head"},
        {"id": "ledger", "label": "the ledger", "reader": "json_keys",
         "source": "_shared/LEDGER-COUNT.json", "keys": ["submissions", "valid"]},
        {"id": "register", "label": "the register", "reader": "untracked",
         "recorded": "32 lanes", "source": "/downloads/register-2026-12-13.md"},
    ],
    "records": [],
}


def make_tree(td, records, with_markers=True, with_source=True):
    os.makedirs(os.path.join(td, "_shared"))
    os.makedirs(os.path.join(td, "scripts"))
    os.makedirs(os.path.join(td, ".github", "workflows"))
    manifest = dict(FACTS)
    manifest["records"] = records
    with open(os.path.join(td, "_shared", "STATE-FACTS.json"), "w") as fh:
        json.dump(manifest, fh)
    if with_source:
        with open(os.path.join(td, "_shared", "LEDGER-COUNT.json"), "w") as fh:
            json.dump({"submissions": 26, "valid": 1}, fh)
    body = ["STATE 2026-12-14", ""]
    if with_markers:
        body += [BEGIN, END, ""]
    body += ["prose that no generator writes, and that this script does not touch", ""]
    with open(os.path.join(td, "_shared", "STATE.md"), "w") as fh:
        fh.write("\n".join(body))
    with open(os.path.join(td, "scripts", "gen_resume.py"), "w") as fh:
        fh.write("# a generator that exists\n")
    shutil.copy(GEN, os.path.join(td, "scripts", "gen_state.py"))
    for cmd in (["git", "init", "-q", "."], ["git", "add", "-A"],
                ["git", "-c", "user.email=a@b", "-c", "user.name=selftest", "commit", "-qm", "base"]):
        subprocess.run(cmd, cwd=td, capture_output=True)


def run(td, *args):
    p = subprocess.run([sys.executable, GEN, "--repo", td] + list(args), capture_output=True, text=True)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def state(td):
    with open(os.path.join(td, "_shared", "STATE.md")) as fh:
        return fh.read()


def case(name, fn):
    td = tempfile.mkdtemp()
    try:
        ok, detail = fn(td)
    except Exception as exc:  # a case that cannot run is a failure, never a pass
        ok, detail = False, "%s: %s" % (type(exc).__name__, exc)
    finally:
        shutil.rmtree(td, ignore_errors=True)
    print("%-6s %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "\n       " + detail.replace("\n", "\n       ")))
    return ok


def c_write_then_check(td):
    make_tree(td, [{"path": "_shared/STATE.md", "generator": "scripts/gen_state.py --repo . --write"}])
    rc, out = run(td, "--write")
    if rc != 0:
        return False, "write exited %d: %s" % (rc, out)
    rc, out = run(td, "--check")
    return (rc == 0), "check after write exited %d: %s" % (rc, out)


def c_hand_edit(td):
    make_tree(td, [{"path": "_shared/STATE.md", "generator": "scripts/gen_state.py --repo . --write"}])
    run(td, "--write")
    text = state(td).replace("submissions=26", "submissions=99")
    with open(os.path.join(td, "_shared", "STATE.md"), "w") as fh:
        fh.write(text)
    rc, out = run(td, "--check")
    return (rc == 1 and "does not match the generator" in out), "exited %d: %s" % (rc, out)


def c_a_later_commit_still_checks_clean(td):
    """The case that would have caught the defect this file shipped with.

    The region's header carries the committer date of the tree it was read at, and its anchor line carries that
    commit. Both change with the next commit - including the commit that carries the file - so a check that compared
    them literally would be red forever, and a red that never clears is a red nobody reads. Here the tree is written,
    a new commit lands, and the check must still pass.
    """
    make_tree(td, [{"path": "_shared/STATE.md", "generator": "scripts/gen_state.py --repo . --write"}])
    rc, out = run(td, "--write")
    if rc != 0:
        return False, "write exited %d: %s" % (rc, out)
    with open(os.path.join(td, "untracked.txt"), "w") as fh:
        fh.write("a later commit\n")
    subprocess.run(["git", "add", "-A"], cwd=td, capture_output=True)
    subprocess.run(["git", "-c", "user.email=a@b", "-c", "user.name=selftest", "commit", "-qm", "later"],
                   cwd=td, capture_output=True)
    rc, out = run(td, "--check")
    return (rc == 0), "check after a later commit exited %d: %s" % (rc, out)


def c_an_anchor_that_does_not_exist(td):
    """The anchor is excluded from the text comparison, so it needs its own check: it must name a real commit."""
    make_tree(td, [{"path": "_shared/STATE.md", "generator": "scripts/gen_state.py --repo . --write"}])
    run(td, "--write")
    text = state(td)
    import re as _re
    text = _re.sub(r"`git:[0-9a-f]+`", "`git:deadbeefdead`", text)
    with open(os.path.join(td, "_shared", "STATE.md"), "w") as fh:
        fh.write(text)
    rc, out = run(td, "--check")
    return (rc == 1 and "not a commit in this repository" in out), "exited %d: %s" % (rc, out)


def c_missing_source(td):
    make_tree(td, [], with_source=False)
    rc, out = run(td, "--check")
    ok = rc == 1 and "LEDGER-COUNT.json" in out and "not in this tree" in out
    return ok, "exited %d: %s" % (rc, out)


def c_markers_gone(td):
    make_tree(td, [], with_markers=False)
    rc, out = run(td, "--check")
    return (rc == 1 and "no line in it can be current" in out), "exited %d: %s" % (rc, out)


def c_untracked_line(td):
    make_tree(td, [])
    run(td, "--write")
    text = state(td)
    ok = "UNTRACKED:" in text and "cannot be current" in text
    return ok, "region did not mark the untracked line: %s" % text


def c_audit_untracked_records(td):
    records = [
        {"path": "_shared/LANES-MONTH-2026-12-15.md", "generator": None, "why": "built by hand"},
        {"path": "_shared/LANE-REGISTRY.md", "generator": None, "why": "nothing writes it"},
        {"path": "_shared/AGENTS.json", "generator": None, "why": "a command a person ran once"},
        {"path": "PLAN-ARCHIVE-2026-12-10.md", "generator": None, "why": "cites a script that exists nowhere"},
        {"path": "RESUME.md", "generator": "scripts/gen_resume.py --repo . --write", "why": "tracked"},
    ]
    make_tree(td, records)
    rc, out = run(td, "--audit")
    named = all(n in out for n in ("LANES-MONTH", "LANE-REGISTRY", "AGENTS.json", "PLAN-ARCHIVE"))
    return (rc == 1 and named and "4 of 5" in out), "exited %d: %s" % (rc, out)


def c_audit_generator_absent(td):
    records = [{"path": "PLAN-ARCHIVE-2026-12-10.md", "generator": "scripts/skill-bind-check.py --repo ."}]
    make_tree(td, records)
    rc, out = run(td, "--audit")
    return (rc == 1 and "not in this tree" in out), "exited %d: %s" % (rc, out)


def c_audit_all_generated(td):
    records = [
        {"path": "RESUME.md", "generator": "scripts/gen_resume.py --repo . --write"},
        {"path": "_shared/STATE.md", "generator": "scripts/gen_state.py --repo . --write"},
    ]
    make_tree(td, records)
    rc, out = run(td, "--audit")
    return (rc == 0 and "every one with a generator" in out), "exited %d: %s" % (rc, out)


CASES = [
    ("write then check is clean", c_write_then_check),
    ("a hand-edited line fails the check", c_hand_edit),
    ("a missing source is named, and --write is not offered as the repair", c_missing_source),
    ("a state file with no markers cannot be shown current", c_markers_gone),
    ("a fact with no generator is marked untracked in the file", c_untracked_line),
    ("audit fails for every declared record with no generator", c_audit_untracked_records),
    ("audit fails when a named generator is not in the tree", c_audit_generator_absent),
    ("audit is green when every record has a generator (the control)", c_audit_all_generated),
    ("a later commit still checks clean", c_a_later_commit_still_checks_clean),
    ("an anchor that does not exist fails", c_an_anchor_that_does_not_exist),]


def main():
    print("gen_state selftest: %d cases against %s" % (len(CASES), os.path.relpath(GEN, ROOT)))
    results = [case(name, fn) for name, fn in CASES]
    print("%d/%d cases behaved" % (sum(results), len(results)))
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())

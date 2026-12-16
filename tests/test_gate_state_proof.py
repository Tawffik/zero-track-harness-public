"""Planted cases for the gate record: which gate passed when, committed and sealed.

The item is "a hundred gates decide what may be claimed and no committed file says which of them passed when". The fix
has two halves and each is planted here in both directions:

  * `gates/GATE-STATE.json` is a record, so a commit may carry it - and it must be sealed when it does, because an
    unsealed record is the loophole the ignored working state never had.
  * `_shared/GATE-STATE.json` is still a cache, so a commit that carries nothing but it is still refused. A fix that
    opened that path would have swapped the guard for the thing it guards.

Every case builds a throwaway git repository with a two-gate loop list, because the guard judges commits and there is
no way to judge a commit without one.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
GUARD = REPO / "scripts" / "state-file-guard.py"
PROOF_TOOL = REPO / "scripts" / "gate-proof.py"

LOOP = """import sys

GATES = [
    ("alpha", [sys.executable, "x.py"], True, "first gate"),
    ("beta", [sys.executable, "y.py"], False, "second gate"),
]
"""


def git(root, *args):
    return subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True)


def repo(tmp, state=None):
    """A git repository with the two scripts under test and a two-gate loop list."""
    os.makedirs(os.path.join(tmp, "scripts"))
    os.makedirs(os.path.join(tmp, "_shared"))
    for name in ("state-file-guard.py", "gate-proof.py"):
        shutil.copy(str(REPO / "scripts" / name), os.path.join(tmp, "scripts", name))
    with open(os.path.join(tmp, "scripts", "gate-loop.py"), "w") as fh:
        fh.write(LOOP)
    with open(os.path.join(tmp, "README.md"), "w") as fh:
        fh.write("the estate\n")
    if state is not None:
        with open(os.path.join(tmp, "_shared", "GATE-STATE.json"), "w") as fh:
            json.dump(state, fh)
    git(tmp, "init", "-q", "-b", "main")
    git(tmp, "config", "user.email", "t@example.com")
    git(tmp, "config", "user.name", "t")
    git(tmp, "add", "-A")
    git(tmp, "commit", "-q", "-m", "base")


def loop_state(rows):
    return {"loop": "gate-loop/1", "run_id": "2026-12-15T21:00:00+0200-9", "started_at": "2026-12-15T21:00:00+0200",
            "finished_at": "2026-12-15T21:02:00+0200", "interrupted_runs": [],
            "gates": {n: {"status": s, "blocking": True, "exit_code": 0 if s == "pass" else 1,
                          "last_pass_at": "2026-12-15T21:02:00+0200" if s == "pass" else None,
                          "failing_since": None if s == "pass" else "2026-12-15T21:02:00+0200"}
                      for n, s in rows}}


def run_guard(tmp, *extra):
    p = subprocess.run([sys.executable, str(os.path.join(tmp, "scripts", "state-file-guard.py")),
                        "--repo", tmp] + list(extra), capture_output=True, text=True)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def write_proof(tmp):
    p = subprocess.run([sys.executable, str(os.path.join(tmp, "scripts", "gate-proof.py")), "--repo", tmp, "--write"],
                       capture_output=True, text=True)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def commit(tmp, message, *paths):
    git(tmp, "add", "--", *paths)
    git(tmp, "commit", "-q", "-m", message)


def c_the_working_state_alone_is_still_refused(tmp):
    """The guard's original purpose, unchanged: a commit carrying nothing but the loop's cache cannot land."""
    repo(tmp)
    with open(os.path.join(tmp, "_shared", "GATE-STATE.json"), "w") as fh:
        fh.write("{}\n")
    commit(tmp, "state: the loop talking to itself", "_shared/GATE-STATE.json")
    rc, out = run_guard(tmp)
    return rc == 1 and "carries nothing but the loop's own state" in out, out


def c_a_sealed_record_lands_beside_other_work(tmp):
    """The item: the record of which gate passed when is committed, and the guard lets it through because it verifies."""
    repo(tmp, loop_state([("alpha", "pass"), ("beta", "fail")]))
    rc, out = write_proof(tmp)
    if rc != 0:
        return False, out
    with open(os.path.join(tmp, "notes.md"), "w") as fh:
        fh.write("the change this commit is about\n")
    commit(tmp, "gates: commit the loop's record", "gates/GATE-STATE.json", "notes.md")
    rc, out = run_guard(tmp)
    return rc == 0 and "record(s) sealed" in out, out


def c_the_record_names_the_run_it_came_from(tmp):
    """A record that cannot name its source is a claim. The run id and the digest of the cache are the source."""
    repo(tmp, loop_state([("alpha", "pass"), ("beta", "pass")]))
    rc, out = write_proof(tmp)
    if rc != 0:
        return False, out
    with open(os.path.join(tmp, "gates", "GATE-STATE.json")) as fh:
        proof = json.load(fh)
    ok = (proof["provenance"] == "loop-run"
          and proof["loop_run"]["run_id"] == "2026-12-15T21:00:00+0200-9"
          and proof["source_state"]["present"] is True
          and len(proof["source_state"]["sha256"] or "") == 64
          and proof["counts"]["pass"] == 2 and proof["counts"]["total"] == 2)
    return ok, json.dumps({k: proof[k] for k in ("provenance", "loop_run", "counts")})


def c_an_edited_record_is_refused(tmp):
    """Flipping a verdict after the fact is the one thing this file must not survive."""
    repo(tmp, loop_state([("alpha", "fail"), ("beta", "pass")]))
    rc, out = write_proof(tmp)
    if rc != 0:
        return False, out
    path = os.path.join(tmp, "gates", "GATE-STATE.json")
    with open(path) as fh:
        proof = json.load(fh)
    proof["gates"][0]["verdict"] = "pass"
    with open(path, "w") as fh:
        json.dump(proof, fh, indent=1)
    commit(tmp, "gates: the red was never there", "gates/GATE-STATE.json")
    rc, out = run_guard(tmp)
    return rc == 1 and "unsealed" in out and "does not recompute" in out, out


def c_a_record_of_nothing_is_refused(tmp):
    """An empty record proves nothing and is the shape a hand-written one takes."""
    repo(tmp, loop_state([("alpha", "pass"), ("beta", "pass")]))
    rc, out = write_proof(tmp)
    if rc != 0:
        return False, out
    path = os.path.join(tmp, "gates", "GATE-STATE.json")
    with open(path) as fh:
        proof = json.load(fh)
    proof["gates"] = []
    proof["counts"] = {"pass": 0, "fail": 0, "not_measured": 0, "not_proven": 0, "not_run": 0, "total": 0,
                       "blocking_red": []}
    with open(path, "w") as fh:
        json.dump(proof, fh, indent=1)
    commit(tmp, "gates: a record", "gates/GATE-STATE.json")
    rc, out = run_guard(tmp)
    return rc == 1 and "unsealed" in out, out


def c_a_tree_with_no_record_is_clean(tmp):
    repo(tmp)
    rc, out = run_guard(tmp)
    return rc == 0 and "CLEAN" in out, out


def case(name, fn):
    tmp = tempfile.mkdtemp()
    try:
        ok, detail = fn(tmp)
    except Exception as exc:
        ok, detail = False, "%s: %s" % (type(exc).__name__, exc)
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else "\n      " + str(detail).replace("\n", "\n      ")))
    return ok


if __name__ == "__main__":
    if not PROOF_TOOL.is_file():
        print("FAIL  scripts/gate-proof.py is not here, so there is no record to seal and nothing below can run")
        raise SystemExit(1)
    cases = [("the working state alone is still refused", c_the_working_state_alone_is_still_refused),
             ("a sealed record lands beside other work", c_a_sealed_record_lands_beside_other_work),
             ("the record names the run it came from", c_the_record_names_the_run_it_came_from),
             ("an edited record is refused", c_an_edited_record_is_refused),
             ("a record of nothing is refused", c_a_record_of_nothing_is_refused),
             ("a tree with no record is clean", c_a_tree_with_no_record_is_clean)]
    results = [case(n, f) for n, f in cases]
    print("\n%d/%d cases behaved" % (sum(results), len(results)))
    raise SystemExit(0 if all(results) else 1)

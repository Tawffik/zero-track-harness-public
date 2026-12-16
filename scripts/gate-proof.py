#!/usr/bin/env python3
"""gate-proof - the committed record of which gate passed when.

The gap this closes. `scripts/gate-loop.py` writes `_shared/GATE-STATE.json` and `_shared/GATE-STATE.md` on every run,
`.gitignore` refuses both, and `scripts/state-file-guard.py` refuses a commit that carries nothing but them. So the one
witness the estate has for "gate X passed at time T" was a file that a fresh clone does not have, and `.github/workflows/
gates.yml` has had no runner since 2026-12-07, so there was no second record either. A hundred gates decided what may be
claimed and no committed file said which of them had passed.

The decision, taken 2026-12-15 on the owner's instruction: **gate state is a record, not a cache.**

A cache is regenerable, and regenerating it destroys the thing it was needed for. The question "did the scope gate pass
on the tree this report was written against" is about a run that happened at a time; no later run answers it. That is why
this file lands instead of staying ignored, and why the working state stays ignored: the loop's scratch file is a cache
of the last run and is rewritten on the next one, while this file is sealed when it is written and never rewritten by a
run that measured nothing.

What makes it a record rather than the same file at a new path:

  * it carries the loop's `run_id`, the commit the run was against, and the time it finished;
  * it carries a digest of the working state it was derived from, so the record names its source;
  * it carries `proof_digest`, a sha256 over its own content, so an edited verdict is a broken seal and `--check` says so;
  * it carries every gate the loop's own list names, in that list's order, with the blocking flag copied from the list -
    so a gate cannot be dropped from the record, and a name the loop does not carry cannot be added to it;
  * a run that measured nothing writes `not_run` for every gate and says so in `provenance`. It never writes `pass`.
    A proof of nothing is still worth having: it is the difference between "no record" and "a record that says no run
    has happened", and only the second one can be caught being stale.

`scripts/state-file-guard.py` checks this file's seal on the way in, and `scripts/push.py` runs `--write` before it
commits the loop's record, so the file is refreshed by the path that already commits the loop's state.

    python3 scripts/gate-proof.py --repo . --write     # write gates/GATE-STATE.json from the loop's working state
    python3 scripts/gate-proof.py --repo . --check     # the committed proof still verifies against the gate list
    python3 scripts/gate-proof.py --repo . --prove     # planted cases, both directions

Exit 0 the proof verifies or was written; 1 it does not verify and the reason is named; 2 there is nothing to prove
(no proof committed, no gate list to prove against); 3 the check could not run.
"""
from __future__ import annotations

import argparse
import ast
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

PROOF = os.path.join("gates", "GATE-STATE.json")
STATE = os.path.join("_shared", "GATE-STATE.json")
LOOP = os.path.join("scripts", "gate-loop.py")
SCHEMA = "zt-gate-state/1"
VERDICTS = ("pass", "fail", "not_measured", "not_proven", "not_run")
# gate-loop's own status words, mapped to this file's. `never-run` is what the loop writes for a gate it has no row for;
# it is the same fact as `not_run` and is spelled the same way here so a reader has one vocabulary to learn.
FROM_LOOP = {"pass": "pass", "fail": "fail", "not-measured": "not_measured", "not-measured ": "not_measured",
             "not-proven": "not_proven", "never-run": "not_run"}
NO_RUN_READING = ("No loop run has written this record in this checkout, so every gate below reads `not_run`. "
                  "`not_run` is not a pass: it says the gate was not run against the tree this record was written from, and it is "
                  "the honest value until `python3 scripts/gate-loop.py --repo .` writes a state and "
                  "`scripts/gate-proof.py --write` seals it.")


def sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def gate_list(repo):
    """[(name, blocking, why)] from the loop's own GATES list, read as source, never imported.

    Read rather than imported for the reason `scripts/verifier-count.py` reads `app/gate.py` the same way: importing a
    runner runs it. Parsed with `ast` rather than a regex because the list carries `sys.executable` and multi-line
    strings, and a regex that agrees with the file today stops agreeing the first time an entry is reflowed.
    """
    path = os.path.join(repo, LOOP)
    if not os.path.isfile(path):
        return None, "%s is not here, so there is no gate list to prove against" % LOOP
    try:
        with open(path, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
    except (SyntaxError, OSError) as exc:
        return None, "%s could not be read as source: %s" % (LOOP, exc)
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        if not any(getattr(t, "id", None) == "GATES" for t in node.targets):
            continue
        out = []
        for elt in getattr(node.value, "elts", []):
            cells = getattr(elt, "elts", [])
            if len(cells) < 3 or not isinstance(cells[0], ast.Constant) or not isinstance(cells[0].value, str):
                return None, "an entry in %s's GATES list is not a (name, argv, blocking, why) tuple" % LOOP
            blocking = cells[2].value if isinstance(cells[2], ast.Constant) else True
            why = cells[3].value if len(cells) > 3 and isinstance(cells[3], ast.Constant) else ""
            out.append((cells[0].value, bool(blocking), why))
        if not out:
            return None, "%s carries an empty GATES list" % LOOP
        return out, None
    return None, "%s carries no GATES list" % LOOP


def tree_commit(repo):
    try:
        r = subprocess.run(["git", "-C", repo, "rev-parse", "HEAD"], capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 else None
    except OSError:
        return None


def working_state(repo):
    """(dict|None, text|None, reason). The loop's own scratch file: the source this record is derived from."""
    path = os.path.join(repo, STATE)
    if not os.path.isfile(path):
        return None, None, "%s is not in this checkout: the loop has not run here, or its state was cleared" % STATE
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        return json.loads(text), text, None
    except (OSError, ValueError) as exc:
        return None, None, "%s could not be read: %s" % (STATE, exc)


def build(repo):
    """(proof|None, problem|None). Deterministic: the same tree and the same working state give the same bytes."""
    gates, problem = gate_list(repo)
    if problem:
        return None, problem
    state, text, why = working_state(repo)
    rows, counts = [], {"pass": 0, "fail": 0, "not_measured": 0, "not_proven": 0, "not_run": 0}
    blocking_red = []
    loop_gates = (state or {}).get("gates") or {}
    for name, blocking, reason in gates:
        row = loop_gates.get(name) or {}
        word = FROM_LOOP.get(str(row.get("status") or "never-run").strip().lower(), "not_run")
        rows.append({
            "name": name,
            "blocking": blocking,
            "verdict": word,
            "exit": row.get("exit_code"),
            "last_pass_at": row.get("last_pass_at"),
            "failing_since": row.get("failing_since"),
            "why": reason,
        })
        counts[word] = counts.get(word, 0) + 1
        if word == "fail" and blocking:
            blocking_red.append(name)
    counts["total"] = len(rows)
    counts["blocking_red"] = blocking_red
    ran = any(r["verdict"] != "not_run" for r in rows)
    proof = {
        "schema": SCHEMA,
        "generated_by": "scripts/gate-proof.py",
        "provenance": "loop-run" if ran else "no-run",
        "reading": NO_RUN_READING if not ran else
                   ("Verdicts are the loop's own, read from the working state named in `source_state` and sealed here. "
                    "A `fail` on a blocking gate is the estate's red at the commit below, not a mistake in this file."),
        "loop_run": ({"run_id": state.get("run_id"), "started_at": state.get("started_at"),
                      "finished_at": state.get("finished_at"), "loop": state.get("loop")}
                     if state else None),
        "tree_commit": tree_commit(repo),
        "source_state": {"path": STATE.replace(os.sep, "/"), "present": text is not None,
                         "sha256": sha256(text) if text is not None else None,
                         "why_absent": why},
        "counts": counts,
        "gates": rows,
    }
    proof["proof_digest"] = seal(proof)
    return proof, None


def seal(proof):
    body = {k: v for k, v in proof.items() if k != "proof_digest"}
    return "sha256:" + sha256(canonical(body))


def verify(proof, repo):
    """[problems] for a proof object against the loop's own gate list. Empty means it verifies."""
    problems = []
    if not isinstance(proof, dict):
        return ["the proof is not a JSON object"]
    if proof.get("schema") != SCHEMA:
        problems.append("schema is %r, not %r" % (proof.get("schema"), SCHEMA))
    listed, problem = gate_list(repo)
    if problem:
        return problems + [problem]
    names = [g[0] for g in listed]
    rows = proof.get("gates")
    if not isinstance(rows, list) or not rows:
        return problems + ["the proof carries no gate rows, so it proves nothing"]
    seen = [r.get("name") for r in rows if isinstance(r, dict)]
    missing = [n for n in names if n not in seen]
    extra = [n for n in seen if n not in names]
    if missing:
        problems.append("%d gate(s) in the loop's list are absent from the record: %s"
                        % (len(missing), ", ".join(missing)))
    if extra:
        problems.append("%d name(s) in the record are not gates in the loop's list: %s"
                        % (len(extra), ", ".join(extra)))
    if seen != names and not missing and not extra:
        problems.append("the gate rows are out of the loop's order")
    for row, (name, blocking, _why) in zip(rows, listed):
        if not isinstance(row, dict):
            problems.append("a gate row is not an object")
            continue
        if row.get("verdict") not in VERDICTS:
            problems.append("%s carries verdict %r, which is not one of %s"
                            % (row.get("name"), row.get("verdict"), ", ".join(VERDICTS)))
        if row.get("name") == name and bool(row.get("blocking")) != blocking:
            problems.append("%s carries blocking=%r where the loop's list says %r"
                            % (name, row.get("blocking"), blocking))
    counts = proof.get("counts") or {}
    for word in VERDICTS:
        got = sum(1 for r in rows if isinstance(r, dict) and r.get("verdict") == word)
        if counts.get(word) != got:
            problems.append("counts.%s says %r and the rows say %d" % (word, counts.get(word), got))
    if counts.get("total") != len(rows):
        problems.append("counts.total says %r and there are %d rows" % (counts.get("total"), len(rows)))
    if proof.get("provenance") not in ("loop-run", "no-run"):
        problems.append("provenance is %r, which is neither `loop-run` nor `no-run`" % (proof.get("provenance"),))
    if proof.get("provenance") == "no-run" and any(
            isinstance(r, dict) and r.get("verdict") != "not_run" for r in rows):
        problems.append("provenance says `no-run` while a row claims a verdict, so the record says two things")
    if proof.get("provenance") == "loop-run" and not proof.get("loop_run"):
        problems.append("provenance says `loop-run` and the record names no run")
    if proof.get("proof_digest") != seal(proof):
        problems.append("proof_digest does not recompute: the file has been edited since it was written")
    return problems


def read_proof(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh), None
    except OSError as exc:
        return None, "%s could not be read: %s" % (path, exc)
    except ValueError as exc:
        return None, "%s is not JSON: %s" % (path, exc)


def check(repo, path=None):
    """(exit code, lines). 0 verifies, 1 does not, 2 nothing to prove against."""
    target = path or os.path.join(repo, PROOF)
    proof, problem = read_proof(target)
    if problem:
        return 2, ["gate-proof/1  NOTHING TO PROVE  %s" % problem]
    problems = verify(proof, repo)
    if problems:
        return 1, ["gate-proof/1  RED  %s" % p for p in problems] + \
                  ["gate-proof/1  a record of which gate passed when is only worth its seal"]
    c = proof["counts"]
    return 0, ["gate-proof/1  CLEAN  %d gate(s): %d pass, %d fail, %d not-measured, %d not-proven, %d not-run; "
               "blocking red: %s; sealed %s, %s"
               % (c["total"], c["pass"], c["fail"], c["not_measured"], c["not_proven"], c["not_run"],
                  ", ".join(c["blocking_red"]) or "none", proof["proof_digest"][7:19],
                  proof.get("tree_commit") or "no commit named")]


def write(repo):
    proof, problem = build(repo)
    if problem:
        print("gate-proof/1  NOTHING TO PROVE  %s" % problem)
        return 2
    out = os.path.join(repo, PROOF)
    if proof["provenance"] == "no-run":
        previous, _ = read_proof(out)
        if isinstance(previous, dict) and previous.get("provenance") == "loop-run":
            # A fresh clone has no working state, and overwriting a run-backed record with a proof of nothing would
            # delete the only evidence the estate has that those gates passed. Refusing is the whole point of the
            # record being a record; the next run writes a new one.
            print("gate-proof/1  KEPT  %s already holds a record from a loop run (%s); this checkout has no working "
                  "state, and a proof of nothing does not replace a proof of something"
                  % (PROOF, (previous.get("loop_run") or {}).get("run_id") or "run unnamed"))
            return 0
    os.makedirs(os.path.dirname(out), exist_ok=True)
    text = json.dumps(proof, indent=1, sort_keys=False) + "\n"
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(text)
    c = proof["counts"]
    print("gate-proof/1  WROTE  %s  provenance=%s  %d gate(s): %d pass, %d fail, %d not-run; sealed %s"
          % (PROOF, proof["provenance"], c["total"], c["pass"], c["fail"], c["not_run"],
             proof["proof_digest"][7:19]))
    return 0


# ------------------------------------------------------------------ planted cases


def fixture(tmp, gates, state=None):
    os.makedirs(os.path.join(tmp, "scripts"), exist_ok=True)
    os.makedirs(os.path.join(tmp, "_shared"), exist_ok=True)
    rows = "".join('    ("%s", [sys.executable, "x.py"], %s, "why %s"),\n' % (n, "True" if b else "False", n)
                   for n, b in gates)
    with open(os.path.join(tmp, LOOP), "w", encoding="utf-8") as fh:
        fh.write("import sys\n\nGATES = [\n%s]\n" % rows)
    if state is not None:
        with open(os.path.join(tmp, STATE), "w", encoding="utf-8") as fh:
            json.dump(state, fh)


def loop_state(rows):
    return {"loop": "gate-loop/1", "run_id": "2026-12-15T21:00:00+0200-1", "started_at": "2026-12-15T21:00:00+0200",
            "finished_at": "2026-12-15T21:02:00+0200", "interrupted_runs": [],
            "gates": {n: {"status": s, "blocking": True, "exit_code": 0 if s == "pass" else 1,
                          "last_pass_at": "2026-12-15T21:02:00+0200" if s == "pass" else None,
                          "failing_since": None if s == "pass" else "2026-12-15T21:02:00+0200"} for n, s in rows}}


def c_a_run_becomes_a_sealed_record(tmp):
    fixture(tmp, [("alpha", True), ("beta", True), ("gamma", False)],
            loop_state([("alpha", "pass"), ("beta", "pass"), ("gamma", "fail")]))
    proof, problem = build(tmp)
    if problem:
        return False, problem
    c = proof["counts"]
    ok = (proof["provenance"] == "loop-run" and c["pass"] == 2 and c["fail"] == 1 and c["total"] == 3
          and c["blocking_red"] == [] and proof["gates"][2]["blocking"] is False)
    return ok, json.dumps(c)


def c_a_blocking_fail_is_named_as_the_red(tmp):
    fixture(tmp, [("alpha", True), ("beta", True)], loop_state([("alpha", "fail"), ("beta", "pass")]))
    proof, problem = build(tmp)
    if problem:
        return False, problem
    return proof["counts"]["blocking_red"] == ["alpha"], json.dumps(proof["counts"])


def c_the_same_tree_gives_the_same_bytes(tmp):
    fixture(tmp, [("alpha", True)], loop_state([("alpha", "pass")]))
    one, _ = build(tmp)
    two, _ = build(tmp)
    return canonical(one) == canonical(two), "the two builds differ"


def c_an_edited_verdict_breaks_the_seal(tmp):
    fixture(tmp, [("alpha", True), ("beta", True)], loop_state([("alpha", "pass"), ("beta", "pass")]))
    proof, problem = build(tmp)
    if problem:
        return False, problem
    proof["gates"][0]["verdict"] = "fail"
    problems = verify(proof, tmp)
    return any("proof_digest does not recompute" in p for p in problems), "; ".join(problems)


def c_a_dropped_gate_is_refused(tmp):
    fixture(tmp, [("alpha", True), ("beta", True)], loop_state([("alpha", "pass"), ("beta", "pass")]))
    proof, problem = build(tmp)
    if problem:
        return False, problem
    proof["gates"] = proof["gates"][:1]
    proof["counts"]["total"] = 1
    proof["proof_digest"] = seal(proof)
    problems = verify(proof, tmp)
    return any("absent from the record" in p for p in problems), "; ".join(problems)


def c_an_invented_gate_is_refused(tmp):
    fixture(tmp, [("alpha", True)], loop_state([("alpha", "pass")]))
    proof, problem = build(tmp)
    if problem:
        return False, problem
    proof["gates"].append({"name": "made-up", "blocking": True, "verdict": "pass", "exit": 0,
                           "last_pass_at": None, "failing_since": None, "why": ""})
    proof["counts"]["total"] = 2
    proof["counts"]["pass"] = 2
    proof["proof_digest"] = seal(proof)
    problems = verify(proof, tmp)
    return any("not gates in the loop's list" in p for p in problems), "; ".join(problems)


def c_no_run_is_a_sealed_record_of_nothing(tmp):
    fixture(tmp, [("alpha", True), ("beta", True)], state=None)
    proof, problem = build(tmp)
    if problem:
        return False, problem
    ok = (proof["provenance"] == "no-run" and proof["counts"]["not_run"] == 2
          and proof["counts"]["pass"] == 0 and not verify(proof, tmp))
    return ok, json.dumps(proof["counts"])


def c_a_proof_of_nothing_does_not_replace_a_run(tmp):
    fixture(tmp, [("alpha", True)], loop_state([("alpha", "pass")]))
    write(tmp)
    os.remove(os.path.join(tmp, STATE))
    rc = write(tmp)
    proof, _ = read_proof(os.path.join(tmp, PROOF))
    return rc == 0 and proof["provenance"] == "loop-run", "rc=%s provenance=%s" % (rc, proof.get("provenance"))


def c_a_tree_with_no_gate_list_is_not_proved(tmp):
    os.makedirs(os.path.join(tmp, "scripts"), exist_ok=True)
    proof, problem = build(tmp)
    return proof is None and "gate list" in (problem or ""), str(problem)


def prove():
    cases = [("a loop run becomes a sealed record with the loop's own verdicts", c_a_run_becomes_a_sealed_record),
             ("a blocking fail is named as the red", c_a_blocking_fail_is_named_as_the_red),
             ("the same tree and state give the same bytes", c_the_same_tree_gives_the_same_bytes),
             ("an edited verdict breaks the seal", c_an_edited_verdict_breaks_the_seal),
             ("a gate dropped from the record is refused", c_a_dropped_gate_is_refused),
             ("a gate the loop does not carry is refused", c_an_invented_gate_is_refused),
             ("no run is a sealed record of nothing, not a pass", c_no_run_is_a_sealed_record_of_nothing),
             ("a proof of nothing does not replace a proof of something", c_a_proof_of_nothing_does_not_replace_a_run),
             ("a tree with no gate list is not proved", c_a_tree_with_no_gate_list_is_not_proved)]
    results = []
    for name, fn in cases:
        tmp = tempfile.mkdtemp(prefix="gate-proof-case-")
        try:
            ok, detail = fn(tmp)
        except Exception as exc:                       # a case that crashes is a case that failed
            ok, detail = False, "%s: %s" % (type(exc).__name__, exc)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else "\n      " + str(detail).replace("\n", "\n      ")))
        results.append(ok)
    print("\n%d/%d cases behaved" % (sum(results), len(results)))
    return 0 if all(results) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(prog="gate-proof")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--file", default=None, help="check this proof file instead of gates/GATE-STATE.json")
    ap.add_argument("--prove", action="store_true")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.repo)
    if a.prove:
        rc = prove()
        if rc:
            return rc
        if not (a.write or a.check):
            return 0
    if a.write:
        return write(root)
    if a.check or a.file:
        rc, lines = check(root, a.file)
        for line in lines:
            print(line)
        return rc
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())

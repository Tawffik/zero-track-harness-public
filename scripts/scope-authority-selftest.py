#!/usr/bin/env python3
"""scope-authority-selftest - the links that read a scope read the object the scope link writes.

The scope object (`programmes/<slug>/scope.json`) is the estate's scope authority: `zt_scope.py` builds it from the
programme's own page after removing the out-of-scope block, `zt_fetch.py` probes only the hosts it lists and
`zt_gate.py` refuses a ledger host it does not authorise. Two readers were outside that rule until 2026-12-15:

  * the join parsed `scope.md` prose itself and never opened the object, so a programme whose object the scope
    link refused was still joined from its prose - and a programme with no scope section queued every fetched
    host, because a missing statement was read as "everything is in scope";
  * the fetcher applied the object to endpoint probes only, so a name the published page excludes was written
    into `subdomains.txt`, which is the file the join reads.

Each case below is a tree, a command and the row count that must come out. Exit 0 only when every case holds.

    python3 scripts/scope-authority-selftest.py
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TRIAGE = os.path.join(HERE, "zt_triage.py")
FETCH = os.path.join(HERE, "zt_fetch.py")


def tree(tmp, slug="p", scope_md="# Programme\n\nA page with no scope statement in it.\n", obj=None,
         hosts=("good.p.example",)):
    repo = os.path.join(tmp, "repo")
    d = os.path.join(repo, "programmes", slug)
    os.makedirs(d, exist_ok=True)
    os.makedirs(os.path.join(repo, "submissions"), exist_ok=True)
    os.makedirs(os.path.join(repo, "_shared"), exist_ok=True)
    with open(os.path.join(d, "subdomains.txt"), "w", encoding="utf-8") as f:
        f.write("# subdomains\n" + "\n".join(hosts) + "\n")
    if scope_md is not None:
        with open(os.path.join(d, "scope.md"), "w", encoding="utf-8") as f:
            f.write(scope_md)
    if obj is not None:
        with open(os.path.join(d, "scope.json"), "w", encoding="utf-8") as f:
            json.dump(obj, f)
    return repo


def triage_rows(repo, path=os.path.join("submissions", "_QUEUE-TRIAGE.md")):
    p = os.path.join(repo, path)
    if not os.path.isfile(p):
        return []
    with open(p, encoding="utf-8") as f:
        return [l for l in f.read().splitlines() if l.startswith("| TRI-")]


def run(repo, *argv):
    return subprocess.run([sys.executable, TRIAGE, "--repo", repo] + list(argv),
                          capture_output=True, text=True)


def case(label, ok, detail=""):
    if ok:
        print("ok    %s" % label)
        return 0
    print("FAIL  %s\n      %s" % (label, detail))
    return 1


def main():
    failures = 0
    tmp = tempfile.mkdtemp(prefix="scope-authority-")
    try:
        # A. No scope statement anywhere: nothing is queued, and the run says why instead of queueing every host.
        repo = tree(os.path.join(tmp, "a"))
        p = run(repo, "--run-id", "a")
        rows = triage_rows(repo)
        failures += case("A a programme with no scope statement queues nothing",
                         p.returncode == 2 and not rows,
                         "exit %d, %d row(s)\n%s" % (p.returncode, len(rows), p.stdout[-400:]))

        # B. The object's exclusions win over the file the fetch wrote.
        repo = tree(os.path.join(tmp, "b"), scope_md="# Scope\n\n*.p.example\n",
                    obj={"host_coverage": "hosts", "in_scope_hosts": ["*.p.example"],
                         "out_of_scope_hosts": ["bad.p.example"]},
                    hosts=("good.p.example", "bad.p.example"))
        p = run(repo, "--run-id", "b")
        rows = triage_rows(repo)
        failures += case("B a host the scope object excludes is not queued",
                         p.returncode == 0 and len(rows) == 1 and "bad.p.example" not in "".join(rows)
                         and "good.p.example" in "".join(rows),
                         "exit %d, rows=%r" % (p.returncode, rows))

        # C. No object: the prose fallback still joins, and the run says which authority it read.
        repo = tree(os.path.join(tmp, "c"), scope_md="# Scope\n\n*.p.example\n")
        p = run(repo, "--run-id", "c")
        rows = triage_rows(repo)
        failures += case("C with no object the prose is still read, and named",
                         p.returncode == 0 and len(rows) == 1 and "parsed scope.md itself" in p.stdout,
                         "exit %d, rows=%d\n%s" % (p.returncode, len(rows), p.stdout[-400:]))

        # D. A fixture run proves the mechanism without writing into the estate's queue, log or evidence.
        repo = tree(os.path.join(tmp, "d"))
        p = run(repo, "--fixture", "--run-id", "d")
        estate_rows = triage_rows(repo)
        fixture_rows = triage_rows(repo, os.path.join("_shared", "fixture", "_QUEUE-TRIAGE.md"))
        estate_log = os.path.isfile(os.path.join(repo, "_shared", "LOOP-LOG.md"))
        failures += case("D a fixture run writes under _shared/fixture/ and not into the estate's queue",
                         p.returncode == 0 and not estate_rows and not estate_log and len(fixture_rows) == 1,
                         "exit %d, estate rows=%d, estate log=%s, fixture rows=%d"
                         % (p.returncode, len(estate_rows), estate_log, len(fixture_rows)))

        # E. The fetcher drops a host the object excludes, and only for that reason.
        probe = ("import sys, json; sys.path.insert(0, %r); import zt_fetch as F; "
                 "kept, dropped = F.drop_excluded({'good.p.example', 'bad.p.example'}, "
                 "{'out_of_scope_hosts': ['bad.p.example'], 'in_scope_hosts': ['*.p.example']}); "
                 "print(json.dumps([sorted(kept), dropped]))" % HERE)
        p = subprocess.run([sys.executable, "-c", probe], capture_output=True, text=True)
        try:
            kept, dropped = json.loads(p.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            kept, dropped = None, None
        failures += case("E the fetcher drops an excluded host and keeps the rest",
                         kept == ["good.p.example"] and dropped == 1,
                         "kept=%r dropped=%r\n%s" % (kept, dropped, (p.stderr or "")[-300:]))
        # F. The age of the authority a reader read is recorded, and said out loud when it is stale. The scope
        # link runs last and its objects are read by links that run before it, so every consumer reads a previous
        # run's object; until 2026-12-15 no reader said how old it was.
        repo = tree(os.path.join(tmp, "f"), scope_md=None,
                    obj={"host_coverage": "hosts", "in_scope_hosts": ["*.p.example"],
                         "out_of_scope_hosts": []})
        old_time = __import__("time").time() - 72 * 3600
        os.utime(os.path.join(repo, "programmes", "p", "scope.json"), (old_time, old_time))
        p = run(repo, "--run-id", "f")
        seal = os.path.join(repo, "_shared", "loop-evidence", "f.json")
        recorded = {}
        if os.path.isfile(seal):
            with open(seal, encoding="utf-8") as f:
                recorded = (json.load(f).get("scope_objects") or {}).get("p") or {}
        failures += case("F a stale scope object is recorded with its age and named",
                         p.returncode == 0 and recorded.get("age_hours", 0) > 24
                         and "hour(s) old" in p.stdout,
                         "exit %d, recorded=%r\n%s" % (p.returncode, recorded, p.stdout[-300:]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("\n%d case(s) failed" % failures if failures else "\nall cases behaved")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

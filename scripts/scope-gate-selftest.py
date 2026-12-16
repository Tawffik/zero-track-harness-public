#!/usr/bin/env python3
"""Prove scope-gate.py fails on what it should and stays quiet on what it should.

Ten cases. The two that matter most are G and D: a file name is not a host, and an asset name the
scope does not spell out is a note rather than a failure. A gate that fires on those is a gate people
learn to skip.

  python3 scripts/scope-gate_selftest.py     # exit 0 when every case behaves
"""
from __future__ import annotations
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.join(HERE, "scope-gate.py")

SCOPE = {
    "schema": 1, "slug": "demo", "programme": "Demo", "platform": "Bugcrowd",
    "authorisation_reference": "https://bugcrowd.com/engagements/demo",
    "read_on": "2026-12-01", "assets": [{"tier": "Tier 1", "covers": "console.demo.io", "band": "P1"}],
    "in_scope_text": [], "in_scope_hosts": ["console.demo.io", "*.demo.io"],
    "out_of_scope_hosts": ["video.demo-video.test"], "host_coverage": "hosts",
}
SCOPE_NOHOST = dict(SCOPE, in_scope_hosts=[], out_of_scope_hosts=[], host_coverage="none")


def build(root, slug, scope, ledger):
    d = os.path.join(root, "programmes", slug)
    os.makedirs(d, exist_ok=True)
    if scope is not None:
        json.dump(scope, open(os.path.join(d, "scope.json"), "w"))
    if ledger is not None:
        json.dump(ledger, open(os.path.join(d, "LEDGER.json"), "w"))


def run(root, *args):
    p = subprocess.run([sys.executable, GATE, "--repo", root] + list(args),
                       capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def case(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + (("  <- " + detail.strip()) if detail and not cond else ""))
    return 0 if cond else 1


def main():
    root = tempfile.mkdtemp(prefix="scopegate-")
    bad = 0
    try:
        build(root, "clean", SCOPE, {"assets": [], "rows": [{"asset": "console.demo.io"}]})
        rc, out = run(root, "--slug", "clean")
        bad += case("A a ledger inside the scope passes", rc == 0, out)

        build(root, "out", SCOPE, {"assets": [{"name": "video.demo-video.test"}], "rows": []})
        rc, out = run(root, "--slug", "out")
        bad += case("B a host on the out-of-scope list fails", rc == 2 and "host-out-of-scope" in out, out)

        build(root, "unlisted", SCOPE, {"assets": [{"name": "api.other.test"}], "rows": []})
        rc, out = run(root, "--slug", "unlisted")
        bad += case("C a host on no row fails", rc == 2 and "host-not-in-scope" in out, out)

        build(root, "names", SCOPE, {"assets": [{"name": "some-claim-name"}], "rows": []})
        rc, out = run(root, "--slug", "names")
        bad += case("D an asset name the scope does not spell out is a failure on a programme whose "
                    "assets are hosts", rc == 2 and "FAIL asset-not-in-scope" in out, out)

        build(root, "wordpress-plugins", SCOPE,
              {"assets": [{"name": "some-claim-name"}, {"name": "another-claim"}], "rows": []})
        rc, out = run(root, "--slug", "wordpress-plugins")
        bad += case("D2 the same shape on a plugin-class programme collapses to one information line",
                    rc == 0 and "NOTE asset-not-in-scope: 2 asset row(s)" in out, out)

        build(root, "nohost", SCOPE_NOHOST, {"rows": [{"asset": "console.demo.io"}]})
        rc, out = run(root, "--slug", "nohost")
        # The case is unchanged; what changed on 2026-12-09 is the status it must come back with. A page that
        # states its assets as a class names no host to judge against, so the host axis is not measured - the
        # loop's third status, exit 6 - rather than a red that refuses every push in the estate for a page that
        # was read correctly. It is still named on every run, with the hosts it could not judge.
        bad += case("E a scope that names no hosts cannot judge a ledger that names one",
                    rc == 6 and "host-axis-not-applicable" in out and "console.demo.io" in out, out)

        build(root, "noscope", None, {"rows": []})
        rc, out = run(root, "--slug", "noscope")
        bad += case("F a programme with no scope object is not judged", rc == 3 and "no-scope-object" in out, out)

        # F2/F3. two scope files, both directions. The object is present and green in the twin case on purpose:
        # the gate must not be able to read a green object while the page it was built from is one of two that can
        # drift, and the refusal has to name both files because the fix is to delete one.
        build(root, "twice", SCOPE, {"rows": [{"asset": "console.demo.io"}]})
        for name in ("SCOPE.md", "scope.md"):
            open(os.path.join(root, "programmes", "twice", name), "w").write("# the same page\n")
        rc, out = run(root, "--slug", "twice")
        bad += case("F2 a folder with two scope files fails, naming both",
                    rc == 2 and "two-scope-files" in out and "SCOPE.md" in out and "scope.md" in out, out)
        build(root, "once", SCOPE, {"rows": [{"asset": "console.demo.io"}]})
        open(os.path.join(root, "programmes", "once", "SCOPE.md"), "w").write("# the page\n")
        rc, out = run(root, "--slug", "once")
        bad += case("F3 a folder with one scope file is judged as before", rc == 0, out)

        build(root, "files", SCOPE, {"rows": [{"path": "scripts/config.ts"},
                                              {"path": "notes/scope.md"},
                                              {"path": "src/restore.rs"}]})
        rc, out = run(root, "--slug", "files")
        bad += case("G a file name is not a host", rc == 0 and "host-" not in out, out)

        rec = {"host": "video.demo-video.test", "kind": "related", "date": "2026-12-05",
               "evidence": "CNAME target of console.demo.io; never contacted"}
        build(root, "record", SCOPE, {"rows": [{"note": "video.demo-video.test"}],
                                      "name_records": [rec]})
        rc, out = run(root, "--slug", "record")
        bad += case("H a dated record with all four fields is printed and not judged",
                    rc == 0 and "not judged (related, 2026-12-05)" in out
                    and "video.demo-video.test" in out, out)

        thin = {k: v for k, v in rec.items() if k != "evidence"}
        build(root, "thin", SCOPE, {"assets": [{"name": "video.demo-video.test"}],
                                    "name_records": [thin]})
        rc, out = run(root, "--slug", "thin")
        bad += case("I a record missing a field is not a record: the name is judged and the field named",
                    rc == 2 and "host-out-of-scope" in out and "missing evidence" in out, out)

        build(root, "wrongkind", SCOPE, {"assets": [{"name": "video.demo-video.test"}],
                                         "name_records": [dict(rec, kind="ignore this")]})
        rc, out = run(root, "--slug", "wrongkind")
        bad += case("J a kind that is neither related nor excluded is not a record",
                    rc == 2 and "host-out-of-scope" in out and "kind" in out, out)
        build(root, "excl", SCOPE, {"assets": [], "rows": [{"note": "api.other.test"}],
                                     "excluded_claims": [{"name": "api.other.test",
                                                          "reason": "apex-not-covered",
                                                          "source": "programmes/demo/scope.md:1"}]})
        rc, out = run(root, "--slug", "excl")
        bad += case("K a verdict in the ledger prints as EXCLUDED with its reason and passes",
                    rc == 0 and "EXCLUDED api.other.test - apex-not-covered" in out, out)

        build(root, "wild", SCOPE, {"assets": [{"name": "*.demo.io"}], "rows": []})
        rc, out = run(root, "--slug", "wild")
        bad += case("L the scope's own wildcard row prints as information, not a failure",
                    rc == 0 and "NOTE wildcard-row: *.demo.io" in out, out)

        build(root, "rowhost", SCOPE, {"assets": [], "rows": [{"note": "api.other.test"}]})
        rc, out = run(root, "--slug", "rowhost")
        bad += case("N a host named in a ledger row fails the programme: a row records work done",
                    rc == 2 and "host-in-ledger-row: api.other.test (rows[0].note)" in out, out)

        build(root, "prosehost", SCOPE, {"assets": [], "constraints": ["api.other.test is out of reach"]})
        rc, out = run(root, "--slug", "prosehost")
        bad += case("O the same host in a field that is not a ledger row still warns and does not fail",
                    rc == 0 and "WARNING host-in-prose: api.other.test (constraints[0])" in out
                    and "host-in-ledger-row" not in out, out)

        build(root, "prov", SCOPE, {"assets": [], "rows": [{"source": "scope.md :: table row \"api.other.test\""}]})
        rc, out = run(root, "--slug", "prov")
        bad += case("M a host named only in a citation is not a host claim",
                    rc == 0 and "host-" not in out, out)
    finally:
        shutil.rmtree(root, ignore_errors=True)

    print("\n" + ("all cases behaved" if not bad else f"{bad} case(s) failed"))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

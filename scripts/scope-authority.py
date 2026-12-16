#!/usr/bin/env python3
"""Fail when the pipeline's scope authority and the estate's scope records have drifted apart.

The pipeline gate reads one file - `scope/authoritative_scope.yaml` in the BugBountyCI checkout, read by
`.github/workflows/zero-track-hunter.yml` and by SRA's ScopeGuard through SCOPE_AUTHORITY_PATH. The estate's
scope record is `programmes/<slug>/scope.json`, which `radar/radar_board.py` builds the board from.

Nothing compared them until 2026-12-11, and the split was real: 20 programmes in the records named hosts the
authority refused, and inside the approved set 16 enabled patterns were named by no record at all. The
authority is now generated from the records (`scope_build.py` in BugBountyCI); this gate is what stops the
two drifting again.

    python3 scripts/scope-authority.py --repo .            # judge
    python3 scripts/scope-authority.py --repo . --prove    # run its planted cases, then judge

Exit 0 all clean, 1 drift, 2 could not measure (no BugBountyCI checkout - recorded as `not-measured`,
never as a pass).

The BugBountyCI checkout is found by `--bbci`, then `$BUG_BOUNTY_CI_DIR`, then a sibling `../BugBountyCI`,
then `../../BugBountyCI`. A box with no checkout cannot compare anything, and says so instead of passing.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def find_bbci(explicit, repo):
    candidates = [explicit, os.environ.get("BUG_BOUNTY_CI_DIR")]
    parent = os.path.dirname(os.path.abspath(repo))
    candidates += [os.path.join(parent, "BugBountyCI"), os.path.join(parent, os.pardir, "BugBountyCI")]
    for c in candidates:
        if c and os.path.isfile(os.path.join(c, "scripts", "scope_build.py")):
            return os.path.abspath(c)
    return None


def prove(bbci):
    """Two planted cases: a record that names the pattern, and one that stops naming it."""
    ok = True
    tmp = tempfile.mkdtemp(prefix="scope-authority-prove-")
    try:
        for case, host, want in (("named", "demo.example", 0), ("dropped", "other.example", 1)):
            rec = os.path.join(tmp, case, "records", "demo")
            os.makedirs(rec)
            with open(os.path.join(rec, "scope.json"), "w", encoding="utf-8") as fh:
                fh.write('{"slug": "demo", "in_scope_hosts": ["%s"], "assets": []}' % host)
            approvals = os.path.join(tmp, case, "approvals.yaml")
            with open(approvals, "w", encoding="utf-8") as fh:
                fh.write(
                    "version: 1\ndefault_max_risk_tier: active_safe\nprograms:\n"
                    "- id: demo\n  approved: true\n  records: [demo]\n  records_missing: []\n"
                    "  enabled:\n  - pattern: demo.example\n    note: ''\n"
                    "  excluded: []\n  exceptions: []\n  rate_limit_rps: null\n  required_headers: []\n")
            out = subprocess.run(
                [sys.executable, "scripts/scope_build.py", "--check", "--strict",
                 "--approvals", approvals, "--records", os.path.join(tmp, case, "records")],
                cwd=bbci, capture_output=True, text=True)
            got = out.returncode
            print("prove %-8s want exit %d, got %d" % (case, want, got))
            if got != want:
                ok = False
                print((out.stdout or "")[-600:] + (out.stderr or "")[-400:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return ok


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--bbci", default=None)
    ap.add_argument("--prove", action="store_true")
    args = ap.parse_args(argv)

    bbci = find_bbci(args.bbci, args.repo)
    if bbci is None:
        print("CANNOT CHECK: no BugBountyCI checkout holding scripts/scope_build.py. Looked at --bbci, "
              "$BUG_BOUNTY_CI_DIR, ../BugBountyCI and ../../BugBountyCI. A box with no checkout compares "
              "nothing, and this is recorded as not-measured rather than a pass.")
        return 2

    if args.prove:
        if not prove(bbci):
            print("FAIL: the gate's own planted cases did not behave")
            return 1

    records = os.path.join(os.path.abspath(args.repo), "programmes")
    if not os.path.isdir(records):
        print("CANNOT CHECK: no programmes/ directory under %s" % os.path.abspath(args.repo))
        return 2

    print("authority: %s/scope/authoritative_scope.yaml" % bbci)
    print("records  : %s" % records)
    out = subprocess.run(
        [sys.executable, "scripts/scope_build.py", "--check", "--records", records],
        cwd=bbci, capture_output=True, text=True)
    tail = (out.stdout or "").strip().splitlines()
    for line in tail[-14:]:
        print(line)
    if out.stderr.strip():
        print(out.stderr.strip()[-800:])
    if out.returncode == 0:
        return 0
    print("FAIL: an enabled pattern in the authority is not named by the record it comes from. "
          "Rebuild with: python3 scripts/scope_build.py --records %s" % records)
    return 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Audit every programme record for a `techniques` block.

The rule the estate wants is one rule for every programme: allowed techniques per programme,
read from the page and enforced by the stage. This script is how the gap is named instead of
silently defaulted. It prints one line per programme and never writes anything.

Exit codes:
  0  every programme carries a techniques block
  6  at least one programme does not (named in the output; those programmes fail closed at
     run time, one paced request per row and nothing scanner-shaped)
"""
import argparse
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import technique_gate as gate  # noqa: E402


def audit(repo):
    rows = []
    for path in sorted(glob.glob(os.path.join(repo, "programmes", "*", "scope.json"))):
        slug = os.path.basename(os.path.dirname(path))
        try:
            scope = gate.load(path)
        except Exception as e:
            rows.append({"slug": slug, "state": "unreadable", "detail": str(e)})
            continue
        block = scope.get("techniques")
        if not isinstance(block, dict):
            rows.append({"slug": slug, "state": "missing",
                         "detail": "no techniques block: the page was not read for techniques; the stage fails closed"})
            continue
        prohibited = [p.get("id") or p.get("technique") for p in block.get("prohibited") or []]
        allowed = [a.get("id") or a.get("technique") for a in block.get("allowed") or []]
        refused_stages = [s for s, r in (block.get("stage_rules") or {}).items()
                          if isinstance(r, dict) and r.get("allowed") is False]
        rows.append({"slug": slug, "state": "present",
                     "read_on": (block.get("source") or {}).get("read_on"),
                     "allowed": allowed, "prohibited": prohibited,
                     "refused_stages": refused_stages})
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", required=True)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    rows = audit(a.repo)
    if a.json:
        print(json.dumps(rows, indent=2))
    else:
        for r in rows:
            if r["state"] == "present":
                print("%-28s present  read %s  refused stages: %s  prohibited: %s"
                      % (r["slug"], r.get("read_on"), ",".join(r["refused_stages"]) or "-",
                         ",".join(str(p) for p in r["prohibited"]) or "-"))
            else:
                print("%-28s %-9s %s" % (r["slug"], r["state"], r["detail"]))
    missing = [r["slug"] for r in rows if r["state"] != "present"]
    print("\n%d of %d programmes carry a techniques block; %d fail closed%s"
          % (len(rows) - len(missing), len(rows), len(missing),
             (": " + ", ".join(missing)) if missing else ""))
    return 6 if missing else 0


if __name__ == "__main__":
    sys.exit(main())

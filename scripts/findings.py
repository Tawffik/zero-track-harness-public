#!/usr/bin/env python3
"""Third line: findings by strength, proven, accepted, money received.

Ledger: `_shared/FINDINGS.tsv`, one row per finding a lane asserted as a true positive, appended
forward from 2026-12-15. It is a live record, so it lives in the repository rather than on a box:
the first version was at `/tmp/m/findings.tsv` and did not survive a pause.

strength vocabulary, three values, chosen once and applied to every row rather than picked per row:
  STRONG        a boundary crossed with an effect
  EXPOSURE      something reachable that crosses nothing
  UNCLASSIFIED  cannot be placed in either yet, kept as its own value rather than forced
proof_level: computed (the harness measured it) or asserted (a lane said so).
accepted and money received are not in our record: no HackerOne account is connected.

    python3 scripts/findings.py [YYYY-MM-DD] [--ledger PATH]
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

args = sys.argv[1:]
ledger = os.path.join(ROOT, "_shared", "FINDINGS.tsv")
if "--ledger" in args:
    n = args.index("--ledger")
    ledger = args[n + 1]
    del args[n:n + 2]
day = args[0] if args else None

rows = [l.rstrip("\n").split("\t") for l in open(ledger, encoding="utf-8") if l.strip()]
head, body = rows[0], rows[1:]
i = {k: n for n, k in enumerate(head)}


def line(rs):
    s = sum(1 for r in rs if r[i["strength"]].lower() == "strong")
    e = sum(1 for r in rs if r[i["strength"]].lower() == "exposure")
    u = sum(1 for r in rs if r[i["strength"]].lower() == "unclassified")
    p = sum(1 for r in rs if r[i["proof_level"]] == "computed")
    a = sum(1 for r in rs if r[i["status"]] == "accepted")
    return s, e, u, p, a, len(rs)


today = [r for r in body if r[i["date"]] == day] if day else body
for label, rs in ((("day %s" % day) if day else "all", today), ("month to date", body)):
    s, e, u, p, a, n = line(rs)
    print("%s: strong %d, exposure %d, unclassified %d, proven %d, accepted-in-ledger %d, rows %d; "
          "money NOT IN THE RECORD" % (label, s, e, u, p, a, n))

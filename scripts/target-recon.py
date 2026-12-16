#!/usr/bin/env python3
"""target-recon - a plan for a target with no recon record is red, because a hunt that started without recon is a habit.

The owner's ruling, 2026-12-09 (relayed by main at 19:04): a target with no recon file should not read as ready for a
hunt path, and the honest answer to "why did a hunt start without recon" is a gate, not a habit. `scripts/target-plan.py`
prints the readiness line inside each plan; this is the refusal behind it.

The rule is one line: a programme that holds an `ATTACK-PLAN.md` owes at least one run page in the shape the recon stage
writes, `programmes/<slug>/recon/<date>-<source>.md` - one page per source, dated, as `playbooks/recon.md` section 5 and
`_shared/RECON-OSINT.md` section 5 both write them. A page without a date does not count: the date is the only thing that
makes "new since the snapshot" answerable, which is the liveness test the playbook's own section 6 depends on.

    python3 scripts/target-recon.py --repo . --strict     # exit 1 on a programme that owes a run page and has none

Exit: 0 every programme with a plan holds a run page, 1 one does not (or a debt line names a programme that no longer
owes one), 2 nothing to judge - no programme holds a plan, which is not a pass.

**Debt, done the way `target-analysis` did it.** A programme listed in `scripts/target_recon_allow.txt` is counted as
debt and named in the output with the number of recon files it actually holds, so the gap is visible without stopping
every other lane on the day the rule was written. A line comes out when the run page lands, and this reds a line whose
programme no longer owes one, so the file cannot quietly become a place to hide a target. A parked target keeps its debt
line and is also named PARKED with its reason, because a plan nobody should reopen is not the same as one nobody has got
to yet.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile

ALLOW = os.path.join("scripts", "target_recon_allow.txt")
PLAN = os.path.join("programmes", "%s", "ATTACK-PLAN.md")
RECON_DIR = os.path.join("programmes", "%s", "recon")
PROFILE = os.path.join("_knowledge", "targets", "%s", "PROFILE.json")
RUN_PAGE = re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.md$")


def read_allow(root):
    path = os.path.join(root, ALLOW)
    allow = {}
    if not os.path.exists(path):
        return allow
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            slug, _, why = line.partition(" ")
            allow[slug.strip()] = why.strip()
    return allow


def recon_files(root, slug):
    d = os.path.join(root, RECON_DIR % slug)
    if not os.path.isdir(d):
        return 0, []
    names = sorted(n for n in os.listdir(d) if os.path.isfile(os.path.join(d, n)))
    deep = sum(len(f) for _r, _d, f in os.walk(d))
    return deep, [n for n in names if RUN_PAGE.match(n)]


def parked_reason(root, slug):
    path = os.path.join(root, PROFILE % slug)
    if not os.path.exists(path):
        return ""
    try:
        with open(path, encoding="utf-8") as fh:
            return (json.load(fh).get("parked") or {}).get("reason", "")
    except (ValueError, OSError):
        return ""


def judge(root):
    """What the tree says, with no printing, so `--prove` can run it on a seeded tree."""
    base = os.path.join(root, "programmes")
    if not os.path.isdir(base):
        return None
    allow = read_allow(root)
    owing, done, debt, red = [], [], [], []
    for slug in sorted(os.listdir(base)):
        if not os.path.isfile(os.path.join(root, PLAN % slug)):
            continue
        owing.append(slug)
        files, pages = recon_files(root, slug)
        if pages:
            done.append(slug)
        elif slug in allow:
            debt.append((slug, files, allow[slug]))
        else:
            red.append((slug, files))
    stale = sorted(set(allow) - set(owing))
    return {"owing": owing, "done": done, "debt": debt, "red": red, "stale": stale, "allow": allow}


def report(root, verdict, strict):
    for slug, files in verdict["red"]:
        print("target-recon/1  RED  %s holds a plan and no run page under programmes/%s/recon/ (<date>-<source>.md): "
              "%d file(s) there, none dated in that shape" % (slug, slug, files))
    for slug in verdict["stale"]:
        print("target-recon/1  RED  %s is listed in %s and holds no plan, so it owes nothing; drop the line rather "
              "than leaving debt nobody can pay" % (slug, ALLOW))
    status = "RED" if (verdict["red"] or verdict["stale"]) else "CLEAN"
    print("target-recon/1  %s  %d of %d programme(s) with a plan hold a run page (%d in debt)"
          % (status, len(verdict["done"]), len(verdict["owing"]), len(verdict["debt"])))
    if verdict["debt"]:
        print("target-recon/1  DEBT  %s - a run page is owed, listed in %s"
              % (", ".join("%s (%d recon file(s), 0 run page(s))" % (s, f) for s, f, _w in verdict["debt"]), ALLOW))
    for slug, _files, _why in verdict["debt"]:
        reason = parked_reason(root, slug)
        if reason:
            print("target-recon/1  PARKED  %s - %s" % (slug, reason))
    if status != "RED":
        return 0
    return 1 if strict else 0


def prove():
    """The refusals first: a gate nobody has seen refuse is a claim."""
    ok, cases = 0, []

    def check(label, want, got):
        nonlocal ok
        good = want == got
        ok += good
        cases.append(label)
        print("%s  %s" % ("PASS" if good else "FAIL", label))

    def seed(plan=True, pages=(), extra=(), allow=""):
        tmp = tempfile.mkdtemp(prefix="target-recon-prove-")
        slug = "seeded"
        if plan:
            os.makedirs(os.path.dirname(os.path.join(tmp, PLAN % slug)), exist_ok=True)
            with open(os.path.join(tmp, PLAN % slug), "w", encoding="utf-8") as fh:
                fh.write("# Attack plan\n")
        os.makedirs(os.path.join(tmp, RECON_DIR % slug), exist_ok=True)
        for name in tuple(pages) + tuple(extra):
            with open(os.path.join(tmp, RECON_DIR % slug, name), "w", encoding="utf-8") as fh:
                fh.write("run page\n")
        if allow:
            os.makedirs(os.path.join(tmp, "scripts"), exist_ok=True)
            with open(os.path.join(tmp, ALLOW), "w", encoding="utf-8") as fh:
                fh.write(allow)
        return tmp

    v = judge(seed(plan=True))
    check("a programme with a plan and no run page is red", 1, len(v["red"]))
    v = judge(seed(plan=True, pages=("2026-12-09-certspotter.md",)))
    check("a programme with a plan and one dated run page passes", (0, 1), (len(v["red"]), len(v["done"])))
    v = judge(seed(plan=True, extra=("certspotter.md", "notes.txt")))
    check("a recon file without the date does not count as a run page", 1, len(v["red"]))
    v = judge(seed(plan=True, allow="seeded  0 recon file(s), no run page\n"))
    check("a programme listed in the allow file is debt, not red", (0, 1), (len(v["red"]), len(v["debt"])))
    v = judge(seed(plan=False, allow="seeded  owes nothing\n"))
    check("an allow line whose programme holds no plan is red, so the file cannot hide a target", 1, len(v["stale"]))
    v = judge(seed(plan=False))
    check("a programme with no plan at all owes nothing", (0, 0), (len(v["owing"]), len(v["red"])))

    print("target-recon/1  prove  %d/%d cases hold" % (ok, len(cases)))
    return 0 if ok == len(cases) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(prog="target-recon")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--prove", action="store_true")
    a = ap.parse_args(argv)
    if a.prove:
        return prove()
    root = os.path.abspath(a.repo)
    verdict = judge(root)
    if verdict is None:
        print("target-recon/1  NOT MEASURABLE  there is no programmes/ in this tree")
        return 2
    if not verdict["owing"]:
        print("target-recon/1  NOT MEASURABLE  no programme in this tree holds an ATTACK-PLAN.md, so no target owes a "
              "recon run page")
        return 2
    return report(root, verdict, a.strict)


if __name__ == "__main__":
    sys.exit(main())

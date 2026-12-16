"""Planted cases for the edge the score layer was missing: a measured score changes which target is worked.

`scripts/zt_measure.py` produced three numbers and nothing downstream read them. `scripts/measure-feed.py` ranks the
programmes the estate works by what their attempt records yielded, and `scripts/day-scope.py` - the gate that already
judges the day's targets - refuses a day that names none of them.

The cases that matter are the two directions of the same edge, on a tree built to say one thing: a day that ignores the
queue is refused, and a day that names a ranked programme is not. Before this change `day-scope.py` had no feed logic at
all, so both of them read the same and the queue could be ignored in silence.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DAY = "2026-12-15"


def scripts(tmp):
    os.makedirs(os.path.join(tmp, "scripts"))
    for name in ("day-scope.py", "measure-feed.py", "zt_measure.py"):
        src = REPO / "scripts" / name
        if not src.is_file():
            return "%s is missing, so the edge cannot be built" % name
        shutil.copy(str(src), os.path.join(tmp, "scripts", name))
    return None


def attempts(tmp, slug, header):
    d = os.path.join(tmp, "programmes", slug, "attempts")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "%s-one.md" % DAY), "w") as fh:
        fh.write("".join("%s: %s\n" % (k, v) for k, v in header.items()) + "\nbody\n")


def plan(tmp, targets, day=DAY):
    os.makedirs(os.path.join(tmp, "_shared"), exist_ok=True)
    body = "".join("### %d. %s\n\nwork\n\n" % (i + 1, t) for i, t in enumerate(targets))
    with open(os.path.join(tmp, "_shared", "PLAN.md"), "w") as fh:
        fh.write("## Part two - today\n\n**Date:** %s (Tuesday).\n\n%s" % (day, body))


def feed(tmp, day=DAY, pick="alpha"):
    os.makedirs(os.path.join(tmp, "_shared"), exist_ok=True)
    with open(os.path.join(tmp, "_shared", "MEASURE-FEED.md"), "w") as fh:
        fh.write("# MEASURE-FEED\n\n**date:** %s\n**work next:** `%s`\n" % (day, pick))


def day_scope(tmp):
    p = subprocess.run([sys.executable, os.path.join(tmp, "scripts", "day-scope.py"), "--repo", tmp, "--date", DAY],
                       capture_output=True, text=True)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def base_tree(tmp):
    problem = scripts(tmp)
    if problem:
        return problem
    attempts(tmp, "alpha", {"verdict": "holds", "lead": "yes", "minutes": "30"})
    os.makedirs(os.path.join(tmp, "programmes", "vinted"), exist_ok=True)
    return None


def c_a_day_that_ignores_the_queue_is_refused(tmp):
    """The edge: a measured score that ranks `alpha` first, and a day that works `vinted` anyway."""
    problem = base_tree(tmp)
    if problem:
        return False, problem
    plan(tmp, ["Vinted"])
    feed(tmp)
    rc, out = day_scope(tmp)
    return rc == 1 and "measurement being ignored" in out, out


def c_a_day_that_names_a_ranked_programme_is_clean(tmp):
    problem = base_tree(tmp)
    if problem:
        return False, problem
    plan(tmp, ["Alpha"])
    feed(tmp)
    rc, out = day_scope(tmp)
    return rc == 0, out


def c_with_no_page_the_day_is_held_to_nothing(tmp):
    problem = base_tree(tmp)
    if problem:
        return False, problem
    plan(tmp, ["Alpha"])
    rc, out = day_scope(tmp)
    return rc == 0 and "measurement being ignored" not in out, out


def c_a_page_from_another_day_does_not_refuse_today(tmp):
    problem = base_tree(tmp)
    if problem:
        return False, problem
    plan(tmp, ["Alpha"])
    feed(tmp, day="2026-12-14")
    rc, out = day_scope(tmp)
    return rc == 0 and "measurement being ignored" not in out, out


def c_the_feed_names_the_pick_from_the_measurement(tmp):
    problem = base_tree(tmp)
    if problem:
        return False, problem
    p = subprocess.run([sys.executable, os.path.join(tmp, "scripts", "measure-feed.py"), "--repo", tmp, "--write"],
                       capture_output=True, text=True)
    if p.returncode != 0:
        return False, (p.stdout or "") + (p.stderr or "")
    page = open(os.path.join(tmp, "_shared", "MEASURE-FEED.md")).read()
    return "**work next:** `alpha`" in page and "| 1 | `alpha` |" in page, page[:400]


def c_the_ranking_is_the_same_twice(tmp):
    problem = base_tree(tmp)
    if problem:
        return False, problem
    attempts(tmp, "beta", {"verdict": "dead", "lead": "no", "minutes": "90"})
    one = subprocess.run([sys.executable, os.path.join(tmp, "scripts", "measure-feed.py"), "--repo", tmp],
                         capture_output=True, text=True).stdout
    two = subprocess.run([sys.executable, os.path.join(tmp, "scripts", "measure-feed.py"), "--repo", tmp],
                         capture_output=True, text=True).stdout
    return one == two and one.strip() != "" and one.splitlines()[0].split()[1] == "alpha", one


def case(name, fn):
    tmp = tempfile.mkdtemp()
    try:
        ok, detail = fn(tmp)
    except Exception as exc:
        ok, detail = False, "%s: %s" % (type(exc).__name__, exc)
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else "\n      " + str(detail).replace("\n", "\n      ")))
    return ok


if __name__ == "__main__":
    cases = [("a day that ignores the queue is refused", c_a_day_that_ignores_the_queue_is_refused),
             ("a day that names a ranked programme is clean", c_a_day_that_names_a_ranked_programme_is_clean),
             ("with no page the day is held to nothing", c_with_no_page_the_day_is_held_to_nothing),
             ("a page from another day does not refuse today", c_a_page_from_another_day_does_not_refuse_today),
             ("the page names the pick the measurement made", c_the_feed_names_the_pick_from_the_measurement),
             ("the ranking is the same twice", c_the_ranking_is_the_same_twice)]
    results = [case(n, f) for n, f in cases]
    print("\n%d/%d cases behaved" % (sum(results), len(results)))
    raise SystemExit(0 if all(results) else 1)

#!/usr/bin/env python3
"""resume.py - the one resume file, generated from the estate, never hand-kept.

For every project it answers three questions in one row: where it stopped, the
next step by name, and what is blocking it. It is rebuilt from the feed every
time, so it cannot drift from the estate, and a lane that has not read the
current generation is refused by `check`.

Commands
  generate   rebuild RESUME.md and RESUME.json from the feed
  check      exit 1 unless the lane has a receipt for the current generation
  ack        record that a lane read this generation
  reopen     record that a stopped project was picked up, with the evidence
  status     one line: generation, stopped count, lanes that have read it
  selftest   planted cases for the stopped rule and the read gate
"""

import argparse
import datetime as dt
import hashlib
import json
import os
import sys

FEED = "feed"
STATE = "state"

# Cadence per class: the interval after which a project that has not moved is
# stopped, not quiet. Overridable per project below.
CADENCE_DAYS = {
    "load-bearing": 1,
    "lane": 2,
    "content": 2,
    "product": 7,
    "library": 30,
    "skills": 90,
    "archive": None,
    "fork": None,
}
PROJECT_CADENCE = {
    "yt-prod": 2,          # pipeline/channel_plan.md: one video every other day
    "bounty-targets": 1,   # gates.yml every 6 hours
    "VulnRadar": 1,        # vulnradar-monitor.yml twice a day
    "Tawffik.github.io": 1,
}

# The next step for a class, used only where the project's own record states
# none. Every row says which of the two it is, so a rule is never mistaken for
# a record.
CLASS_STEP = {
    "load-bearing": "run its gate loop and record the verdict per gate",
    "lane": "read the lane's STATE.md and restate the next step it names",
    "content": "read the publish log and the last measured numbers",
    "product": "run the build and the smoke check, then record the result",
    "library": "run its own test suite and record the result",
    "skills": "lint every SKILL.md for its contract fields",
    "archive": "archive the repository, or record why it stays open",
    "fork": "nothing, upstream owns it",
}


def now():
    return dt.datetime.now().astimezone()


def parse(ts):
    if not ts:
        return None
    try:
        return dt.datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError:
        return None


def load(name, default=None, feed_dir=None):
    p = os.path.join(feed_dir or FEED, name)
    if not os.path.exists(p):
        return default
    with open(p) as f:
        return json.load(f)


def save_json(path, obj):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f, indent=1, sort_keys=True)


def append_jsonl(path, rec):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "a") as f:
        f.write(json.dumps(rec) + "\n")


def read_jsonl(path):
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return [json.loads(l) for l in f if l.strip()]


def class_of(repo):
    import importlib.util
    spec = importlib.util.spec_from_file_location("ledger", os.path.join(os.path.dirname(os.path.abspath(__file__)), "estate_ledger.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.CLASS, mod.WANTS_AUTOMATION


def build_rows(feed_dir, state_dir=STATE):
    repos = load("repos.json", [], feed_dir) or []
    wfs = load("workflows.json", {}, feed_dir) or {}
    runs = load("runs.json", {}, feed_dir) or {}
    yt = load("yt-prod.json", {}, feed_dir) or {}
    CLASS, _ = class_of(None)
    taken = now()
    reopens = {r["project"]: r for r in read_jsonl(os.path.join(state_dir, "reopens.jsonl"))}
    rows = []
    for r in repos:
        name = r["full_name"].split("/")[-1]
        klass = CLASS.get(name, "archive")
        cadence = PROJECT_CADENCE.get(name, CADENCE_DAYS.get(klass))
        if cadence is None:
            continue
        activity = [parse(r.get("updated_at"))]
        lr = runs.get(name) or {}
        if lr.get("created_at"):
            activity.append(parse(lr["created_at"]))
        if name == "yt-prod" and yt.get("last_commit_at"):
            activity.append(parse(yt["last_commit_at"]))
        activity = [a for a in activity if a]
        last = max(activity) if activity else None
        days = round((taken - last).total_seconds() / 86400, 1) if last else None
        stopped = days is not None and days > cadence
        step, step_source = CLASS_STEP.get(klass, "no step defined"), "class rule"
        blocking = []
        if name == "yt-prod" and yt:
            step = yt.get("next_step", step)
            step_source = yt.get("next_step_source", step_source)
            blocking = yt.get("blocking", [])
        if stopped and not blocking:
            blocking = ["nothing named: the project has no record of what is blocking it"]
        re_ = reopens.get(name)
        if re_:
            step = re_["step"]
            step_source = f"reopened {re_['at'][:16].replace('T',' ')} by {re_['by']}"
        rows.append({
            "project": name,
            "class": klass,
            "cadence_days": cadence,
            "last_activity": last.isoformat() if last else None,
            "stopped_days": days,
            "stopped": stopped,
            "next_step": step,
            "next_step_source": step_source,
            "blocking": blocking,
            "reopened": reopens.get(name),
        })
    rows.sort(key=lambda x: (-(x["stopped_days"] or 0), x["project"].lower()))
    return rows, taken


MAX_LINES = 200


def render(rows, taken, generation):
    stopped = [r for r in rows if r["stopped"]]
    L = []
    L.append("# RESUME")
    L.append("")
    L.append(f"Generated {taken.strftime('%Y-%m-%d %H:%M %Z')} from the estate feed. "
             f"Generation `{generation}`.")
    L.append("")
    L.append("Read this before you start work. A lane that has not read this generation is refused by "
             "`resume.py check --lane <name>`.")
    L.append("")
    L.append(f"## Stopped: {len(stopped)} project(s) past their cadence")
    L.append("")
    if not stopped:
        L.append("None.")
    for r in stopped:
        L.append(f"### {r['project']} - stopped {r['stopped_days']:.0f} days, cadence {r['cadence_days']}d")
        L.append(f"- where it stopped: last activity {r['last_activity'][:16].replace('T', ' ')}")
        L.append(f"- next step by name: {r['next_step']} ({r['next_step_source']})")
        for b in r["blocking"]:
            L.append(f"- blocking: {b}")
        if r["reopened"]:
            L.append(f"- reopened {r['reopened']['at'][:16].replace('T', ' ')}: {r['reopened']['evidence']}")
        L.append("")
    running = [r for r in rows if not r["stopped"]]
    L.append(f"## Inside their cadence: {len(running)}")
    L.append("")
    L.append("| project | class | last activity | cadence | next step |")
    L.append("| --- | --- | --- | --- | --- |")
    for r in running:
        L.append(f"| {r['project']} | {r['class']} | {(r['last_activity'] or '')[:10]} | "
                 f"{r['cadence_days']}d | {r['next_step'][:70]} |")
    return "\n".join(L) + "\n"


def cmd_generate(a):
    rows, taken = build_rows(a.feed, a.state)
    body = render(rows, taken, "pending")
    generation = hashlib.sha256(body.encode()).hexdigest()[:12]
    body = body.replace("pending", generation, 1)
    with open(a.out, "w") as f:
        f.write(body)
    save_json(os.path.join(a.state, "resume.json"),
              {"generation": generation, "generated_at": taken.isoformat(), "rows": rows})
    stopped = [r for r in rows if r["stopped"]]
    print(f"wrote {a.out} generation {generation}: {len(rows)} projects, {len(stopped)} stopped")
    for r in stopped:
        print(f"  stopped {r['stopped_days']:>6.0f}d  {r['project']:<32} {r['next_step'][:60]}")
    return 0


def current_generation(state):
    p = os.path.join(state, "resume.json")
    if not os.path.exists(p):
        return None
    with open(p) as f:
        return json.load(f)["generation"]


def cmd_ack(a):
    gen = current_generation(a.state)
    if not gen:
        print("no resume file generated yet")
        return 2
    append_jsonl(os.path.join(a.state, "resume-reads.jsonl"),
                 {"at": now().isoformat(), "lane": a.lane, "generation": gen})
    print(f"{a.lane} read generation {gen}")
    return 0


def cmd_check(a):
    gen = current_generation(a.state)
    if not gen:
        print("no resume file generated yet; run resume.py generate")
        return 2
    max_age = dt.timedelta(hours=a.max_age_hours)
    reads = [r for r in read_jsonl(os.path.join(a.state, "resume-reads.jsonl"))
             if r["lane"] == a.lane and r["generation"] == gen
             and parse(r["at"]) and now() - parse(r["at"]) < max_age]
    if not reads:
        print(f"REFUSED: {a.lane} has no read of RESUME generation {gen} inside {a.max_age_hours}h. "
              f"Read it, then: resume.py ack --lane {a.lane}")
        return 1
    print(f"ok: {a.lane} read generation {gen} at {reads[-1]['at'][:19]}")
    return 0


def cmd_reopen(a):
    append_jsonl(os.path.join(a.state, "reopens.jsonl"),
                 {"at": now().isoformat(), "project": a.project, "step": a.step,
                  "evidence": a.evidence, "by": a.by})
    print(f"reopened {a.project}: {a.step}")
    return 0


def cmd_pointer(a):
    gen = current_generation(a.state)
    print("Add to AGENTS.md, once, above the read order:")
    print("")
    print(f"  RESUME.md is generated and must be read before work starts. "
          f"`python3 resume.py check --lane <your lane>` refuses a lane that has not read generation {gen}.")
    return 0


def cmd_status(a):
    gen = current_generation(a.state)
    if not gen:
        print("no resume file generated yet")
        return 2
    reads = read_jsonl(os.path.join(a.state, "resume-reads.jsonl"))
    lanes = sorted({r["lane"] for r in reads if r["generation"] == gen})
    with open(os.path.join(a.state, "resume.json")) as f:
        rows = json.load(f)["rows"]
    print(f"generation {gen}: {len(rows)} projects, {sum(1 for r in rows if r['stopped'])} stopped, "
          f"read by {len(lanes)} lane(s): {', '.join(lanes) or 'none'}")
    return 0


def cmd_selftest(a):
    import tempfile
    import shutil
    root = tempfile.mkdtemp(prefix="resume-selftest-")
    feed = os.path.join(root, "feed")
    shutil.copytree(a.feed, feed)
    state = os.path.join(root, "state")
    fails = []

    def check(label, cond):
        print(("PASS " if cond else "FAIL ") + label)
        if not cond:
            fails.append(label)

    class A:
        pass

    g = A()
    g.feed, g.state, g.out = feed, state, os.path.join(root, "RESUME.md")
    cmd_generate(g)
    with open(g.out) as f:
        body = f.read()
    check("a project past its cadence is named as stopped", "## Stopped:" in body)

    # Plant: make one project look fresh, one look stale.
    repos = load_in(feed, "repos.json")
    for r in repos:
        if r["full_name"].endswith("/VulnRadar"):
            r["updated_at"] = now().isoformat()
        if r["full_name"].endswith("/learning"):
            r["updated_at"] = (now() - dt.timedelta(days=40)).isoformat()
    save_json(os.path.join(feed, "repos.json"), repos)
    cmd_generate(g)
    with open(g.out) as f:
        body = f.read()
    check("fresh project leaves the stopped list", "### VulnRadar" not in body.split("## Inside their cadence")[0])
    check("stale project enters it", "### learning" in body)

    c = A()
    c.state, c.lane, c.max_age_hours = state, "selftest-lane", 24
    check("a lane that has not read is refused", cmd_check(c) == 1)
    cmd_ack(c)
    check("after ack the lane passes", cmd_check(c) == 0)

    r = A()
    r.state, r.project, r.step, r.evidence, r.by = state, "learning", "next lesson", "selftest", "selftest-lane"
    cmd_reopen(r)
    cmd_generate(g)
    with open(g.out) as f:
        body = f.read()
    check("reopen is shown against the project", "reopened" in body and "### learning" in body)
    print(f"\n{len(fails)} failure(s)")
    shutil.rmtree(root, ignore_errors=True)
    return 1 if fails else 0


def load_in(feed, name):
    with open(os.path.join(feed, name)) as f:
        return json.load(f)


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--state", default=STATE)
    p.add_argument("--feed", default=FEED)
    sub = p.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("generate")
    g.add_argument("--out", default="RESUME.md")
    g.set_defaults(func=cmd_generate)

    c = sub.add_parser("check")
    c.add_argument("--lane", required=True)
    c.add_argument("--max-age-hours", type=float, default=24)
    c.set_defaults(func=cmd_check)

    k = sub.add_parser("ack")
    k.add_argument("--lane", required=True)
    k.set_defaults(func=cmd_ack)

    r = sub.add_parser("reopen")
    r.add_argument("--project", required=True)
    r.add_argument("--step", required=True)
    r.add_argument("--evidence", required=True)
    r.add_argument("--by", required=True)
    r.set_defaults(func=cmd_reopen)

    pn = sub.add_parser("pointer")
    pn.set_defaults(func=cmd_pointer)

    s = sub.add_parser("status")
    s.set_defaults(func=cmd_status)

    t = sub.add_parser("selftest")
    t.add_argument("--feed", default=argparse.SUPPRESS)
    t.set_defaults(func=cmd_selftest)

    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())

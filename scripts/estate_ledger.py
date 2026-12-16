#!/usr/bin/env python3
"""estate_ledger.py - measure what the estate's automation actually does.

The rule this tool implements: a check that never produces a change is a log,
not automation. Every run records what it changed (a delta), and a flag that
keeps firing without a decision is escalated once and then stops repeating.

Commands
  snapshot   build a dated snapshot from the feed and diff it against the last one
  report     print the digest (markdown or json) from the newest snapshot
  record     append one automation run record (project, automation, exit, delta)
  decide     record a decision against a flag so the next run changes
  selftest   planted-regression test of the whole loop

Feed (all produced from the estate's own GitHub connection, never from memory)
  feed/repos.json      list-repos: full_name, private, language, updated_at, description
  feed/workflows.json  per repo: workflow file names under .github/workflows
  feed/roots.json      per repo: root entries (README.md, STATE.md, package.json, ...)
  feed/cron.json       per repo: the on:/schedule lines of the workflow that matters
  feed/runs.json       per repo: last observed workflow run (status, conclusion, at)

State
  state/snapshots/<ts>.json   one per snapshot
  state/flags.json            every flag ever raised, with first/last seen and count
  state/decisions.json        owner decisions that change what the next run does
  state/ledger.jsonl          one line per automation run
"""

import argparse
import datetime as dt
import json
import os
import shutil
import sys
import tempfile

# Class per repo. Source: bounty-targets/ESTATE-REGISTER.md (2026-12-07, built
# from the GitHub API) plus tonight's probes of .github/workflows and root
# listings on 2026-12-09. A repo not listed here is classified by the fallback
# rules in classify(), which say which rule fired.
CLASS = {
    # something reads these and acts on them
    "bounty-targets": "load-bearing",
    "radar-data": "load-bearing",
    "VulnRadar": "load-bearing",
    "security-research-agent": "load-bearing",
    "hunt-method-layer": "load-bearing",
    # a lane works in them
    "superdrug-bounty": "lane",
    "mattermost-bounty": "lane",
    "learning": "lane",
    "zero-track-harness": "lane",
    "project-brain": "lane",
    "BugBountyCI": "lane",
    "BugBountyCI-old": "archive",
    "bounty-research": "lane",
    "security-research": "lane",
    # a thing with a user, a deploy or a page
    "pola-furniture-os": "product",
    "pola-furniture-app": "product",
    "furniture-commerce-os": "product",
    "control-panel": "product",
    "dashboard-control-panel": "product",
    "asas-bot": "product",
    "cyberos-download": "product",
    "My-app-": "product",
    "blog": "product",
    "Tawffik.github.io": "product",
    "zero-track-sec": "product",
    "wp-care": "product",
    "knowledge-platform": "product",
    "money-plan": "product",
    "money-rank": "product",
    "security-offer": "product",
    "chathub-minimal": "product",
    "globalhackmap": "product",
    "register": "product",
    # content production
    "yt-prod": "content",
    "security-youtube-channel-plan": "content",
    "writing-rollout": "content",
    # a reusable tool or library
    "toolstack": "library",
    "security-stack": "library",
    "evidence-bench": "library",
    "predeploy-security-checks": "library",
    "llm-security-guard": "library",
    "security-research-agent-lite": "library",
    "agent-reference": "library",
    "agent-lab": "library",
    "ai-agent-security-study": "library",
    "fuzz-lab": "library",
    "security-samples": "library",
    "ds-lifecycle-2026": "library",
    "exposure-intelligence": "library",
    "web-api-pentest-portfolio": "product",
    "freelance-kit": "product",
    "asas-backups": "archive",
    # agent skills, exported or written
    "bb-universal-hunting-methodology": "skills",
    "bb-report-template": "skills",
    "bb-ssrf-hunting": "skills",
    "bb-scan-playbook": "skills",
    "bb-recon-exposure": "skills",
    "bb-info-disclosure": "skills",
    "bb-chatbot-support-hunting": "skills",
    "bug-bounty-tips-skills": "skills",
    "bug-bounty-tips-playbook": "skills",
    # nothing reads these
    "targets-recon-results": "archive",
    "bug-hunter-targets": "archive",
    "notion-backup": "archive",
    "data-for-agent-training-and-improvement": "archive",
    "dorking-results-": "archive",
    "work-log": "archive",
    "bounty-work": "archive",
    "notes-vault-7f3a": "archive",
    "notes-sandbox-7f3a": "archive",
    "klaw-cross-tenant-poc-2026-12-09": "archive",
    "owner-words": "archive",
    "Tawffik": "archive",
    # forks and upstream copies
    "VulnClaw": "fork",
    "ARTEX": "fork",
    "plamen": "fork",
    "Agentic-Bug-Hunter": "fork",
    "Agentic-Bug-Hunter-claim-grounding": "fork",
}

# Classes where a check that runs on its own is worth something. Archive, skills
# and fork carry no reader, so "no automation" is the correct state for them and
# raising a flag there would be noise.
WANTS_AUTOMATION = ("load-bearing", "lane", "product", "content", "library")

IDLE_DAYS = 14
DEAD_AFTER_RUNS = 3


def now():
    return dt.datetime.now().astimezone()


def parse_ts(s):
    if not s:
        return None
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def classify(repo, workflows):
    if repo in CLASS:
        return CLASS[repo], "class table"
    if repo.startswith("bb-"):
        return "skills", "name starts bb-"
    if workflows:
        return "library", "has workflows, no class row"
    return "archive", "no class row, no workflows"


def load_json(path, default):
    if not os.path.exists(path):
        return default
    with open(path) as f:
        return json.load(f)


def save_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=1, sort_keys=True)
    os.replace(tmp, path)


def build_projects(feed_dir):
    repos = load_json(os.path.join(feed_dir, "repos.json"), [])
    wfs = load_json(os.path.join(feed_dir, "workflows.json"), {})
    roots = load_json(os.path.join(feed_dir, "roots.json"), {})
    cron = load_json(os.path.join(feed_dir, "cron.json"), {})
    runs = load_json(os.path.join(feed_dir, "runs.json"), {})
    taken = now()
    projects = []
    for r in repos:
        name = r["full_name"].split("/")[-1]
        wf = sorted(wfs.get(name) or wfs.get(r["full_name"]) or [])
        klass, why = classify(name, wf)
        upd = parse_ts(r.get("updated_at"))
        idle = round((taken - upd).total_seconds() / 86400, 1) if upd else None
        cron_lines = cron.get(name) or cron.get(r["full_name"]) or []
        has_schedule = any("cron" in l for l in cron_lines)
        projects.append({
            "repo": name,
            "full_name": r["full_name"],
            "private": r.get("private"),
            "language": r.get("language"),
            "description": r.get("description") or "",
            "updated_at": r.get("updated_at"),
            "idle_days": idle,
            "workflows": wf,
            "has_schedule": has_schedule,
            "class": klass,
            "class_source": why,
            "root": roots.get(name) or roots.get(r["full_name"]) or [],
            "last_run": runs.get(name) or runs.get(r["full_name"]),
        })
    projects.sort(key=lambda p: p["repo"].lower())
    return projects, taken


def previous_snapshot(state_dir):
    d = os.path.join(state_dir, "snapshots")
    if not os.path.isdir(d):
        return None
    files = sorted(f for f in os.listdir(d) if f.endswith(".json"))
    if not files:
        return None
    with open(os.path.join(d, files[-1])) as f:
        return json.load(f)


def diff(prev, projects):
    if not prev:
        return {"first_snapshot": True, "new": [], "gone": [], "workflow_changed": [],
                "newly_idle": [], "recovered": []}
    old = {p["repo"]: p for p in prev["projects"]}
    new = {p["repo"]: p for p in projects}
    out = {"first_snapshot": False, "new": [], "gone": [], "workflow_changed": [],
           "newly_idle": [], "recovered": []}
    for name, p in new.items():
        if name not in old:
            out["new"].append(name)
            continue
        o = old[name]
        if sorted(o.get("workflows", [])) != sorted(p.get("workflows", [])):
            out["workflow_changed"].append({
                "repo": name,
                "removed": sorted(set(o.get("workflows", [])) - set(p.get("workflows", []))),
                "added": sorted(set(p.get("workflows", [])) - set(o.get("workflows", []))),
            })
        if (p.get("idle_days") or 0) > IDLE_DAYS and (o.get("idle_days") or 0) <= IDLE_DAYS:
            out["newly_idle"].append(name)
        if (p.get("idle_days") or 0) <= IDLE_DAYS and (o.get("idle_days") or 0) > IDLE_DAYS:
            out["recovered"].append(name)
    for name in old:
        if name not in new:
            out["gone"].append(name)
    return out


def raise_flags(projects, changes, flags, decisions, taken):
    """Add or refresh flags. Returns the list of flag ids seen this run."""
    seen = []

    def touch(fid, kind, repo, detail):
        f = flags.get(fid) or {"id": fid, "kind": kind, "repo": repo, "first_seen": taken.isoformat(),
                               "seen": 0}
        f["last_seen"] = taken.isoformat()
        f["seen"] = int(f.get("seen", 0)) + 1
        f["detail"] = detail
        dec = decisions.get(fid)
        if dec and dec.get("action") == "acknowledge":
            until = dec.get("until")
            if not until or parse_ts(until) > taken:
                f["status"] = "carried"
            else:
                f["status"] = "acknowledgement expired"
        elif dec and dec.get("action") == "close":
            f["status"] = "closed"
        elif f["seen"] >= 3:
            f["status"] = "needs decision"
        else:
            f["status"] = "open"
        flags[fid] = f
        seen.append(fid)

    for p in projects:
        if p["class"] not in WANTS_AUTOMATION:
            continue
        name = p["repo"]
        if not p["workflows"]:
            touch(f"no-check:{name}", "no-check", name,
                  f"{p['class']} project with no workflow; nothing runs unless a person runs it")
        elif not p["has_schedule"]:
            touch(f"push-only:{name}", "push-only", name,
                  f"{p['class']} project: {len(p['workflows'])} workflow(s), none on a schedule")
        if (p["idle_days"] or 0) > IDLE_DAYS:
            touch(f"idle:{name}", "idle", name,
                  f"{p['idle_days']:.0f} days since the last push")
        lr = p.get("last_run") or {}
        if lr.get("conclusion") == "failure":
            touch(f"ci-red:{name}", "ci-red", name,
                  f"last run of {lr.get('name','?')} concluded failure at {lr.get('created_at')}")

    for name in changes.get("new", []):
        touch(f"new-repo:{name}", "new-repo", name, "repo appeared since the last snapshot")
    for c in changes.get("workflow_changed", []):
        if c["removed"]:
            touch(f"workflow-removed:{c['repo']}", "workflow-removed", c["repo"],
                  "removed " + ", ".join(c["removed"]))
    return seen


def load_ledger(state_dir):
    path = os.path.join(state_dir, "ledger.jsonl")
    if not os.path.exists(path):
        return []
    out = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def dead_automations(ledger):
    """Only producing automations can be dead. A verifying check (tests, a link
    check) is healthy at zero findings, so it is judged on whether it ran, not
    on whether it changed anything."""
    by = {}
    for rec in ledger:
        if rec.get("kind", "produce") != "produce":
            continue
        by.setdefault((rec["project"], rec["automation"]), []).append(rec)
    dead = []
    for (proj, auto), recs in by.items():
        recs = recs[-DEAD_AFTER_RUNS:]
        if len(recs) >= DEAD_AFTER_RUNS and all(int(r.get("delta", 0)) == 0 for r in recs):
            dead.append({"project": proj, "automation": auto, "runs": len(recs),
                         "last": recs[-1]["at"]})
    return sorted(dead, key=lambda d: d["project"].lower())


def cmd_snapshot(args):
    projects, taken = build_projects(args.feed)
    prev = previous_snapshot(args.state)
    changes = diff(prev, projects)
    flags = load_json(os.path.join(args.state, "flags.json"), {})
    decisions = load_json(os.path.join(args.state, "decisions.json"), {})
    seen = raise_flags(projects, changes, flags, decisions, taken)
    save_json(os.path.join(args.state, "flags.json"), flags)
    stamp = taken.strftime("%Y%m%dT%H%M%S")
    snap = {"taken_at": taken.isoformat(), "projects": projects, "changes": changes, "flags_seen": seen}
    save_json(os.path.join(args.state, "snapshots", stamp + ".json"), snap)
    counts = {}
    for p in projects:
        counts[p["class"]] = counts.get(p["class"], 0) + 1
    print(f"snapshot {stamp}: {len(projects)} projects, {len(seen)} flags raised or refreshed")
    print("classes: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    return 0


def newest_snapshot(state_dir):
    d = os.path.join(state_dir, "snapshots")
    files = sorted(f for f in os.listdir(d) if f.endswith(".json"))
    with open(os.path.join(d, files[-1])) as f:
        return json.load(f)


def render(snap, flags, decisions, ledger, as_json=False):
    projects = snap["projects"]
    changes = snap.get("changes", {})
    counts = {}
    for p in projects:
        counts[p["class"]] = counts.get(p["class"], 0) + 1
    wants = [p for p in projects if p["class"] in WANTS_AUTOMATION]
    covered = [p for p in wants if p["workflows"]]
    scheduled = [p for p in wants if p["has_schedule"]]
    open_flags = [f for f in flags.values() if f.get("status") == "open"]
    need = [f for f in flags.values() if f.get("status") == "needs decision"]
    carried = [f for f in flags.values() if f.get("status") == "carried"]
    expired = [f for f in flags.values() if f.get("status") == "acknowledgement expired"]
    dead = dead_automations(ledger)
    if as_json:
        return json.dumps({
            "taken_at": snap["taken_at"],
            "counts": counts,
            "projects_that_want_automation": len(wants),
            "with_a_workflow": len(covered),
            "with_a_schedule": len(scheduled),
            "open_flags": len(open_flags),
            "needs_decision": len(need),
            "carried": len(carried),
            "expired_acknowledgements": len(expired),
            "dead_automations": dead,
            "changes": changes,
            "flags": {k: v for k, v in flags.items() if v.get("status") != "closed"},
        }, indent=1)

    L = []
    L.append(f"# Estate automation ledger, {snap['taken_at'][:16].replace('T', ' ')}")
    L.append("")
    L.append(f"{len(projects)} projects. {len(wants)} of them are projects that could carry a check; "
             f"{len(covered)} have a workflow, {len(scheduled)} have a schedule.")
    L.append("")
    L.append("| class | projects | with a workflow | on a schedule |")
    L.append("| --- | --- | --- | --- |")
    for klass in WANTS_AUTOMATION + ("archive", "skills", "fork"):
        ps = [p for p in projects if p["class"] == klass]
        if not ps:
            continue
        L.append(f"| {klass} | {len(ps)} | {len([p for p in ps if p['workflows']])} | "
                 f"{len([p for p in ps if p['has_schedule']])} |")
    L.append("")
    L.append("## What changed since the last snapshot")
    if changes.get("first_snapshot"):
        L.append("First snapshot, so there is nothing to diff against yet.")
    else:
        rows = 0
        for name in changes.get("new", []):
            L.append(f"- new repo: {name}")
            rows += 1
        for c in changes.get("workflow_changed", []):
            bits = []
            if c["removed"]:
                bits.append("removed " + ", ".join(c["removed"]))
            if c["added"]:
                bits.append("added " + ", ".join(c["added"]))
            L.append(f"- {c['repo']}: " + "; ".join(bits))
            rows += 1
        for name in changes.get("newly_idle", []):
            L.append(f"- went idle past {IDLE_DAYS} days: {name}")
            rows += 1
        for name in changes.get("recovered", []):
            L.append(f"- active again: {name}")
            rows += 1
        for name in changes.get("gone", []):
            L.append(f"- gone: {name}")
            rows += 1
        if not rows:
            L.append("Nothing moved.")
    L.append("")
    L.append("## Needs a decision")
    if not need:
        L.append("None.")
    for f in sorted(need, key=lambda x: x["id"]):
        L.append(f"- `{f['id']}` (raised {f['seen']}x, first {f['first_seen'][:10]}): {f['detail']}")
    L.append("")
    L.append("## Open, first or second time")
    if not open_flags:
        L.append("None.")
    for f in sorted(open_flags, key=lambda x: x["id"]):
        L.append(f"- `{f['id']}`: {f['detail']}")
    if expired:
        L.append("")
        L.append("## Acknowledgements that have expired")
        for f in sorted(expired, key=lambda x: x["id"]):
            L.append(f"- `{f['id']}`: {f['detail']}")
    if carried:
        L.append("")
        L.append(f"{len(carried)} flag(s) carried under an owner decision, not repeated here.")
    L.append("")
    L.append("## Automation that ran and changed nothing")
    if not dead:
        L.append(f"None with {DEAD_AFTER_RUNS} or more recorded runs at zero delta.")
    for d in dead:
        L.append(f"- {d['project']} / {d['automation']}: {d['runs']} runs, nothing changed "
                 f"(last {d['last'][:16]})")
    return "\n".join(L)


def cmd_report(args):
    snap = newest_snapshot(args.state)
    flags = load_json(os.path.join(args.state, "flags.json"), {})
    decisions = load_json(os.path.join(args.state, "decisions.json"), {})
    ledger = load_ledger(args.state)
    print(render(snap, flags, decisions, ledger, as_json=args.json))
    return 0


def cmd_record(args):
    rec = {"at": now().isoformat(), "project": args.project, "automation": args.automation,
           "exit": args.exit, "delta": args.delta, "kind": args.kind, "note": args.note or ""}
    os.makedirs(args.state, exist_ok=True)
    with open(os.path.join(args.state, "ledger.jsonl"), "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps(rec))
    return 0


def cmd_decide(args):
    path = os.path.join(args.state, "decisions.json")
    decisions = load_json(path, {})
    decisions[args.flag] = {"action": args.action, "until": args.until,
                            "reason": args.reason, "at": now().isoformat()}
    save_json(path, decisions)
    print(json.dumps(decisions[args.flag]))
    return 0


def cmd_selftest(args):
    """Planted regression: the loop must catch what was planted, and the
    decision must change the next run."""
    root = tempfile.mkdtemp(prefix="ledger-selftest-")
    feed = os.path.join(root, "feed")
    shutil.copytree(args.feed, feed)
    state = os.path.join(root, "state")
    fails = []

    def check(label, cond):
        print(("PASS " if cond else "FAIL ") + label)
        if not cond:
            fails.append(label)

    class A:
        pass

    a = A()
    a.feed, a.state, a.json = feed, state, True
    cmd_snapshot(a)
    snap = newest_snapshot(state)
    check("first snapshot is marked first", snap["changes"].get("first_snapshot") is True)

    # Plant three regressions: a workflow removed, a repo gone idle, a new repo.
    wfs = load_json(os.path.join(feed, "workflows.json"), {})
    # The feed's keying is not fixed: the collector writes bare repo names and an
    # older probe wrote owner/repo, and both have been in this lane's hands. Find
    # whichever key the feed actually uses instead of assuming one.
    key = next((k for k in wfs if k.split("/")[-1] == "VulnRadar"), "VulnRadar")
    saved = list(wfs.get(key, []))
    wfs[key] = []
    save_json(os.path.join(feed, "workflows.json"), wfs)
    repos = load_json(os.path.join(feed, "repos.json"), [])
    for r in repos:
        if r["full_name"].endswith("/VulnRadar"):
            r["updated_at"] = (now() - dt.timedelta(days=40)).isoformat()
    repos.append({"full_name": "Tawffik/planted-repo", "private": True, "language": "Python",
                  "updated_at": now().isoformat(), "description": "planted by selftest"})
    save_json(os.path.join(feed, "repos.json"), repos)
    cmd_snapshot(a)
    flags = load_json(os.path.join(state, "flags.json"), {})
    check("removed workflow raised", "workflow-removed:VulnRadar" in flags)
    check("new repo raised", "new-repo:planted-repo" in flags)
    check("idle crossing raised", "idle:VulnRadar" in flags)
    check("lost schedule raised as no-check",
          flags.get("no-check:VulnRadar", {}).get("kind") == "no-check")

    # A decision must move the flag out of the open list.
    b = A()
    b.state, b.flag, b.action, b.until = state, "no-check:VulnRadar", "acknowledge", "2999-01-01T00:00:00+00:00"
    b.reason = "selftest"
    cmd_decide(b)
    cmd_snapshot(a)
    flags = load_json(os.path.join(state, "flags.json"), {})
    check("acknowledged flag is carried",
          flags.get("no-check:VulnRadar", {}).get("status") == "carried")

    # An undecided flag seen three times must escalate once.
    cmd_snapshot(a)
    flags = load_json(os.path.join(state, "flags.json"), {})
    check("repeated flag escalates", flags.get("idle:VulnRadar", {}).get("status") == "needs decision")
    snap = newest_snapshot(state)
    text = render(snap, flags, {}, [], as_json=False)
    check("escalated flag is in the decision section", "idle:VulnRadar" in text.split("## Needs a decision")[1].split("##")[0])

    # Dead automation: three runs at zero delta must surface.
    c = A()
    c.state, c.project, c.automation, c.exit, c.delta, c.note = state, "VulnRadar", "monitor", 0, 0, "selftest"
    c.kind = "produce"
    for _ in range(3):
        cmd_record(c)
    text = render(newest_snapshot(state), load_json(os.path.join(state, "flags.json"), {}), {}, load_ledger(state))
    check("dead automation surfaced", "VulnRadar / monitor" in text)

    wfs[key] = saved
    print(f"\n{len(fails)} failure(s)")
    shutil.rmtree(root, ignore_errors=True)
    return 1 if fails else 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--state", default="state")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("snapshot")
    s.add_argument("--feed", default="feed")
    s.set_defaults(func=cmd_snapshot)

    r = sub.add_parser("report")
    r.add_argument("--json", action="store_true")
    r.set_defaults(func=cmd_report)

    rc = sub.add_parser("record")
    rc.add_argument("--project", required=True)
    rc.add_argument("--automation", required=True)
    rc.add_argument("--exit", type=int, default=0)
    rc.add_argument("--delta", type=int, default=0)
    rc.add_argument("--kind", choices=["produce", "verify"], default="produce")
    rc.add_argument("--note")
    rc.set_defaults(func=cmd_record)

    d = sub.add_parser("decide")
    d.add_argument("--flag", required=True)
    d.add_argument("--action", choices=["acknowledge", "close"], required=True)
    d.add_argument("--until")
    d.add_argument("--reason", required=True)
    d.set_defaults(func=cmd_decide)

    t = sub.add_parser("selftest")
    t.add_argument("--feed", default="feed")
    t.set_defaults(func=cmd_selftest)

    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())

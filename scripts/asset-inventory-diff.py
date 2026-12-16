#!/usr/bin/env python3
"""Asset inventory diff: compare a programme's asset list today against yesterday.

Scheduled stage. It reads a snapshot of one programme's asset list, finds the most
recent earlier snapshot in the state directory, and emits a new-asset alert naming
every asset that appeared. An unchanged list is silent.

Fail closed: a snapshot that is missing, empty or unparseable produces an error and
a non-zero exit. It never reports "no change" for a list it could not read.

Usage:
  asset-inventory-diff.py --programme acme --snapshot today.json --state-dir .state
  asset-inventory-diff.py --programme acme --snapshot today.json --state-dir .state --json

Snapshot shape (either form):
  {"programme": "acme", "captured_on": "2026-12-12", "assets": ["www.acme.com", ...]}
  {"programme": "acme", "captured_on": "2026-12-12",
   "assets": [{"asset": "www.acme.com", "kind": "host"}, ...]}

Exit codes: 0 ran (alert may be true or false), 3 snapshot unreadable.
"""
import argparse, json, os, re, sys
from datetime import datetime, timezone

NAME_KEYS = ("asset", "host", "covers", "name", "repo", "url", "target")

def die(msg, code=3):
    print(json.dumps({"error": msg, "alert": False}), file=sys.stdout)
    sys.exit(code)

def load_snapshot(path):
    try:
        with open(path, encoding="utf-8") as fh:
            raw = fh.read()
    except OSError as exc:
        die("snapshot unreadable: %s" % exc)
    if not raw.strip():
        die("snapshot is empty: %s" % path)
    try:
        data = json.loads(raw)
    except ValueError as exc:
        die("snapshot is not valid JSON: %s" % exc)
    if isinstance(data, list):
        data = {"assets": data}
    if not isinstance(data, dict):
        die("snapshot is neither an object nor a list")
    assets = data.get("assets")
    if assets is None:
        assets = data.get("in_scope_hosts")
    if not isinstance(assets, list) or not assets:
        die("snapshot carries no asset list: %s" % path)
    names = set()
    for item in assets:
        if isinstance(item, str):
            name = item.strip()
        elif isinstance(item, dict):
            name = ""
            for k in NAME_KEYS:
                if isinstance(item.get(k), str) and item[k].strip():
                    name = item[k].strip()
                    break
        else:
            name = ""
        if name:
            names.add(name)
    if not names:
        die("snapshot asset list resolved to nothing: %s" % path)
    date = data.get("captured_on") or data.get("read_on") or data.get("date")
    if not date:
        date = datetime.fromtimestamp(os.path.getmtime(path), tz=timezone.utc).strftime("%Y-%m-%d")
    return {"programme": data.get("programme"), "captured_on": str(date)[:10], "assets": names}

def safe(slug):
    return re.sub(r"[^A-Za-z0-9._-]+", "-", slug).strip("-") or "programme"

def earlier_snapshots(state_dir, programme):
    snap_dir = os.path.join(state_dir, "snapshots", safe(programme))
    found = []
    if os.path.isdir(snap_dir):
        for fn in os.listdir(snap_dir):
            if fn.endswith(".json"):
                found.append(os.path.join(snap_dir, fn))
    out = []
    for path in found:
        try:
            with open(path, encoding="utf-8") as fh:
                d = json.load(fh)
        except (OSError, ValueError):
            continue
        date = str(d.get("captured_on", ""))[:10]
        if date:
            out.append((date, path, set(d.get("assets") or [])))
    out.sort(key=lambda row: row[0])
    return out

def main():
    ap = argparse.ArgumentParser(description="Diff a programme's asset list against its previous snapshot.")
    ap.add_argument("--programme", required=True)
    ap.add_argument("--snapshot", required=True)
    ap.add_argument("--state-dir", required=True)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--now", default=None, help="ISO instant, for the record only")
    args = ap.parse_args()

    today = load_snapshot(args.snapshot)
    programme = args.programme
    os.makedirs(os.path.join(args.state_dir, "snapshots", safe(programme)), exist_ok=True)

    prior = [row for row in earlier_snapshots(args.state_dir, programme) if row[0] < today["captured_on"]]
    baseline = not prior
    previous_date, previous_assets = (None, set()) if baseline else (prior[-1][0], prior[-1][2])

    if baseline:
        # First run for this programme records the inventory; it does not page for it.
        added, removed, unchanged = [], [], sorted(today["assets"])
    else:
        added = sorted(today["assets"] - previous_assets)
        removed = sorted(previous_assets - today["assets"])
        unchanged = sorted(today["assets"] & previous_assets)

    result = {
        "programme": programme,
        "captured_on": today["captured_on"],
        "compared_with": previous_date,
        "baseline": baseline,
        "alert": bool(added),
        "added": added,
        "removed": removed,
        "unchanged_count": len(unchanged),
        "asset_count": len(today["assets"]),
        "checked_at": args.now or datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    if added:
        result["alert_kind"] = "new_asset"
        result["named"] = added
        result["message"] = "New asset for %s: %s" % (programme, ", ".join(added))
    elif baseline:
        result["message"] = "Baseline for %s: %d assets recorded, nothing to compare yet" % (programme, len(today["assets"]))
    else:
        result["message"] = "No change for %s against %s (%d assets)" % (programme, previous_date, len(today["assets"]))

    # Record today's snapshot so the next run diffs against it. Same date overwrites.
    with open(os.path.join(args.state_dir, "snapshots", safe(programme), "%s.json" % today["captured_on"]), "w", encoding="utf-8") as fh:
        json.dump({"programme": programme, "captured_on": today["captured_on"], "assets": sorted(today["assets"])}, fh, indent=1)

    if added:
        alert_dir = os.path.join(args.state_dir, "alerts")
        os.makedirs(alert_dir, exist_ok=True)
        path = os.path.join(alert_dir, "%s-%s.json" % (safe(programme), today["captured_on"]))
        if os.path.exists(path):
            # A scheduled re-run on the same day must not page twice for one finding.
            result["alert"] = False
            result["duplicate_suppressed"] = True
            result["alert_record"] = path
            result["message"] = "Already alerted today for %s: %s" % (programme, ", ".join(added))
        else:
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(result, fh, indent=1)
            result["alert_record"] = path

    if args.json:
        print(json.dumps(result))
    else:
        print(("ALERT " if result["alert"] else "ok    ") + result["message"])

if __name__ == "__main__":
    main()

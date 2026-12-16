#!/usr/bin/env python3
"""Rebuild the Notion board "Lifecycle Index — every target and project" from programmes/_INDEX.md.

The repo file is the source. This script is the only thing that writes the board, so an
update is a re-run rather than a conversation:

    python3 scripts/index_to_notion.py            # fetch programmes/_INDEX.md from GitHub and sync
    python3 scripts/index_to_notion.py --dry-run  # print what would change, write nothing
    python3 scripts/index_to_notion.py --file /path/to/_INDEX.md
    python3 scripts/index_to_notion.py --offset 40 --limit 40   # resume a long run

It needs the `tools` CLI on PATH (it shells out to `tools notion ...`), and nothing else.
Idempotent: pages are matched by name (with a small alias map for renames), updated in place,
created only when missing. Nothing is ever deleted: a page whose row has gone from the index is
reported as stale so a person can decide, because silently deleting his notes would be worse
than a stale row.

State vocabulary is fixed by the index: live, blocked, parked, quiet, dead, delivered.
"""

import argparse
import json
import re
import subprocess
import sys

DATABASE_ID = "42ddac31-e880-810c-b112-f75a33906db4"
DATA_SOURCE_ID = "42ddac31-e880-81cc-bc20-000b557be20c"
REPO_OWNER, REPO_NAME, REPO_PATH = "Tawffik", "bounty-targets", "programmes/_INDEX.md"

STATES = ["live", "blocked", "parked", "quiet", "dead", "delivered"]
MOVES = ["his", "ours", "none"]

# Section heading -> (Kind, Group)
SECTION_META = [
    ("Programmes", ("Bounty programme", "Bounty working tree")),
    ("Candidates and reports", ("Finding", "Bounty working tree")),
    ("Plans, dossiers", ("Plan or dossier", "Bounty working tree")),
    ("Tools and infrastructure", ("Project", "Infra & agent tooling")),
    ("Projects and content", ("Project", "Product build")),
    ("Data repos", ("Project", "Bounty data repo")),
]

# Index entry name -> existing Notion page title(s). Only for renames and grouped rows.
ALIASES = {
    "okx": ["OKX / OKG"],
    "capital": ["Capital.com"],
    "ssv": ["SSV Network"],
    "ankr": ["Ankr (smart-contract audit)"],
    "open-webui, mobile-mcp": ["open-webui, mobile-mcp"],
    "VulnClaw, ARTEX, plamen": ["VulnClaw", "ARTEX", "plamen"],
    "exposure-intelligence": ["Exposure intelligence"],
    "security-research-agent": ["Security research agent"],
    "toolstack": ["Tool stack"],
    "security-stack": ["Security stack"],
    "hunt-method-layer": ["Hunt method layer"],
    "evidence-bench": ["Evidence Bench"],
    "radar-data": ["Radar data"],
    "project-brain": ["Shared project brain"],
    "agent-reference": ["Agent reference hub"],
    "dashboard-control-panel": ["Projects dashboard"],
    "control-panel": ["Control panel PWA"],
    "agent-lab": ["Agent lab"],
}

NEW_PROPERTIES = {
    "State": {"select": {"options": [{"name": s} for s in STATES]}},
    "Move": {"select": {"options": [{"name": m} for m in MOVES]}},
    "Blocked on": {"rich_text": {}},
    "Money": {"rich_text": {}},
}
KIND_OPTIONS = ["Bounty programme", "Project", "Target pool", "Finding", "Plan or dossier"]


def run(args, want_json=True):
    cmd = ["tools"] + args + (["--json"] if want_json else [])
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if p.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd[:4])} failed: {p.stderr.strip() or p.stdout.strip()}")
    if not want_json:
        return None
    return json.loads(p.stdout)


def fetch_index(path):
    if path:
        return open(path, encoding="utf-8").read()
    out = run(["github", "get-file-content", "--owner", REPO_OWNER, "--repo", REPO_NAME, "--path", REPO_PATH])
    return out["content"]


def clean_name(cell):
    name = cell.replace("`", "").strip()
    name = re.sub(r"\s*\((?:HackerOne[^)]*|Bugcrowd|Intigriti|Wordfence|Immunefi|GHSA|self-run)\)$", "", name)
    return name.strip()


def first_url(cell):
    m = re.search(r"\((https?://[^)\s]+)\)", cell)
    return m.group(1) if m else None


def parse(md):
    entries, section = [], None
    for line in md.splitlines():
        if line.startswith("## "):
            section = line[3:].strip()
            continue
        if not line.startswith("|") or re.match(r"^\|\s*-", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 8 or cells[2] not in STATES:
            continue
        entries.append({
            "name": clean_name(cells[0]),
            "what": cells[1],
            "state": cells[2],
            "next": cells[3],
            "move": cells[4] if cells[4] in MOVES else "none",
            "blocked": "" if cells[5] in ("—", "") else cells[5],
            "evidence": first_url(cells[6]),
            "money": cells[7],
            "section": section,
        })
    return entries


def section_meta(section):
    for key, meta in SECTION_META:
        if section and section.startswith(key):
            return meta
    return ("Project", "Bounty working tree")


def rt(text, limit=1900):
    text = (text or "")[:limit]
    return {"rich_text": [{"type": "text", "text": {"content": text}}]} if text else {"rich_text": []}


def properties_for(e):
    kind, group = section_meta(e["section"])
    props = {
        "State": {"select": {"name": e["state"]}},
        "Move": {"select": {"name": e["move"]}},
        "Next action": rt(e["next"]),
        "Blocked on": rt(e["blocked"]),
        "Money": rt(e["money"]),
        "Note": rt(e["what"]),
        "Kind": {"select": {"name": kind}},
        "Group": {"select": {"name": group}},
    }
    if e["evidence"]:
        props["Evidence"] = {"url": e["evidence"]}
    return props


def list_pages():
    pages, cursor = {}, None
    while True:
        body = {"page_size": 100}
        if cursor:
            body["start_cursor"] = cursor
        out = run(["notion", "query-data-source", "--data-source-id", DATA_SOURCE_ID,
                   "--body", json.dumps(body)])
        for p in (out.get("results") or out.get("pages") or []):
            title = ""
            for prop in p.get("properties", {}).values():
                if prop.get("type") == "title" and prop.get("title"):
                    title = prop["title"][0]["plain_text"]
                    break
            if title:
                pages[title.strip().lower()] = p["id"]
        if not out.get("has_more"):
            break
        cursor = out.get("next_cursor")
        if not cursor:
            break
    return pages


def ensure_schema():
    props = dict(NEW_PROPERTIES)
    props["Kind"] = {"select": {"options": [{"name": k} for k in KIND_OPTIONS]}}
    run(["notion", "update-data-source", "--data-source-id", DATA_SOURCE_ID,
         "--body", json.dumps({"properties": props})])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--skip-schema", action="store_true")
    a = ap.parse_args()

    entries = parse(fetch_index(a.file))
    if a.limit:
        entries = entries[a.offset:a.offset + a.limit]
    elif a.offset:
        entries = entries[a.offset:]

    if not a.dry_run and not a.skip_schema:
        ensure_schema()

    existing = list_pages()
    created = updated = failed = 0
    seen = set()
    for e in entries:
        titles = [t.lower() for t in ALIASES.get(e["name"], [e["name"]])]
        seen.update(titles)
        props = properties_for(e)
        try:
            if a.dry_run:
                print(f"{'UPDATE' if any(t in existing for t in titles) else 'CREATE'} {e['name']} [{e['state']}]")
                continue
            hit = [existing[t] for t in titles if t in existing]
            if hit:
                for pid in hit:
                    run(["notion", "update-page", "--page-id", pid, "--properties", json.dumps(props)])
                updated += 1
            else:
                run(["notion", "create-page", "--parent-id", DATABASE_ID, "--parent-type", "database",
                     "--title", e["name"], "--properties", json.dumps(props)])
                created += 1
        except Exception as exc:  # keep going: one bad row must not stop the sync
            failed += 1
            print(f"FAILED {e['name']}: {exc}", file=sys.stderr)

    stale = sorted(set(existing) - seen)
    by_state = {}
    for e in entries:
        by_state[e["state"]] = by_state.get(e["state"], 0) + 1
    print(json.dumps({
        "entries": len(entries), "created": created, "updated": updated, "failed": failed,
        "by_state": by_state, "not_in_index": stale,
    }, indent=2))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""screen-round - the screening pass he asked for on ten targets, as a sheet the tree can fill and refuse.

His words, 2026-12-06 02:35:48 (`01M94CEGTA5N9AGXQXQ7A4HBAA`): "عايز من النهارده يعني نختار تارجت
تارجت كويسه 10 تارجتات تشغل كذا ايجنت يعملوا تصفية يخشوا على السكوب بتاع كل تارجت حقيقي ويفحصوه
يشوفوا المنافسة يشوفوا الدفع يشوفوا الحالة يشوفوا الاراء عليه على رديت او على تويتر".

The split this script makes is the whole point of it. Half of what he named the tree already holds and can
be read without an opinion: the programme, the platform, whether he can submit today, the band in the
programme's own words, the in-scope assets, when the scope page was read, whether a recon directory
exists, how many attempts are written, and whether a submission is already filed. That half is computed.

The other half - the competition, and what people say about the programme - is not in the tree and must not
be invented. Those two columns are printed as `unread` with the page a lane has to read, and the check
refuses a row that claims either one without a source. A screening sheet that guesses competition is the
failure mode his own rule names: numbers with no source.

    python3 scripts/screen-round.py --repo . --top 10 --write   # writes radar/SCREEN-<date>.md and .json
    python3 scripts/screen-round.py --repo . --top 10 --check   # exit 1 when the committed sheet is not
                                                                # what the tree produces, or a row is short
Exit: 0 ok, 1 a defect, 2 the check cannot run (no board, no queue).
"""

import argparse
import json
import os
import re
import sys
from datetime import date

BOARD = os.path.join("radar", "BOARD.md")
LEDGER = os.path.join("submissions", "LEDGER.md")
TODAY = date.today().isoformat()


def parse_board(repo):
    path = os.path.join(repo, BOARD)
    if not os.path.exists(path):
        return None
    rows, in_queue = [], False
    for line in open(path, encoding="utf-8"):
        if line.startswith("| # |"):
            in_queue = True
            continue
        if not in_queue:
            continue
        if not line.startswith("|"):
            if rows:
                break
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 9 or not cells[0].isdigit():
            continue
        rows.append({
            "rank": int(cells[0]),
            "can_submit": cells[1],
            "programme": cells[2],
            "platform": cells[3],
            "scope_read": cells[4],
            "band": cells[5],
            "band_kind": cells[6],
            "hosts": cells[7],
            "authorisation": cells[8],
        })
    return rows


def scope_index(repo):
    """programme name -> (slug, scope.json path) for every programme that has a scope record."""
    index = {}
    root = os.path.join(repo, "programmes")
    if not os.path.isdir(root):
        return index
    for slug in sorted(os.listdir(root)):
        p = os.path.join(root, slug, "scope.json")
        if not os.path.exists(p):
            continue
        try:
            d = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        name = d.get("programme") or slug
        index[name] = (slug, p, d)
    return index


def submissions_for(repo, names):
    """How many ledger rows name this programme, by any of its names. A row is a line beginning with '|'."""
    path = os.path.join(repo, LEDGER)
    if not os.path.exists(path):
        return None
    needles = [n.lower() for n in names if n]
    n = 0
    for line in open(path, encoding="utf-8"):
        if not line.startswith("|"):
            continue
        low = line.lower()
        if any(x and x in low for x in needles):
            n += 1
    return n


def attempts_count(repo, slug):
    d = os.path.join(repo, "programmes", slug, "attempts")
    if not os.path.isdir(d):
        return 0
    return len([f for f in os.listdir(d) if not f.startswith(".")])


def verdict(can_submit, recon, attempts, submissions, assets):
    if can_submit == "no":
        return "blocked"
    if can_submit != "yes":
        return "park"          # the account or the platform state is not established, so nobody can start
    if submissions:
        return "recon-first"   # a submission is already filed; more recon is the only honest next step
    if not recon:
        return "recon-first"
    if attempts == 0:
        return "work"
    return "work"


def build(repo, top):
    board = parse_board(repo)
    if board is None:
        return None, "no radar/BOARD.md"
    index = scope_index(repo)
    rows = []
    for b in board[:top]:
        hit = index.get(b["programme"])
        slug = hit[0] if hit else None
        scope = hit[2] if hit else {}
        assets = 0
        if scope:
            assets = len(scope.get("assets") or []) + len(scope.get("in_scope_hosts") or [])
        recon = bool(slug) and os.path.isdir(os.path.join(repo, "programmes", slug, "recon"))
        attempts = attempts_count(repo, slug) if slug else 0
        subs = submissions_for(repo, [b["programme"], slug or "", (scope.get("programme") or "")])
        rows.append({
            "rank": b["rank"],
            "programme": b["programme"],
            "slug": slug,
            "platform": b["platform"],
            "can_submit": b["can_submit"],
            "scope_read": b["scope_read"],
            "band": b["band"],
            "band_kind": b["band_kind"],
            "hosts": b["hosts"],
            "assets_in_scope": assets,
            "recon_dir": recon,
            "attempts_written": attempts,
            "submissions_filed": subs,
            "competition": {"state": "unread", "read": b["authorisation"].split(" (")[0]},
            "opinion": {"state": "unread", "read": None},
            "verdict": verdict(b["can_submit"], recon, attempts, subs, assets),
        })
    return rows, None


def render(rows):
    out = []
    out.append("# SCREEN - the ten targets, screened against what the tree holds")
    out.append("")
    out.append("**What this is.** His ask of 2026-12-06 02:35:48 (`01M94CEGTA5N9AGXQXQ7A4HBAA`): pick ten good")
    out.append("targets and have the scope of each one opened and examined - the competition, the pay, the state and")
    out.append("what people say about it. This sheet is the half of that a script can answer, and the half it must not.")
    out.append("")
    out.append("**Generated, never edited by hand.** `python3 scripts/screen-round.py --repo . --top 10 --write`.")
    out.append("`--check` fails when the committed sheet is not what the tree produces, when a row is short of a field")
    out.append("the tree can supply, or when a row claims competition or opinion without the page it was read from.")
    out.append("")
    out.append("**Read at** %s, from `radar/BOARD.md`, `programmes/*/scope.json`, `programmes/*/recon/`," % TODAY)
    out.append("`programmes/*/attempts/` and `submissions/LEDGER.md`.")
    out.append("")
    out.append("| # | programme | platform | can submit | band, his programme's own words | assets in scope | scope read | recon | attempts | submissions filed | verdict |")
    out.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in rows:
        out.append("| %d | %s | %s | %s | %s | %d | %s | %s | %d | %s | **%s** |" % (
            r["rank"], r["programme"], r["platform"], r["can_submit"], r["band"],
            r["assets_in_scope"], r["scope_read"], "yes" if r["recon_dir"] else "no",
            r["attempts_written"],
            "not read" if r["submissions_filed"] is None else str(r["submissions_filed"]),
            r["verdict"]))
    out.append("")
    out.append("## The two columns this sheet refuses to fill")
    out.append("")
    out.append("| # | programme | competition | what people say | the page a lane reads |")
    out.append("| --- | --- | --- | --- | --- |")
    for r in rows:
        out.append("| %d | %s | unread | unread | %s |" % (r["rank"], r["programme"], r["competition"]["read"]))
    out.append("")
    out.append("A lane that fills either column writes the URL it read and the date beside the value. Until then the")
    out.append("value is `unread`, because a guessed competition number is the defect his rule 2 names: a number with")
    out.append("no source is not a measurement.")
    out.append("")
    out.append("## The verdict rule, written so it can be argued with")
    out.append("")
    out.append("- **blocked** - the board says he cannot submit today.")
    out.append("- **park** - the board says the platform or account state is unknown, so nobody can start on it.")
    out.append("- **recon-first** - he can submit, and either no recon directory exists or a submission is already filed.")
    out.append("- **work** - he can submit, recon exists, and no submission is filed yet.")
    out.append("")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()

    rows, err = build(a.repo, a.top)
    if err:
        print("CANNOT RUN: %s" % err)
        return 2
    md = render(rows)
    md_path = os.path.join(a.repo, "radar", "SCREEN-%s.md" % TODAY)
    json_path = os.path.join(a.repo, "radar", "SCREEN-%s.json" % TODAY)

    if a.write:
        open(md_path, "w", encoding="utf-8").write(md)
        json.dump({"generated_at": TODAY, "source": "radar/BOARD.md", "top": a.top, "rows": rows},
                  open(json_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("wrote %s (%d rows) and %s" % (md_path, len(rows), json_path))
        return 0

    if a.check:
        defects = []
        if not os.path.exists(md_path):
            defects.append("no committed sheet at %s" % md_path)
        else:
            committed = open(md_path, encoding="utf-8").read()
            if committed != md:
                defects.append("the committed sheet is not what the tree produces")
        for r in rows:
            if r["slug"] is None:
                defects.append("%s: no scope.json, so the row cannot be checked" % r["programme"])
            for field in ("band", "platform", "scope_read"):
                if not r[field]:
                    defects.append("%s: %s is empty" % (r["programme"], field))
            if r["competition"]["state"] == "unread" and not r["competition"]["read"]:
                defects.append("%s: competition is unread and no page is named" % r["programme"])
        for d in defects:
            print("DEFECT: %s" % d)
        print("%d rows checked, %d defects" % (len(rows), len(defects)))
        return 1 if defects else 0

    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())

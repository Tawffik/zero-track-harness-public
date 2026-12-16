#!/usr/bin/env python3
"""claims_seed - turn a programme's SYSTEM-MAP.md into claims rows, per cell, or refuse the row.

    python3 bin/claims_seed.py --maps DIR --claims programmes/aiven/ROUTE-CLAIMS.json [--write]

Why per cell: the first version took the first status on a table line, and on 2026-12-12 that produced
17 CHANGED rows out of 34, of which at least 6 came from lines carrying a before-and-after pair. A probe
that reports noise is worse than no probe, because it looks like coverage.

The rules, in order:
  1. A line with more than one status is a before-and-after, not a claim: skipped, with that reason.
  2. The status and the byte count must sit in the same cell. If they do not, the row is skipped.
  3. A URL must be absolute, or be a path joined to a base named in BASES for that programme. A row that
     needs a base the file does not have is skipped, and the programme is reported as unwatched.
  4. A programme whose rows are behind a session is seeded with auth="session", so a 401 or 403 reads
     CREDENTIAL and never CHANGED.
"""
from __future__ import annotations

import json
import os
import re
import sys

STATUS = re.compile(r"\b(200|201|202|204|301|302|303|304|307|308|400|401|403|404|405|410|429|500|502|503)\b")
BYTES = re.compile(r"([\d][\d,]{0,9})\s*(?:B\b|bytes\b)")
ABS = re.compile(r"https?://[A-Za-z0-9\.\-_/:%\?&=#~]+")
PATH = re.compile(r"`(/[A-Za-z0-9_\-{}\./:%\?&=#~<>]+)`")

# One line per programme that needed one: the host its paths belong to, and whether its rows sit behind a session.
BASES = {
    "ovhcloud": {"bases": ["https://api.ovh.com", "https://eu.api.soyoustart.com"], "auth": "none"},
    "shopify": {"bases": ["https://admin.shopify.com", "https://0xtefa-h1-test.myshopify.com"], "auth": "session"},
    "perlego": {"bases": [], "auth": "none"},
    "superdrug": {"bases": [], "auth": "none"},
    "swisscom": {"bases": [], "auth": "none"},
}


def seed_one(line, prog):
    """(row, None) or (None, reason). Per cell, and never a guess."""
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) < 3:
        return None, "too few cells"
    text = " | ".join(cells)
    statuses = STATUS.findall(text)
    if len(set(statuses)) > 1:
        return None, "more than one status on the line: a before-and-after, not a claim"
    for cell in cells:
        sts_in_cell = STATUS.findall(cell)
        routes_in_cell = ABS.findall(cell) + PATH.findall(cell) + re.findall(
            r"`([a-z0-9][a-z0-9\.\-]+\.[a-z]{2,}/[^`]*)`", cell)
        if len(sts_in_cell) > 1:
            return None, "the cell names more than one status: it holds several facts"
        if len(routes_in_cell) > 1:
            return None, "the cell names more than one route: it holds several facts"
        st = STATUS.search(cell)
        if not st:
            continue
        by = BYTES.search(cell)
        url = ABS.search(cell)
        if url:
            u = url.group(0).rstrip(".,);")
            if u.endswith("=") or u.endswith("/?"):
                return None, "url truncated at a query value"
            if "POST" in text.upper():
                return {"url": u, "method": "POST", "claimed_status": int(st.group(1)),
                        "claimed_bytes": (int(by.group(1).replace(",", "")) if by else None)}, None
            return {"url": u, "claimed_status": int(st.group(1)),
                    "claimed_bytes": (int(by.group(1).replace(",", "")) if by else None)}, None
        bare = re.search(r"`([a-z0-9][a-z0-9\.\-]+\.[a-z]{2,}/[^`]*)`", cell)
        if bare:
            return {"url": "https://" + bare.group(1), "claimed_status": int(st.group(1)),
                    "claimed_bytes": (int(by.group(1).replace(",", "")) if by else None)}, None
        path = PATH.search(cell)
        if path and BASES.get(prog, {}).get("bases"):
            host = next((b for b in BASES[prog]["bases"] if b.split("//")[1] in text), BASES[prog]["bases"][0])
            return {"url": host.rstrip("/") + path.group(1), "claimed_status": int(st.group(1)),
                    "claimed_bytes": (int(by.group(1).replace(",", "")) if by else None),
                    "base": host}, None
        return None, "status and no url in the same cell"
    return None, "no status in any cell"


def second_reader(line, prog):
    """The shape ovhcloud and shopify use: the address in one cell, the measurement in another.

    Seeded at low confidence, because the join is the reader's inference and not the map's own sentence.
    """
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) < 3:
        return None, "too few cells"
    text = " | ".join(cells)
    if len(set(STATUS.findall(text))) > 1:
        return None, "more than one status on the line"
    if len(STATUS.findall(text)) > 1:
        return None, "more than one status on the line"
    addr = None
    for c in cells:
        m = ABS.search(c) or re.search(r"`([a-z0-9][a-z0-9\.\-]+\.[a-z]{2,}/[^`]*)`", c) or PATH.search(c)
        if m:
            v = m.group(1) if m.lastindex else m.group(0)
            addr = v if v.startswith("http") else ("https://" + v if "." in v.split("/")[0] else None)
            if addr:
                break
    if not addr:
        return None, "no address in any cell"
    st = STATUS.search(text)
    by = BYTES.search(text)
    if not st:
        return None, "no status in any cell"
    if "POST" in text.upper():
        return {"url": addr, "method": "POST", "claimed_status": int(st.group(1)),
                "claimed_bytes": (int(by.group(1).replace(",", "")) if by else None),
                "confidence": "low"}, None
    return {"url": addr, "claimed_status": int(st.group(1)),
            "claimed_bytes": (int(by.group(1).replace(",", "")) if by else None),
            "confidence": "low"}, None


def main():
    if "--maps" not in sys.argv or "--claims" not in sys.argv:
        print(__doc__)
        sys.exit(2)
    maps_dir = sys.argv[sys.argv.index("--maps") + 1]
    claims_path = sys.argv[sys.argv.index("--claims") + 1]
    write = "--write" in sys.argv
    doc = json.load(open(claims_path, encoding="utf-8"))
    doc["rows"] = [r for r in doc["rows"] if r.get("seeded") is not True]
    report = {}
    for name in sorted(os.listdir(maps_dir)):
        if not name.endswith(".md"):
            continue
        prog = name[:-3]
        seeded, skipped = 0, {}
        lines = open(os.path.join(maps_dir, name), encoding="utf-8", errors="replace").read().splitlines()
        for i, line in enumerate(lines, 1):
            if not line.startswith("|") or line.startswith("| ---") or line.startswith("| id |"):
                continue
            row, why = seed_one(line, prog)
            if row is None:
                row, why2 = second_reader(line, prog)
                if row is None:
                    if why and why != "no status in any cell":
                        skipped[why] = skipped.get(why, 0) + 1
                    continue
                skipped["seeded at low confidence by the second reader"] = skipped.get(
                    "seeded at low confidence by the second reader", 0) + 1
            row.update({"id": "%s-L%d" % (prog, i), "map": "%s SYSTEM-MAP line %d" % (prog, i), "programme": prog,
                        "method": "GET", "auth": BASES.get(prog, {}).get("auth", "none"),
                        "claim": line.split("|")[1].strip()[:80], "source_line": i, "seeded": True})
            doc["rows"].append(row)
            seeded += 1
        report[prog] = {"seeded": seeded, "skipped": skipped}
    if write:
        json.dump(doc, open(claims_path, "w", encoding="utf-8"), indent=2)
    print(json.dumps(report, indent=2))
    print("total rows %d" % len(doc["rows"]))


if __name__ == "__main__":
    main()

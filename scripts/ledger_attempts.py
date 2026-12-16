#!/usr/bin/env python3
"""Join gate and generator: the ledger's attempts section against the attempt files and _knowledge/RUNS.md.

The attempt file is the record. `_knowledge/RUNS.md` is the register generated from it. This script renders the
ledger's attempts section from both, so the three cannot drift: every row is an attempt file, its register row when
one exists, and the verdict the file itself carries.

  python3 scripts/ledger_attempts.py --repo . --write   rewrite the block in submissions/LEDGER.md
  python3 scripts/ledger_attempts.py --repo . --check   fail when the block is stale, or when the files and the
                                                        register disagree on the count or on a row
"""

import argparse
import os
import re
import sys

BEGIN = "<!-- ledger-attempts:begin -->"
END = "<!-- ledger-attempts:end -->"
REG_BEGIN = "<!-- run-register:begin -->"
LEDGER = "submissions/LEDGER.md"
REGISTER = "_knowledge/RUNS.md"

VERDICT_MAX = 150


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def parse_register(text):
    rows, inside = [], False
    for line in text.splitlines():
        if REG_BEGIN in line:
            inside = True
            continue
        if not inside or not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 8:
            continue
        programme = re.match(r"`([^`]+)`", cells[0])
        attempt = re.match(r"`([^`]+)`", cells[1])
        if not (programme and attempt):
            continue
        rows.append(
            {
                "programme": programme.group(1),
                "path": attempt.group(1),
                "date": cells[2],
                "asset": cells[3],
                "class": cells[4],
                "bound": cells[5],
                "primitive": cells[6],
                "title": cells[7],
            }
        )
    return rows


def header_value(text, key):
    for line in text.splitlines()[:20]:
        m = re.match(r"^%s:\s*(.+)$" % re.escape(key), line.strip(), re.I)
        if m:
            return m.group(1).strip()
    return ""


def verdict_of(text):
    """The attempt file's own verdict: a `verdict:` trailer, or the `**Verdict.**` / `**Verdict:**` paragraph."""
    for line in text.splitlines():
        s = line.strip()
        m = re.match(r"^\**\s*verdict\s*[:.]?\s*\**\s*(.*)$", s, re.I)
        if not m:
            continue
        v = m.group(1)
        if "**" in v:
            v = v.split("**")[0]
        v = v.strip().strip("*").strip()
        if not v:
            continue
        for cut in (". ", "; ", " - "):
            if len(v) > VERDICT_MAX and cut in v:
                v = v.split(cut)[0]
                break
        v = re.sub(r"\s+", " ", v).strip().rstrip(".,;")
        if len(v) > VERDICT_MAX:
            v = v[: VERDICT_MAX - 3].rstrip() + "..."
        return v
    return None


def collect(repo):
    reg = {}
    reg_path = os.path.join(repo, REGISTER)
    if os.path.exists(reg_path):
        for row in parse_register(read(reg_path)):
            reg[row["path"]] = row
    files = []
    root = os.path.join(repo, "programmes")
    for slug in sorted(os.listdir(root)) if os.path.isdir(root) else []:
        adir = os.path.join(root, slug, "attempts")
        if not os.path.isdir(adir):
            continue
        for name in sorted(os.listdir(adir)):
            if name.endswith(".md"):
                files.append("programmes/%s/attempts/%s" % (slug, name))
    rows, unregistered = [], []
    for path in files:
        text = read(os.path.join(repo, path))
        r = dict(reg.get(path, {}))
        if not r:
            unregistered.append(path)
            slug = path.split("/")[1]
            m = re.match(r"(\d{4}-\d{2}-\d{2})", os.path.basename(path))
            title = ""
            for line in text.splitlines():
                if line.startswith("# "):
                    title = line[2:].strip()
                    break
            r = {
                "programme": slug,
                "path": path,
                "date": m.group(1) if m else "?",
                "asset": header_value(text, "asset") or "?",
                "class": header_value(text, "class") or "?",
                "bound": header_value(text, "map_row") or header_value(text, "bound") or "map missing",
                "primitive": header_value(text, "primitive") or "?",
                "title": title,
            }
        borrowed = set()
        for key in ("date", "asset", "class", "bound", "primitive"):
            if r.get(key, "?") in ("?", "", "map missing"):
                fallback = {
                    "date": (re.match(r"(\d{4}-\d{2}-\d{2})", os.path.basename(path)) or [None, ""])[1]
                    if re.match(r"(\d{4}-\d{2}-\d{2})", os.path.basename(path))
                    else "",
                    "asset": header_value(text, "asset"),
                    "class": header_value(text, "class"),
                    "bound": (
                        "map missing"
                        if header_value(text, "map_row").lower().startswith("map_missing")
                        else header_value(text, "map_row")
                    ),
                    "primitive": header_value(text, "primitive"),
                }[key]
                if fallback:
                    r[key] = fallback + "*"
                    borrowed.add(key)
        r["verdict"] = verdict_of(text)
        r["borrowed"] = borrowed
        rows.append(r)
    rows.sort(key=lambda x: (x["programme"], x["date"].rstrip("*"), x["path"]))
    return rows, unregistered


def cell(value):
    return (value or "?").replace("|", "\\|")


def render(rows, unregistered):
    out = [BEGIN, ""]
    out.append("| # | Programme | Attempt file | Date | Asset | Class | Bound to | Primitive | Verdict |")
    out.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for i, r in enumerate(rows, 1):
        out.append(
            "| A-%02d | `%s` | `%s` | %s | %s | %s | %s | %s | %s |"
            % (
                i,
                cell(r["programme"]),
                cell(r["path"]),
                cell(r["date"]),
                cell(r["asset"]),
                cell(r["class"]),
                cell(r["bound"]),
                cell(r["primitive"]),
                cell(r["verdict"]) if r["verdict"] else "**not recorded**",
            )
        )
    out.append("")
    registered = len(rows) - len(unregistered)
    no_verdict = [r["path"] for r in rows if not r["verdict"]]
    borrowed = any(r["borrowed"] for r in rows)
    out.append(
        "**%d rows: %d carry a `_knowledge/RUNS.md` row, %d do not.** The `#` is positional and is not a key; the "
        "attempt file path is.%s"
        % (
            len(rows),
            registered,
            len(unregistered),
            " `*` = the register's cell reads `?` and the value comes from the attempt file's own header."
            if borrowed
            else "",
        )
    )
    if no_verdict:
        out.append("")
        out.append(
            "**%d of %d attempt files carry no verdict line**, so their row reads `not recorded` rather than a "
            "verdict nobody wrote: %s." % (len(no_verdict), len(rows), ", ".join("`%s`" % p for p in no_verdict))
        )
    out.append(END)
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    rows, unregistered = collect(args.repo)
    fresh = render(rows, unregistered)
    ledger_path = os.path.join(args.repo, LEDGER)
    text = read(ledger_path)
    if BEGIN not in text or END not in text:
        sys.stderr.write("ledger-attempts: no %s block in %s\n" % (BEGIN, LEDGER))
        return 2
    current = text[text.index(BEGIN) : text.index(END) + len(END)]
    if args.write:
        with open(ledger_path, "w", encoding="utf-8") as fh:
            fh.write(text.replace(current, fresh))
        print("ledger-attempts: wrote %d row(s), %d unregistered" % (len(rows), len(unregistered)))
        return 0
    problems = []
    if current != fresh:
        problems.append("the block is stale: a fresh render differs")
        cur_paths = set(re.findall(r"`(programmes/[^`]+/attempts/[^`]+\.md)`", current))
        new_paths = {r["path"] for r in rows}
        for p in sorted(new_paths - cur_paths):
            problems.append("in the files, missing from the ledger: %s" % p)
        for p in sorted(cur_paths - new_paths):
            problems.append("in the ledger, no such attempt file: %s" % p)
    if unregistered:
        problems.append(
            "%d attempt file(s) have no _knowledge/RUNS.md row: %s - run scripts/run_register.py --write"
            % (len(unregistered), ", ".join(unregistered))
        )
    if problems:
        for p in problems:
            sys.stderr.write("ledger-attempts: %s\n" % p)
        return 1
    no_verdict = [r["path"] for r in rows if not r["verdict"]]
    print(
        "ledger-attempts: CLEAN - %d row(s), register %d, unregistered %d, no verdict line %d"
        % (len(rows), len(rows) - len(unregistered), len(unregistered), len(no_verdict))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

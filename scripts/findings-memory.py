#!/usr/bin/env python3
"""findings-memory - one row per finding, keyed on programme + host + vuln class, so a second lane merges.

The defect this closes. Two lanes can find the same thing from different directions - one from a catalogue cell,
one from recon - and each writes its own row. The board then shows two findings where there is one, the counts
drift, and a lane reads a duplicate as independent evidence. Nothing in the tree stopped it, because a finding
had no identity: it was a directory name.

Identity is now `programme|host|class`, lowercased and normalised, and it is the key of the row. A second write
of the same key does not add a row: it merges. What merges and what does not:

  merged      the lanes that saw it, the evidence paths, the write count, the last time it was seen
  kept        the first title, the first `opened_at` - a finding does not get younger because it was re-found
  refused     a write with no host, no class, no lane or no evidence path

Usage:
  python3 scripts/findings-memory.py write --repo . --programme superdrug --host api.example.com \
          --class idor --title "one line" --lane lane-a --evidence programmes/superdrug/STATE.md
  python3 scripts/findings-memory.py show  --repo . --programme superdrug
  python3 scripts/findings-memory.py check --repo .        # every programme's memory: unique keys, whole rows
  python3 scripts/findings-memory.py prove                 # planted cases in a throwaway tree
  python3 scripts/findings-memory.py gate                  # planted cases, then the real tree

Exit: 0 ok, 1 refused write or a duplicate/broken row, 2 usage.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import tempfile

FILE = "FINDINGS.jsonl"
KEYS = ("key", "programme", "host", "class", "title", "opened_at", "last_seen_at", "lanes", "evidence", "writes")


def norm_host(host: str) -> str:
    h = host.strip().lower().rstrip(".")
    h = re.sub(r"^https?://", "", h).split("/")[0]
    return h


def norm_class(cls: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", cls.strip().lower()).strip("-")


def key_of(programme: str, host: str, cls: str) -> str:
    return "%s|%s|%s" % (programme.strip().lower(), norm_host(host), norm_class(cls))


def path_of(repo: str, programme: str) -> str:
    return os.path.join(repo, "programmes", programme, FILE)


def read_rows(path: str) -> list[dict]:
    if not os.path.isfile(path):
        return []
    rows = []
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def write_rows(path: str, rows: list[dict]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")


def merge(rows: list[dict], new: dict) -> tuple[list[dict], bool]:
    """Return (rows, created). A matching key merges in place; nothing else is touched."""
    for row in rows:
        if row["key"] == new["key"]:
            row["lanes"] = sorted(set(row.get("lanes", [])) | set(new["lanes"]))
            row["evidence"] = sorted(set(row.get("evidence", [])) | set(new["evidence"]))
            row["writes"] = int(row.get("writes", 1)) + 1
            row["last_seen_at"] = new["last_seen_at"]
            return rows, False
    rows.append(new)
    return rows, True


def cmd_write(a) -> int:
    problems = []
    if not a.host or not norm_host(a.host):
        problems.append("no host")
    if not a.klass or not norm_class(a.klass):
        problems.append("no vuln class")
    if not a.lane:
        problems.append("no lane")
    if not a.evidence:
        problems.append("no evidence path")
    for p in a.evidence or []:
        if not os.path.exists(os.path.join(a.repo, p)):
            problems.append("evidence path does not exist: %s" % p)
    if not os.path.isdir(os.path.join(a.repo, "programmes", a.programme)):
        problems.append("programmes/%s does not exist" % a.programme)
    if problems:
        sys.exit("refused: " + "; ".join(problems))

    now = dt.datetime.now().astimezone().replace(microsecond=0).isoformat()
    new = {
        "key": key_of(a.programme, a.host, a.klass),
        "programme": a.programme.strip().lower(),
        "host": norm_host(a.host),
        "class": norm_class(a.klass),
        "title": " ".join((a.title or "").split()),
        "opened_at": now,
        "last_seen_at": now,
        "lanes": [a.lane],
        "evidence": sorted(set(a.evidence)),
        "writes": 1,
    }
    path = path_of(a.repo, a.programme)
    rows, created = merge(read_rows(path), new)
    write_rows(path, rows)
    print("%s %s" % ("created" if created else "merged into existing row", new["key"]))
    print("rows in %s: %d" % (os.path.relpath(path, a.repo), len(rows)))
    return 0


def cmd_show(a) -> int:
    rows = read_rows(path_of(a.repo, a.programme))
    if not rows:
        print("no findings recorded for %s" % a.programme)
        return 0
    for r in rows:
        print("%-52s writes=%d lanes=%s" % (r["key"], r.get("writes", 1), ",".join(r.get("lanes", []))))
        print("    %s  (opened %s, last seen %s)" % (r.get("title") or "(no title)", r["opened_at"], r["last_seen_at"]))
    print("%d row(s)" % len(rows))
    return 0


def check_repo(repo: str) -> tuple[int, list[str]]:
    problems: list[str] = []
    rows_total = 0
    base = os.path.join(repo, "programmes")
    if not os.path.isdir(base):
        return 0, ["no programmes/ directory"]
    for slug in sorted(os.listdir(base)):
        path = path_of(repo, slug)
        if not os.path.isfile(path):
            continue
        seen = set()
        for n, row in enumerate(read_rows(path), 1):
            rows_total += 1
            where = "programmes/%s/%s line %d" % (slug, FILE, n)
            for k in KEYS:
                if k not in row:
                    problems.append("%s has no %s" % (where, k))
            if row.get("key") in seen:
                problems.append("%s repeats key %s" % (where, row.get("key")))
            seen.add(row.get("key"))
            if row.get("key") != key_of(row.get("programme", ""), row.get("host", ""), row.get("class", "")):
                problems.append("%s: key does not match its programme|host|class" % where)
            if not row.get("evidence"):
                problems.append("%s carries no evidence" % where)
    return rows_total, problems


def cmd_check(a) -> int:
    total, problems = check_repo(a.repo)
    for p in problems:
        print("findings-memory/1  RED  %s" % p)
    print("findings-memory/1  %s  %d row(s), %d problem(s)" % ("CLEAN" if not problems else "RED", total, len(problems)))
    return 1 if problems else 0


def prove() -> int:
    import io
    from contextlib import redirect_stdout
    cases = []

    def case(name, ok, detail=""):
        cases.append((name, ok, detail))

    tmp = tempfile.mkdtemp(prefix="findings-prove-")
    try:
        os.makedirs(os.path.join(tmp, "programmes", "demo"))
        open(os.path.join(tmp, "programmes", "demo", "STATE.md"), "w").write("# demo\n")
        ev = "programmes/demo/STATE.md"

        # The same finding, written twice, from two different lanes.
        for lane, title in (("lane-a", "IDOR on the order endpoint"), ("lane-b", "order endpoint leaks others' orders")):
            with redirect_stdout(io.StringIO()):
                rc = cmd_write(argparse.Namespace(repo=tmp, programme="demo", host="API.Demo.example",
                                                  klass="IDOR", title=title, lane=lane, evidence=[ev]))
            case("write from %s exits 0" % lane, rc == 0)

        rows = read_rows(path_of(tmp, "demo"))
        case("two lanes, one row", len(rows) == 1, "%d row(s)" % len(rows))
        case("the row counts both writes", rows and rows[0]["writes"] == 2, str(rows[0]["writes"] if rows else None))
        case("both lanes are on the row", rows and rows[0]["lanes"] == ["lane-a", "lane-b"], str(rows[0]["lanes"] if rows else None))
        case("the key is normalised", rows and rows[0]["key"] == "demo|api.demo.example|idor", rows[0]["key"] if rows else "")
        case("the first title is kept", rows and rows[0]["title"] == "IDOR on the order endpoint", rows[0]["title"] if rows else "")

        # A different class on the same host is a different finding.
        with redirect_stdout(io.StringIO()):
            cmd_write(argparse.Namespace(repo=tmp, programme="demo", host="api.demo.example", klass="ssrf",
                                         title="SSRF in the import job", lane="lane-c", evidence=[ev]))
        case("a different class is a second row", len(read_rows(path_of(tmp, "demo"))) == 2)

        with redirect_stdout(io.StringIO()):
            rc_check = cmd_check(argparse.Namespace(repo=tmp))
        case("check is CLEAN on a merged file", rc_check == 0)

        # A hand-edited duplicate must be caught, because a merge that only happens in one code path is not a key.
        path = path_of(tmp, "demo")
        rows = read_rows(path)
        rows.append(dict(rows[0]))
        write_rows(path, rows)
        with redirect_stdout(io.StringIO()):
            rc_dup = cmd_check(argparse.Namespace(repo=tmp))
        case("check is RED on a duplicated key", rc_dup == 1)

        for kwargs, want in (
            (dict(host="", klass="idor"), "no host"),
            (dict(host="a.example", klass=""), "no vuln class"),
            (dict(host="a.example", klass="idor", evidence=[]), "no evidence"),
            (dict(host="a.example", klass="idor", evidence=["programmes/demo/NOPE.md"]), "does not exist"),
        ):
            base = dict(repo=tmp, programme="demo", host="a.example", klass="idor", title="t", lane="l",
                        evidence=[ev])
            base.update(kwargs)
            try:
                with redirect_stdout(io.StringIO()):
                    cmd_write(argparse.Namespace(**base))
                case("write refuses: %s" % want, False, "it did not refuse")
            except SystemExit as exc:
                case("write refuses: %s" % want, want in str(exc), str(exc)[:70])
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)

    bad = [c for c in cases if not c[1]]
    for name, ok, detail in cases:
        print("  %-4s %s%s" % ("PASS" if ok else "FAIL", name, ("  (%s)" % detail) if detail and not ok else ""))
    print("findings-memory prove: %d case(s), %d failed" % (len(cases), len(bad)))
    return 1 if bad else 0


def cmd_gate(a) -> int:
    """The gate: prove the merge on planted cases, then judge the tree that is actually there."""
    rc = prove()
    print()
    rc2 = cmd_check(a)
    return 1 if (rc or rc2) else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("write")
    w.add_argument("--repo", default=".")
    w.add_argument("--programme", required=True)
    w.add_argument("--host", required=True)
    w.add_argument("--class", dest="klass", required=True)
    w.add_argument("--title", default="")
    w.add_argument("--lane", required=True)
    w.add_argument("--evidence", action="append", default=[])
    w.set_defaults(fn=cmd_write)
    s = sub.add_parser("show")
    s.add_argument("--repo", default=".")
    s.add_argument("--programme", required=True)
    s.set_defaults(fn=cmd_show)
    c = sub.add_parser("check")
    c.add_argument("--repo", default=".")
    c.set_defaults(fn=cmd_check)
    p = sub.add_parser("prove")
    p.set_defaults(fn=lambda a: prove())
    g = sub.add_parser("gate", help="planted cases first, then the real tree")
    g.add_argument("--repo", default=".")
    g.set_defaults(fn=cmd_gate)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())

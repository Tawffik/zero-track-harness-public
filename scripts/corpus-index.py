#!/usr/bin/env python3
"""corpus-index.py - index a directory tree into SQLite FTS5 and query it.

Two modes:
  corpus-index.py build  <dir> <index.db> [--ext .js,.html] [--max-bytes N]
  corpus-index.py query  <index.db> <fts5-query> [--limit N]
  corpus-index.py stat   <index.db>

Why: SQLite FTS5 gives ranked full-text search with phrase, NEAR and prefix
queries over a corpus far larger than grep can hold in one pass, and the index
is a single portable file you can ship with a report.
"""
import argparse
import os
import sqlite3
import sys

DEFAULT_EXT = ".js,.mjs,.ts,.json,.html,.htm,.txt,.md,.xml,.yml,.yaml,.py,.php,.go,.java,.rb,.css,.map,.log,.csv,.conf,.ini,.env"


def build(src, db, exts, max_bytes):
    if os.path.exists(db):
        os.remove(db)
    con = sqlite3.connect(db)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("CREATE VIRTUAL TABLE docs USING fts5(path, body, tokenize='unicode61')")
    want = tuple(e.strip().lower() for e in exts.split(",") if e.strip())
    n = skipped = 0
    for root, dirs, files in os.walk(src):
        for f in files:
            p = os.path.join(root, f)
            if not p.lower().endswith(want):
                continue
            try:
                if os.path.getsize(p) > max_bytes:
                    skipped += 1
                    continue
                with open(p, "r", encoding="utf-8", errors="replace") as fh:
                    body = fh.read()
            except OSError:
                skipped += 1
                continue
            con.execute("INSERT INTO docs(path, body) VALUES (?, ?)", (p, body))
            n += 1
    con.commit()
    con.execute("INSERT INTO docs(docs) VALUES('optimize')")
    con.commit()
    print(f"indexed {n} files into {db} ({skipped} skipped: too large or unreadable)")
    con.close()


def query(db, q, limit):
    con = sqlite3.connect(db)
    rows = con.execute(
        "SELECT path, snippet(docs, 1, '[', ']', ' ... ', 12) AS snip, rank "
        "FROM docs WHERE docs MATCH ? ORDER BY rank LIMIT ?", (q, limit)
    ).fetchall()
    for path, snip, rank in rows:
        print(f"{path}  (bm25 {rank:.3f})\n    {snip}")
    print(f"-- {len(rows)} hits", file=sys.stderr)


def stat(db):
    con = sqlite3.connect(db)
    n = con.execute("SELECT count(*) FROM docs").fetchone()[0]
    size = os.path.getsize(db)
    print(f"{db}: {n} documents, {size} bytes")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("src")
    b.add_argument("db")
    b.add_argument("--ext", default=DEFAULT_EXT)
    b.add_argument("--max-bytes", type=int, default=8 * 1024 * 1024)
    q = sub.add_parser("query")
    q.add_argument("db")
    q.add_argument("query")
    q.add_argument("--limit", type=int, default=20)
    s = sub.add_parser("stat")
    s.add_argument("db")
    a = ap.parse_args()
    if a.cmd == "build":
        build(a.src, a.db, a.ext, a.max_bytes)
    elif a.cmd == "query":
        query(a.db, a.query, a.limit)
    else:
        stat(a.db)


if __name__ == "__main__":
    main()

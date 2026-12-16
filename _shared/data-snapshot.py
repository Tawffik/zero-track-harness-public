#!/usr/bin/env python3
"""data-snapshot.py - keep history of our own records, and say what changed.

Every number the estate prints is recomputed from the repo on each push. That is
right for measures and wrong for anything that needs history: "what did this look
like last week" is otherwise a git archaeology session.

This appends one dated snapshot of the observation database to a single sqlite
file, then answers the only question that needs history: what is new, and what
disappeared, since the previous snapshot.

Runs in the tools box, because it needs the `tools` CLI. Stdlib only.

    python3 data-snapshot.py --db /tmp/estate.sqlite              # snapshot
    python3 data-snapshot.py --db /tmp/estate.sqlite --report     # what changed
    python3 data-snapshot.py --db /tmp/estate.sqlite --datasets emails,attachments

The db is written where you point it. To keep it, copy it out the same session:

    tools workspace put --path /tmp/estate.sqlite

Datasets and their key column are in DATASETS below; add one line to add a table.
"""

import argparse
import json
import os
import sqlite3
import subprocess
import sys
import time

# name -> (key column, SQL). The key is what identifies a row across snapshots.
DATASETS = {
    "emails": ("message_id",
        "SELECT e.message_id, e.from_address, e.subject, e.sent_at, e.attachment_count, e.intent "
        "FROM emails e ORDER BY e.sent_at"),
    "attachments": ("filename",
        "SELECT a.filename, a.mime_type, a.byte_size, o.external_id "
        "FROM attachments a JOIN observations o ON o.id = a.observation_id"),
    "calendar": ("event_id",
        "SELECT event_id, organizer, status, starts_at, ends_at FROM calendar_events"),
    "messages": ("message_id",
        "SELECT message_id, service, from_handle, ts FROM phone_messages WHERE kind = 'message'"),
}


def query(sql):
    """Run one read-only statement through the tools CLI and return (columns, rows)."""
    out = subprocess.run(
        ["tools", "observations", "sql", "--json", "--query", sql],
        capture_output=True, text=True, timeout=120)
    if out.returncode != 0:
        raise RuntimeError((out.stderr or out.stdout).strip()[:400])
    payload = json.loads(out.stdout)
    return payload["columns"], payload["rows"]


def ensure(con, table, columns):
    cols = ", ".join('"%s" TEXT' % c for c in columns)
    con.execute('CREATE TABLE IF NOT EXISTS "%s" (snapshot_id INTEGER, taken_at TEXT, %s)' % (table, cols))
    con.execute('CREATE INDEX IF NOT EXISTS "ix_%s_snap" ON "%s" (snapshot_id)' % (table, table))


def snapshot(con, names, taken_at):
    sid = int(time.time())
    for name in names:
        key, sql = DATASETS[name]
        columns, rows = query(sql)
        ensure(con, name, columns)
        con.executemany(
            'INSERT INTO "%s" (snapshot_id, taken_at, %s) VALUES (?,?,%s)'
            % (name, ", ".join('"%s"' % c for c in columns), ",".join("?" * len(columns))),
            [(sid, taken_at) + tuple(r) for r in rows])
        print("%-12s %5d rows  (key: %s)" % (name, len(rows), key))
    con.commit()
    return sid


def report(con, names):
    rows = con.execute("SELECT DISTINCT snapshot_id, taken_at FROM emails ORDER BY snapshot_id DESC LIMIT 2").fetchall()
    if len(rows) < 2:
        print("only one snapshot so far: nothing to compare yet")
        return 1
    (new_sid, new_at), (old_sid, old_at) = rows
    print("comparing %s -> %s\n" % (old_at, new_at))
    for name in names:
        key, _ = DATASETS[name]
        q = lambda sid: {r[0] for r in con.execute('SELECT "%s" FROM "%s" WHERE snapshot_id=?' % (key, name), (sid,))}
        old, new = q(old_sid), q(new_sid)
        print("%-12s %5d -> %5d   +%d new, -%d gone" % (name, len(old), len(new), len(new - old), len(old - new)))
        for k in sorted(new - old)[:5]:
            print("             + %s" % k)
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True, help="sqlite file to append to")
    ap.add_argument("--datasets", default=",".join(DATASETS), help="comma list: " + ",".join(DATASETS))
    ap.add_argument("--report", action="store_true", help="compare the last two snapshots instead of taking one")
    a = ap.parse_args()
    names = [n.strip() for n in a.datasets.split(",") if n.strip()]
    bad = [n for n in names if n not in DATASETS]
    if bad:
        sys.exit("unknown dataset(s): %s. known: %s" % (",".join(bad), ",".join(DATASETS)))
    con = sqlite3.connect(a.db)
    if a.report:
        sys.exit(report(con, names))
    taken_at = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    sid = snapshot(con, names, taken_at)
    print("\nsnapshot %d at %s -> %s (%d bytes)" % (sid, taken_at, a.db, os.path.getsize(a.db)))


if __name__ == "__main__":
    main()

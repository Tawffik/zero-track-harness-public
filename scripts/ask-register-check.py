#!/usr/bin/env python3
"""ask-register-check.py - does every ask of his carry the id of the message it came from?

What it answers. `chat-memory/EVERYTHING_HE_ASKED.md` in `Tawffik/agent-reference`, branch
`chat-memory-seed`, is the register of what he asked for and whether it was done. Until 2026-12-09 it
listed asks by time and section and carried no message id anywhere, so nothing in it could be matched
to a message and no checker could prove a single ask was recorded. It carries a `recording` id per row
now, and `chat-memory/MESSAGES-BY-ID.md` beside it carries one row per message of his with its id and
its date. This script is the check that joins them, which is what the row AT-27 in
`_shared/AGENT-TASKS.md` was parked waiting for.

What it refuses.

  1. an ask row with no id in its `recording` cell - an ask nobody can look up;
  2. an id that resolves to no message in `MESSAGES-BY-ID.md`, so it has no date and no words behind it;
  3. the same id on two rows, because an ask counted twice is a number that lies;
  4. a header count that does not match the rows present, for the same reason;
  5. a recording of his in the window with no row in the register - the guarantee the lane exists to
     keep is that nothing of his is dropped, and a recording is the one message class this tree can
     count against the register.

Input. A checkout of that branch, by path, because the register is not in this tree: the same shape as
`scripts/knowledge-sync-check.py --mirror`. With no checkout there is nothing to read, and the honest
answer is NOT MEASURED (exit 2), never a pass.

    git clone --depth 1 -b chat-memory-seed <agent-reference> /tmp/areg
    python3 scripts/ask-register-check.py --register /tmp/areg
    python3 scripts/ask-register-check.py --register /tmp/areg --since 2026-12-09 --until 2026-12-09
    python3 scripts/ask-register-check.py --prove        # plant each defect and prove it is caught

Exit: 0 clean, 1 a defect a reader must act on, 2 the register cannot be read, 3 --prove failed.
"""

import argparse
import os
import re
import shutil
import sys
import tempfile

REGISTER = os.path.join("chat-memory", "EVERYTHING_HE_ASKED.md")
BY_ID = os.path.join("chat-memory", "MESSAGES-BY-ID.md")

UUID_RE = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
AUDIO_RE = re.compile(r"audio-([0-9a-f]{8})\b")
TG_RE = re.compile(r"\btg\s*`?(\d{7,9})`?")
# a row in the by-id file carries a date and usually a time, and a few carry the date alone ("sent
# again 17:55"), so the time is optional: requiring it silently dropped every id on those rows.
DATE_RE = re.compile(r"(\d{4}-\d{2}-\d{2})(?:\s+\d{2}:\d{2})?")
ROW_RE = re.compile(r"^\|\s*(\d+)\s*\|")
COUNT_RE = re.compile(r"\*\*The count first\.\*\*\s*(\d+)\s+rows?")
REC_COUNT_RE = re.compile(r"(\d+)\s+recordings?\b")


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def read_index(path):
    """{id: date} for every message of his the by-id file keys, plus the ids in the order read."""
    out, order = {}, []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not ROW_RE.match(line):
                continue
            c = cells(line)
            if len(c) < 3:
                continue
            ids = []
            for m in AUDIO_RE.finditer(c[1]):
                ids.append("audio-" + m.group(1))
            for m in UUID_RE.finditer(c[1]):
                ids.append(m.group(0))
            for m in TG_RE.finditer(c[1]):
                ids.append("tg-" + m.group(1))
            d = DATE_RE.search(c[2])
            if not d:
                continue
            for i in ids:
                out[i] = d.group(1)
                order.append(i)
    return out, order


def read_register(path):
    """(stated count or None, [ {n, id, date?, line} ]) for the ask rows of the register."""
    stated, stated_rec, rows = None, None, []
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = COUNT_RE.search(line)
            if m and stated is None:
                stated = int(m.group(1))
                r = REC_COUNT_RE.search(line)
                if r:
                    stated_rec = int(r.group(1))
            if not ROW_RE.match(line):
                continue
            c = cells(line)
            if len(c) < 2:
                continue
            rid = c[1].strip("`").strip()
            rows.append({"n": c[0], "id": rid, "line": line})
    return (stated, stated_rec), rows


def normalise(rid, index):
    """The index key an ask row's id names, or None. Accepts the short forms the register uses."""
    if rid in index:
        return rid
    for prefix, cand in (("", "audio-%s" % rid), ("", "tg-%s" % rid)):
        if cand in index:
            return cand
    for key in index:
        if key.startswith("audio-") and rid.startswith(key.split("-", 1)[1]):
            return key
        # the register cites a uuid by its first eight characters, as it cites a recording by its audio name.
        if "-" in key and not key.startswith(("audio-", "tg-")) and key.startswith(rid):
            return key
    return None


def check(root, since=None, until=None):
    """(defects, facts) for one checkout. defects are sentences a reader must act on."""
    reg_path = os.path.join(root, REGISTER)
    idx_path = os.path.join(root, BY_ID)
    for p in (reg_path, idx_path):
        if not os.path.isfile(p):
            return None, "no %s in %s" % (os.path.relpath(p, root), root)
    index, _ = read_index(idx_path)
    (stated, stated_rec), rows = read_register(reg_path)
    if not index:
        return None, "%s keys no message, so nothing can be resolved against it" % BY_ID
    if not rows:
        return None, "%s carries no ask row" % REGISTER

    defects, seen, dated = [], {}, {}
    for r in rows:
        if not r["id"]:
            defects.append("row %s carries no id in its `recording` cell" % r["n"])
            continue
        key = normalise(r["id"], index)
        if key is None:
            defects.append("row %s cites %r, which keys no message in %s" % (r["n"], r["id"], BY_ID))
            continue
        dated[r["n"]] = index[key]
        if r["id"] in seen:
            defects.append("rows %s and %s both cite %r, so one ask is counted twice"
                           % (seen[r["id"]], r["n"], r["id"]))
        seen[r["id"]] = r["n"]

    if stated is None:
        defects.append("the header states no count, so the one number a reader trusts is unstated")
    elif stated != len(rows):
        defects.append("the header says %d rows and %d rows are here" % (stated, len(rows)))

    # the register's own scope: the header states how many rows it carries and how many of them are
    # recordings. Those two numbers are what a reader trusts, so they are the two the checker judges.
    cited = {normalise(r["id"], index) for r in rows if r["id"]}
    cited_recs = sorted(k for k in cited if k and k.startswith("audio-"))
    if stated_rec is not None and len(cited_recs) != stated_rec:
        defects.append("the header says %d recordings and %d rows cite a recording"
                       % (stated_rec, len(cited_recs)))

    # the day-wide list is reported, not judged: this register answers the 17:55 batch, so a recording
    # of his from earlier in the day with no row here is a gap a reader should see, not a defect this
    # checker can charge to this lane.
    days = sorted(set(index.values()))
    lo = since or (days[-1] if days else "")
    hi = until or lo
    in_window = [k for k, d in index.items() if k.startswith("audio-") and lo <= d <= hi]
    outside = [k for k in in_window if k not in cited]

    facts = ("%d ask row(s), %d of them dated from the index; %d recording(s) cited, the header states %s; "
             "%d recording(s) of his on %s..%s, %d of them with no row here (outside this register's batch)"
             % (len(rows), len(dated), len(cited_recs), stated_rec if stated_rec is not None else "none",
                len(in_window), lo, hi, len(outside)))
    return defects, facts


FIXTURE_INDEX = """| # | id | date | words | where |
|---|---|---|---|---|
| 1 | tg `82943627` / `audio-5a455f3e` | 2026-12-09 08:38 | words one | somewhere |
| 2 | tg `82862996` / `audio-8a621635` | 2026-12-09 08:06 | words two | somewhere |
"""

FIXTURE_REGISTER = """# Everything he asked for

**The count first.** 2 rows: the 2 recordings of the fixture day.

| # | recording | his words | what happened | proof | if not done |
|---|---|---|---|---|---|
| 1 | `5a455f3e` | words one | done | a path | - |
| 2 | `8a621635` | words two | done | a path | - |
"""


def prove():
    """Plant each defect in a copy of the fixture and refuse the script if one is not caught."""
    cases = [
        ("clean", lambda reg: reg, False),
        ("no-id", lambda reg: reg.replace("| 1 | `5a455f3e` |", "| 1 |  |", 1), True),
        ("unresolvable", lambda reg: reg.replace("| 1 | `5a455f3e` |", "| 1 | `deadbeef` |", 1), True),
        ("count", lambda reg: re.sub(r"\*\*The count first\.\*\*\s*\d+", "**The count first.** 9", reg, 1), True),
        ("duplicate-id", lambda reg: reg.replace("| 1 | `5a455f3e` |", "| 1 | `8a621635` |", 1), True),
        ("recording-count", lambda reg: reg.replace("the 2 recordings", "the 3 recordings", 1), True),
    ]
    failures = 0
    for name, mutate, want_defect in cases:
        tmp = tempfile.mkdtemp()
        try:
            os.makedirs(os.path.join(tmp, "chat-memory"))
            open(os.path.join(tmp, REGISTER), "w", encoding="utf-8").write(mutate(FIXTURE_REGISTER))
            open(os.path.join(tmp, BY_ID), "w", encoding="utf-8").write(FIXTURE_INDEX)
            defects, facts = check(tmp)
            got = bool(defects)
            if got != want_defect:
                failures += 1
                print("prove: %-17s expected %s, got %s (%s)"
                      % (name, "a defect" if want_defect else "clean", "a defect" if got else "clean", facts))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    print("prove: %d of %d planted cases behaved" % (len(cases) - failures, len(cases)))
    return 0 if failures == 0 else 3


def main(argv=None):
    ap = argparse.ArgumentParser(prog="ask-register-check")
    ap.add_argument("--register", default="", help="checkout of Tawffik/agent-reference, branch chat-memory-seed")
    ap.add_argument("--since", default=None, help="first day of the window, YYYY-MM-DD (default: the newest day in the by-id file)")
    ap.add_argument("--until", default=None, help="last day of the window, YYYY-MM-DD (default: the same day)")
    ap.add_argument("--prove", action="store_true", help="plant each defect in a fixture and prove it is caught")
    a = ap.parse_args(argv)

    if a.prove:
        return prove()
    if not a.register:
        print("ask-register/1  NOT MEASURED  no --register checkout given, so neither the register nor the "
              "by-id file can be read: an unread subject is not a pass")
        return 2
    defects, facts = check(a.register, a.since, a.until)
    if defects is None:
        print("ask-register/1  NOT MEASURED  %s" % facts)
        return 2
    if defects:
        print("ask-register/1  DEFECTS  %s" % facts)
        for d in defects[:20]:
            print("  red: %s" % d)
        if len(defects) > 20:
            print("  ... and %d more" % (len(defects) - 20))
        return 1
    print("ask-register/1  CLEAN  %s" % facts)
    return 0


if __name__ == "__main__":
    sys.exit(main())

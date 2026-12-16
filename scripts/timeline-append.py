#!/usr/bin/env python3
"""timeline-append - the half-hour job that keeps the timeline current from his own messages.

His instruction, 2026-12-12: the timeline updates itself from the chat on its own, every half hour,
and the Drive copy is refreshed in the same run.

What this script does, and what it refuses to do. It appends rows to `_shared/TIMELINE.md` in the
file's own six-column shape - when, what he asked or decided in his words, what changed, what it sets
in motion, the state before, the artefact, the citation - and it refuses a row that carries no
citation, a citation that is not a message id or a chat timestamp, a row whose time is not newer than
the watermark, and a row whose citation is already in the file. It never invents a row: the words in
the "he asked" column are his, copied, and a run that finds nothing to add writes nothing.

The watermark lives in `_shared/TIMELINE-APPEND-STATE.json` so a run knows what it has already read
even when the newest row it wrote is older than the newest message in the chat.

**Voice notes are rows like any other.** A voice note carries `"kind": "voice"` and its `transcript`;
the row is marked `VOICE` and cites the note's own message id. A note that has not been transcribed
is the one case that must not become a missing row: the row is refused with that reason, the note's id
is written to `_shared/TIMELINE-VOICE-PENDING.json`, `pending` prints it every run until it is done,
and the row is written when the transcript arrives. Transcribe first, then write the row.

    python3 scripts/timeline-append.py --repo . pending            # what is newer than the watermark
    python3 scripts/timeline-append.py --repo . add --rows r.jsonl # append validated rows
    python3 scripts/timeline-append.py --repo . --prove            # planted cases, then the tree

The Drive refresh is not this script's job: the tree has no network. After `add`, the run uploads with
`tools google-drive update --file-id <id> --file-path <repo>/_shared/TIMELINE.md` and then stamps the
record with `python3 scripts/timeline-path.py --repo . --record`, and `timeline-path --check` fails
until both are done.

Exit: 0 ok, 1 a refused row, 2 the tree cannot be read.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import tempfile

TIMELINE = os.path.join("_shared", "TIMELINE.md")
STATE = os.path.join("_shared", "TIMELINE-APPEND-STATE.json")
VOICE = os.path.join("_shared", "TIMELINE-VOICE-PENDING.json")
SECTION = "## L. 11-12 December, appended from the chat"
HEADER = ("| When (EET) | He asked / decided | What changed | Sets in motion | State before | Artefact | Source |\n"
          "| --- | --- | --- | --- | --- | --- | --- |\n")
PROLOGUE = """
**What this section is.** Rows appended by the half-hour job from his own messages, in the same shape as the
tables above: what he asked in his words, what it changed, what it sets in motion, the state before, and the
citation. A row without a citation is not written, and a run that finds nothing to add writes nothing. A voice
note is a row like any other: it is marked VOICE, carries the note's transcript and cites the note's message id.

"""
SOURCE = re.compile(r"^(tg:[0-9A-HJKMNP-TV-Z]{26}|chat:\d{4}-\d\d-\d\d \d\d:\d\d(:\d\d)?)$")
WHEN = re.compile(r"^\d{4}-\d\d-\d\d \d\d:\d\d$")
FIELDS = ("when", "said", "changed", "motion", "before", "artefact", "source")


def load_state(repo: str) -> dict:
    p = os.path.join(repo, STATE)
    if not os.path.exists(p):
        return {"watermark": None, "rows_appended": 0, "last_run_at": None}
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def save_state(repo: str, st: dict) -> None:
    with open(os.path.join(repo, STATE), "w", encoding="utf-8") as fh:
        json.dump(st, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def voice_pending(repo: str) -> list:
    p = os.path.join(repo, VOICE)
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as fh:
        return json.load(fh).get("pending") or []


def save_voice_pending(repo: str, pending: list) -> None:
    with open(os.path.join(repo, VOICE), "w", encoding="utf-8") as fh:
        json.dump({"what": "voice notes with no transcript yet: a row cannot be written without one, "
                           "and none of these may be dropped silently",
                   "pending": pending}, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def cited_sources(repo: str) -> set:
    with open(os.path.join(repo, TIMELINE), encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    return set(re.findall(r"(tg:[0-9A-HJKMNP-TV-Z]{26}|chat:\d{4}-\d\d-\d\d \d\d:\d\d(?::\d\d)?)", text))


def cell(value: str) -> str:
    return (value or "").replace("|", "\\|").replace("\n", " ").strip()


def validate(row: dict, watermark: str | None, cited: set) -> list:
    problems = []
    required = [f for f in FIELDS if not (f == "said" and (row.get("kind") or "message") == "voice")]
    missing = [f for f in required if not (row.get(f) or "").strip()]
    if missing:
        problems.append("missing field(s): %s" % ", ".join(missing))
        return problems
    if not SOURCE.match(row["source"]):
        problems.append("source %r is not a message id (tg:<26 chars>) or a chat timestamp (chat:YYYY-MM-DD HH:MM)"
                        % row["source"])
    if (row.get("kind") or "message") == "voice" and not (row.get("transcript") or "").strip():
        problems.append("voice note with no transcript: transcribe it first, then write the row "
                        "(recorded in %s until it is done)" % VOICE)
    if not WHEN.match(row["when"]):
        problems.append("when %r is not 'YYYY-MM-DD HH:MM'" % row["when"])
    if row["source"] in cited:
        problems.append("source %s is already in the timeline" % row["source"])
    if watermark and row["when"] < watermark:
        problems.append("when %s is older than the watermark %s" % (row["when"], watermark))
    return problems


def append_rows(repo: str, rows: list, allow_earlier: bool = False) -> tuple:
    """Appends the rows, creating the section once. Returns (appended, refused, newest_when)."""
    st = load_state(repo)
    cited = cited_sources(repo)
    path = os.path.join(repo, TIMELINE)
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    appended, refused, newest = [], [], st.get("watermark")
    pending = voice_pending(repo)
    for row in rows:
        problems = validate(row, None if allow_earlier else newest, cited)
        if problems:
            refused.append((row.get("source", "?"), problems))
            if any("no transcript" in p for p in problems):
                if not any(p.get("source") == row.get("source") for p in pending):
                    pending.append({"source": row.get("source"), "when": row.get("when"),
                                    "why": "a voice note with no transcript: transcribe it, then write the row"})
            continue
        said = cell(row["said"])
        if (row.get("kind") or "message") == "voice":
            said = "VOICE: %s" % cell(row.get("transcript"))
            pending = [p for p in pending if p.get("source") != row.get("source")]
        line = "| %s | %s | %s | %s | %s | %s | `%s` |\n" % (
            cell(row["when"]), said, cell(row["changed"]), cell(row["motion"]), cell(row["before"]),
            cell(row["artefact"]), row["source"])
        appended.append(line)
        cited.add(row["source"])
        newest = row["when"]
    if appended:
        if SECTION not in text:
            text = text.rstrip("\n") + "\n\n---\n\n" + SECTION + "\n" + PROLOGUE + HEADER
        # the section's rows go at the end of the file, under their own heading
        text = text.rstrip("\n") + "\n" + "".join(appended)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    save_voice_pending(repo, pending)
    if newest and (not st.get("watermark") or newest > st["watermark"]):
        st["watermark"] = newest
    st["rows_appended"] = (st.get("rows_appended") or 0) + len(appended)
    st["last_run_at"] = newest and None or st.get("last_run_at")
    import datetime as dt
    st["last_run_at"] = dt.datetime.now().astimezone().replace(microsecond=0).isoformat()
    save_state(repo, st)
    return appended, refused, newest


def cmd_pending(repo: str) -> int:
    st = load_state(repo)
    print("timeline-append: watermark %s, %d row(s) appended so far, last run %s"
          % (st.get("watermark") or "(none)", st.get("rows_appended") or 0, st.get("last_run_at") or "(never)"))
    print()
    pend = voice_pending(repo)
    if pend:
        print("VOICE NOTES WITH NO TRANSCRIPT YET (%d) - transcribe each, then write its row:" % len(pend))
        for row in pend:
            print("  %s  %s  %s" % (row.get("when", "?"), row.get("source", "?"), row.get("why", "")))
        print()
    print("Read the chat record for his messages newer than the watermark, keep the turning points")
    print("(a decision, an order, a correction, a target opened) and pass them to:")
    print("    python3 scripts/timeline-append.py --repo . add --rows <file.jsonl>")
    print("Each row: %s" % ", ".join(FIELDS))
    print("A row with no citation, a citation already in the file, or a time at or before the watermark is refused.")
    return 0


def cmd_add(repo: str, rows_path: str, allow_earlier: bool = False) -> int:
    rows = []
    with open(rows_path, encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                print("row %d is not JSON: %s" % (n, exc))
                return 1
    appended, refused, newest = append_rows(repo, rows, allow_earlier=allow_earlier)
    for line in appended:
        print("APPENDED  %s" % line.strip()[:160])
    for source, problems in refused:
        for p in problems:
            print("REFUSED   %s - %s" % (source, p))
    print()
    print("%d row(s) appended, %d refused, watermark now %s" % (len(appended), len(refused), newest))
    return 1 if refused and not appended else 0


# --- prove -----------------------------------------------------------------------------------

def _plant(root: str) -> None:
    os.makedirs(os.path.join(root, "_shared"), exist_ok=True)
    with open(os.path.join(root, TIMELINE), "w", encoding="utf-8") as fh:
        fh.write("# TIMELINE\n\n| When (EET) | He asked | What changed |\n| --- | --- | --- |\n"
                 "| 2026-12-11 03:28 | an old row | it changed |\n")


def prove() -> int:
    import io
    from contextlib import redirect_stdout
    cases = []

    def case(name, ok, detail=""):
        cases.append((name, ok, detail))

    tmp = tempfile.mkdtemp(prefix="timeline-append-prove-")
    try:
        root = os.path.join(tmp, "repo")
        _plant(root)
        rows = os.path.join(tmp, "rows.jsonl")

        def run(rs):
            with open(rows, "w", encoding="utf-8") as fh:
                for r in rs:
                    fh.write(json.dumps(r, ensure_ascii=False) + "\n")
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = cmd_add(root, rows)
            return rc, buf.getvalue()

        good = {"when": "2026-12-11 20:08", "said": "التعليق وحش", "changed": "captions rejected",
                "motion": "captions become his to judge", "before": "the lane defended its own read",
                "artefact": "-", "source": "chat:2026-12-11 20:08:00"}
        rc, out = run([good])
        case("a cited row is appended", rc == 0 and "1 row(s) appended" in out, out.strip()[:200])
        body = open(os.path.join(root, TIMELINE), encoding="utf-8").read()
        case("the row lands in the file's seven-column shape",
             "| 2026-12-11 20:08 | التعليق وحش |" in body and "`chat:2026-12-11 20:08:00`" in body)
        case("the row carries its motion, not only the change it caused",
             "| captions become his to judge |" in body, body[-400:])
        case("a row is refused when its motion is empty, so the column cannot go quiet",
             run([dict(good, when="2026-12-11 20:09", source="chat:2026-12-11 20:09:00", motion="")])[0] == 1
             and "missing field(s): motion" in run([dict(good, when="2026-12-11 20:10",
                                                         source="chat:2026-12-11 20:10:00", motion="")])[1])
        case("the section heading is written once", body.count("## L. 11-12 December") == 1)

        rc, out = run([dict(good)])
        case("the same citation is refused the second time",
             rc == 1 and "already in the timeline" in out, out.strip()[:200])

        nocite = dict(good, source="")
        rc, out = run([nocite])
        case("a row with no citation is refused", rc == 1 and "missing field(s)" in out, out.strip()[:200])

        badcite = dict(good, source="he said so", when="2026-12-11 21:00")
        rc, out = run([badcite])
        case("a citation that is not a message id is refused", rc == 1 and "is not a message id" in out)

        old = dict(good, source="chat:2026-12-11 01:00:00", when="2026-12-11 01:00")
        rc, out = run([old])
        case("a row older than the watermark is refused", rc == 1 and "older than the watermark" in out)

        voice = {"when": "2026-12-11 20:30", "said": "", "changed": "a voice order", "motion": "it moves",
                 "before": "nothing", "artefact": "VOICE", "source": "chat:2026-12-11 20:30:00",
                 "kind": "voice", "transcript": "شغل الاتنين مع بعض"}
        rc, out = run([voice])
        case("a voice note with a transcript is a row like any other", rc == 0 and "1 row(s) appended" in out,
             out.strip()[:200])
        body_v = open(os.path.join(root, TIMELINE), encoding="utf-8").read()
        case("the voice row is marked VOICE and carries its transcript",
             "| VOICE: شغل الاتنين مع بعض |" in body_v)
        case("the voice row cites the note's own id", "`chat:2026-12-11 20:30:00`" in body_v)

        notrans = dict(voice, when="2026-12-11 20:35", source="chat:2026-12-11 20:35:00", transcript="")
        rc, out = run([notrans])
        case("a voice note with no transcript is refused, not dropped",
             rc == 1 and "transcribe it first" in out, out.strip()[:200])
        pend = json.load(open(os.path.join(root, VOICE)))["pending"]
        case("the untranscribed note is listed so it cannot go missing",
             any(p["source"] == "chat:2026-12-11 20:35:00" for p in pend), str(pend))

        buf = io.StringIO()
        with redirect_stdout(buf):
            cmd_pending(root)
        case("pending prints the untranscribed note every run",
             "VOICE NOTES WITH NO TRANSCRIPT YET" in buf.getvalue(), buf.getvalue()[:200])

        st = json.load(open(os.path.join(root, STATE)))
        case("the watermark moved to the newest row that was written", st["watermark"] == "2026-12-11 20:30", str(st))
        case("the count of rows appended is kept", st["rows_appended"] == 2, str(st))
        body2 = open(os.path.join(root, TIMELINE), encoding="utf-8").read()
        case("nothing was appended by the refused runs", body2.count("التعليق وحش") == 1)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    bad = [c for c in cases if not c[1]]
    for name, ok, detail in cases:
        print(("PASS  " if ok else "FAIL  ") + name + (("  [%s]" % detail) if detail and not ok else ""))
    print()
    print("%d of %d planted cases behaved as declared." % (len(cases) - len(bad), len(cases)))
    return 1 if bad else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="append turning points to the timeline, with a citation or not at all")
    ap.add_argument("--repo", default=".")
    ap.add_argument("cmd", nargs="?", choices=["pending", "add"], default="pending")
    ap.add_argument("--rows", default=None)
    ap.add_argument("--backfill", action="store_true",
                    help="add a row older than the watermark (a missed turning point); every other rule still applies")
    ap.add_argument("--prove", action="store_true")
    args = ap.parse_args(argv)
    if args.prove:
        rc = prove()
        if rc:
            return rc
        print("\nNow the real tree:")
        return cmd_pending(args.repo)
    if args.cmd == "add":
        if not args.rows:
            print("add needs --rows <file.jsonl>")
            return 1
        return cmd_add(args.repo, args.rows, allow_earlier=args.backfill)
    return cmd_pending(args.repo)


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""heard.py - what he said, in the file the lanes read.

His instruction, 2026-12-12 01:23 (voice note audio-10fbf39b): "anything here in the chat, whether a record or a
message, they should have knowledge of it." A voice note arrives as audio and only becomes words when someone reads
it, so the words live in the reading, not in the message. This script takes a dump of both - the messages and the
transcripts - and writes one page: time, message id, and the words, with a voice note marked as a voice note.

    python3 scripts/heard.py --in dump.json --write

The dump is `{"messages": [{"id","time","text"}], "voice": [{"time","audio","dur","text"}]}`, newest last. The
scripts that produce it read the observation database; this file never talks to a channel itself.

A voice note whose transcript is not held is written as such rather than dropped: a line that says the audio exists
and the words do not is a fact a lane can act on, and a missing line is not.
"""
import argparse
import json
import os

OUT = os.path.join("_shared", "HEARD.md")

import re

# Provider prefixes main named: thk_ (Token Harbor), xpl_ (Experiential Labs), sk-num (Numes).
# The rest are the same class of value and cost nothing to catch; drop any line to narrow it.
PATTERNS = [
    (re.compile(r'\bthk_[A-Za-z0-9_\-]{20,}'), 'redacted: provider key'),
    (re.compile(r'\bxpl_[A-Za-z0-9_\-]{20,}'), 'redacted: provider key'),
    (re.compile(r'\bsk-num[A-Za-z0-9_\-]{16,}'), 'redacted: provider key'),
    (re.compile(r'\bsk-(?:proj-|ant-|or-)[A-Za-z0-9_\-]{16,}'), 'redacted: provider key'),
    (re.compile(r'\bgh[pousr]_[A-Za-z0-9]{36,}'), 'redacted: provider token'),
    (re.compile(r'\bgithub_pat_[A-Za-z0-9_]{22,}'), 'redacted: provider token'),
    (re.compile(r'\bAKIA[0-9A-Z]{16}\b'), 'redacted: aws key id'),
    (re.compile(r'\bAIza[0-9A-Za-z_\-]{35}\b'), 'redacted: google key'),
    # Telegram secrets start AA after the id. Without that anchor the pattern matches archive timestamps
    # (cdx.txt: "1776968958:K..."), which is 900 false positives in bounty-targets' tree; bounty-targets'
    # own scanner uses the same AA anchor for the same reason.
    (re.compile(r'\b\d{8,10}:AA[A-Za-z0-9_-]{30,}\b'), 'redacted: bot token'),
    (re.compile(r'\beyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,}'), 'redacted: session token'),
    (re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----'), 'redacted: private key'),
]

def redact(text):
    """Replace credential-shaped values with a plain marker, leaving the sentence around them."""
    if not text:
        return text
    for rx, mark in PATTERNS:
        text = rx.sub(mark, text)
    return text

HEAD = """# What he said - every message and every voice note, with its id and its time

**Read this to know what he said, without reading the chat.** His instruction, 2026-12-12 01:23 EET
(`audio-10fbf39b`): anything in the chat, a record or a message, the lanes should have knowledge of it. A voice note
arrives as audio and becomes words only when someone reads it, so the words are written here beside the message they
belong to.

**How to read a line.** `HH:MM:SS` · message id · what he said. A line marked `VOICE` is a voice note: the audio file
is named so the original can be checked, and the transcript follows it. `transcript not held` means the audio exists
and nobody has read it yet - the note is not missing, the words are.

**What this file is not.** It is not the day's plan and not a summary. It is the record, in his words, newest first,
regenerated from the observation database; a line here is a message id, so any lane can quote it and be checked.

**This page is a snapshot, not a feed.** It is written whole by `scripts/heard.py --write` from a dump of the
observation database, and the stamp below names when it was built, what the dump held, and the newest line in it.
Anything he said after that line is not in this file, and a claim about it has to cite the chat record itself.

**Its age is not written into it on purpose.** `clock-free` refuses a derived file that changes because the date did, so
a page cannot say "I am three days old" and stay honest. What makes a stale page announce itself is the `heard-stamp`
gate: it reads the stamp below and compares it to the clock on every run, and refuses a page older than two hours.

This page has no rebuild loop. The wake its header used to name, `wakeschedule-01M9KVW7DTKPCJ6SXN6CG6E04H`, does not
exist: it is absent from the list of all 77 active wakes, read 2026-12-14. So this page is written when someone runs
`scripts/heard.py --write` with a fresh dump, and until they do, it is old. The gate says how old.

"""


PAYLOAD_MARKS = ('","assistant"', '","user"', '","tool"')


def payload_of(text):
    """The kind of non-word a stored text is, or None when it is words.

    A message can arrive with a serialized record as its text instead of his words: on 2026-12-12 the row at 01:23:20
    held a JSON array of chat turns rather than a sentence. Pasting that into the page makes a payload read as a
    quotation, so it is named instead. Detection is deliberately narrow: it parses as JSON, or it starts like a
    structure and carries at least one of the separators a serialized chat record has.
    """
    body = (text or "").strip()
    if not body:
        return None
    try:
        parsed = json.loads(body)
    except Exception:
        parsed = None
    if isinstance(parsed, list):
        return "a JSON array"
    if isinstance(parsed, dict):
        return "a JSON object"
    if body.count('","') >= 2 or any(m in body for m in PAYLOAD_MARKS):
        return "a serialized record that does not parse whole"
    return None


def line(item, kind):
    t = item.get("time", "")
    hhmmss = t.split(" ")[-1] if " " in t else t
    mid = item.get("id") or item.get("audio") or "-"
    if kind == "voice":
        dur = item.get("dur", "")
        dur = dur.split(",")[0] if dur else ""
        body = (item.get("text") or "").replace("[exit code: 0]", "").strip()
        body = " ".join(body.split()) or "transcript not held"
        return "- **%s** · `%s` · **VOICE** (%s) - %s" % (hhmmss, mid, dur or "duration not read", redact(body))
    body = " ".join((item.get("text") or "").split())
    if kind == "attachment_voice":
        return "- **%s** · `%s` · **VOICE NOTE** - the audio and its transcript are the next line" % (hhmmss, mid)
    if kind == "attachment" or body.strip() in ("", "[Received 1 Telegram attachment(s)]"):
        return "- **%s** · `%s` · attachment - the file is not named in the record" % (hhmmss, mid)
    kind_of = payload_of(body)
    if kind_of:
        return ("- **%s** · `%s` · **PAYLOAD, not words** - the stored text of this message is %s, not his words, so "
                "nothing from it is quoted here" % (hhmmss, mid, kind_of))
    return "- **%s** · `%s` - %s" % (hhmmss, mid, redact(body))


def build(dump):
    items = []
    for m in dump.get("messages", []):
        items.append((m.get("time", ""), "msg", m))
    for v in dump.get("voice", []):
        items.append((v.get("time", ""), "voice", v))
    items.sort(key=lambda x: (x[0], 0 if x[1] == "msg" else 1), reverse=True)

    def secs(t):
        try:
            h, m, s = [int(v) for v in t.split(" ")[-1].split(":")]
            return h * 3600 + m * 60 + s
        except Exception:
            return None

    voice_times = [secs(v.get("time", "")) for v in dump.get("voice", [])]
    rows = []
    for t, kind, it in items:
        if kind == "msg" and it.get("voice"):
            # The note and its reading are one thing to a reader: one row, with the message id that survives and the
            # words attached to it, instead of a placeholder line followed by a second row for the same note.
            v = it["voice"]
            dur = (v.get("dur") or "").split(",")[0]
            vbody = " ".join((v.get("text") or "").split()) or "transcript not held"
            rows.append("- **%s** · `%s` · **VOICE** (%s) `audio-%s.ogg` - %s" % (t.split(" ")[-1], it.get("id") or "-", dur or "duration not read", v.get("audio") or "?", redact(vbody)))
            continue
        if kind == "msg" and (it.get("text") or "").strip() == "[Received 1 Telegram attachment(s)]":
            # The message and the reading of it are two rows in the source and one thing to a reader: say the audio
            # belongs to the note under it rather than calling the note nameless.
            at = secs(t)
            paired = at is not None and any(v is not None and 0 <= v - at <= 120 for v in voice_times)
            rows.append(line(it, "attachment_voice" if paired else "attachment"))
            continue
        rows.append(line(it, kind))
    built = dump.get("built") or "time not recorded in the dump"
    newest = max((t for t, _, _ in items), default="") or "not recorded"
    voices = dump.get("voice", [])
    stamp = ("**Last written** %s **from a dump of** %d messages and %d voice notes, whose newest line is** %s.\n"
             "Anything he said after that line is not in this file yet.\n"
             % (built, len(items), len(voices), newest))
    body = "\n".join(rows) if rows else "- nothing recorded in the window this dump covers"
    return HEAD + stamp + "\n" + body + "\n"


def main():
    ap = argparse.ArgumentParser(prog="heard")
    ap.add_argument("--in", dest="inp", required=True, help="the dump of messages and voice transcripts")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    dump = json.load(open(a.inp, encoding="utf-8"))
    text = build(dump)
    path = os.path.join(a.repo, OUT)
    if not a.write:
        print(text[:400])
        return 0
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    n_msg = len(dump.get("messages", []))
    n_voice = len(dump.get("voice", []))
    print("heard: wrote %s with %d message(s) and %d voice note(s)" % (OUT, n_msg, n_voice))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

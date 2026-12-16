#!/usr/bin/env python3
"""handover-gate - the boot has to carry his words, not only the state of the work.

His question was why every morning still feels like starting over after the memory files were built and
wired. The answer was that the files carry work state and nothing carries the conversation: a lane that
boots reads what is open, not what he asked for or decided. So the file the boot reads first carries a
handover section, and this gate refuses a boot whose section is absent, empty, or holds a quote with no
message id behind it.

What it reads: `_shared/NEXT.md` between `<!-- HANDOVER:START -->` and `<!-- HANDOVER:END -->`.

It refuses:

  - no section at all, or one of the two markers missing;
  - a section with no quoted line (his words are the point, not a summary of them);
  - fewer than two quoted lines, because one line is a slogan and the section is a record;
  - a quoted line with no message id in backticks, so a quote can always be traced to the message;
  - a section longer than twelve lines, because a handover nobody finishes reading is a handover nobody reads.

    python3 scripts/handover-gate.py --repo .

Exit 0 clean, 1 refused, 2 the file cannot be read.
"""
import argparse
import os
import re
import sys

START = "<!-- HANDOVER:START -->"
END = "<!-- HANDOVER:END -->"
TARGET = os.path.join("_shared", "NEXT.md")
MESSAGE_ID = re.compile(
    r"`(?:[0-9a-f]{8}"
    r"|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
    r"|\d{7,9})`")
MAX_LINES = 12


def judge(text):
    """Return the reason to refuse, or None when the section is a handover."""
    if START not in text or END not in text:
        return ("no handover section: %s and %s are both required, and the file has %s"
                % (START, END, "one of them" if (START in text or END in text) else "neither"))
    body = text.split(START, 1)[1].split(END, 1)[0]
    lines = [l for l in body.splitlines() if l.strip()]
    quoted = [l for l in lines if l.lstrip().startswith(">")]
    if not quoted:
        return "the handover section quotes none of his words: it holds %d line(s) and no quote" % len(lines)
    if len(quoted) < 2:
        return "the handover section carries %d quoted line; a record needs at least two" % len(quoted)
    for line in quoted:
        if not MESSAGE_ID.search(line):
            return "a quoted line carries no message id in backticks: %r" % line.strip()[:90]
    if len(lines) > MAX_LINES:
        return "the handover section is %d lines; the cap is %d" % (len(lines), MAX_LINES)
    return None


def main(argv):
    ap = argparse.ArgumentParser(prog="handover-gate")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--file", default=None, help="judge this file instead of _shared/NEXT.md")
    a = ap.parse_args(argv)
    path = a.file or os.path.join(a.repo, TARGET)
    try:
        text = open(path, encoding="utf-8").read()
    except OSError as exc:
        print("handover/1  REFUSED  cannot read %s: %s" % (path, exc))
        return 2
    reason = judge(text)
    if reason:
        print("handover/1  REFUSED  %s" % reason)
        return 1
    body = text.split(START, 1)[1].split(END, 1)[0]
    quoted = [l for l in body.splitlines() if l.lstrip().startswith(">")]
    print("handover/1  CLEAN  %d quoted line(s), every one carrying its message id" % len(quoted))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

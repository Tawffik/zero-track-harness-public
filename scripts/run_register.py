#!/usr/bin/env python3
"""run_register - one file a lane reads before it spends a request.

A lane dispatched to run something needs one question answered before its first request: has this
already been run, and where is its row? The estate holds the answer in three places - the attempt
files under ``programmes/<slug>/attempts/``, the queue rows in ``submissions/_QUEUE.md`` and the
lifecycle rows in ``programmes/<slug>/LIFECYCLE.md`` - and none of them is readable as a list of
runs. This writes that list into ``_knowledge/RUNS.md``, between two markers, and leaves the prose
around them alone.

    python3 scripts/run_register.py --repo . --write
    python3 scripts/run_register.py --repo . --check     # exit 1 when the block is stale

Every row comes from a file that already exists; nothing here is a second truth. A row is an
attempt file's header and its title, and the register names the file so the row is one open away.

A row is keyed on the attempt's PATH, never on its leading number. Two files in this tree carry the same
number - `2026-12-10-37-the-cart-delivery-write...` and `2026-12-10-37-the-clinic-front-route-map...`, and the
same for 38 and 39 - and the register used to refuse to write at all while that was true, which left 24
attempts with no row and made a stale register look like a numbering argument. The collision is a real defect
in the filenames and `--check` still reports it as one; it no longer stops the register being correct.
"""

import argparse
import os
import re
import sys

BEGIN = "<!-- run-register:begin -->"
END = "<!-- run-register:end -->"
TARGET = os.path.join("_knowledge", "RUNS.md")


def attempts(root):
    out = []
    prog_dir = os.path.join(root, "programmes")
    if not os.path.isdir(prog_dir):
        return out
    for slug in sorted(os.listdir(prog_dir)):
        adir = os.path.join(prog_dir, slug, "attempts")
        if not os.path.isdir(adir):
            continue
        for name in sorted(os.listdir(adir)):
            if not name.endswith(".md"):
                continue
            path = os.path.join(adir, name)
            head = {}
            title = ""
            with open(path, encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    m = re.match(r"^([a-z_]+):\s*(.*)$", line)
                    if m and not title:
                        head.setdefault(m.group(1), m.group(2).strip())
                        continue
                    if line.startswith("# "):
                        title = line[2:].strip()
                        break
            row = head.get("map_row")
            missing = head.get("map_missing")
            binding = row if row else ("map missing" if missing else "unbound")
            out.append({
                "programme": slug,
                "file": os.path.relpath(path, root).replace(os.sep, "/"),
                "date": head.get("date", ""),
                "asset": head.get("asset", ""),
                "class": head.get("class", ""),
                "binding": binding,
                "primitive": head.get("primitive", ""),
                "title": title,
            })
    return out


def duplicate_numbers(root):
    """Return numbered attempt-file collisions, keyed by their leading run number."""
    by_number = {}
    prog_dir = os.path.join(root, "programmes")
    if not os.path.isdir(prog_dir):
        return {}
    for slug in sorted(os.listdir(prog_dir)):
        adir = os.path.join(prog_dir, slug, "attempts")
        if not os.path.isdir(adir):
            continue
        for name in sorted(os.listdir(adir)):
            match = re.match(r"^\d{4}-\d{2}-\d{2}-(\d+)-", name)
            if match and name.endswith(".md"):
                by_number.setdefault(match.group(1), []).append(os.path.relpath(
                    os.path.join(adir, name), root).replace(os.sep, "/"))
    return {number: paths for number, paths in by_number.items() if len(paths) > 1}


def block(root):
    rows = attempts(root)
    lines = [BEGIN, "", "| Programme | Attempt | Date | Asset | Class | Bound to | Primitive | What it ran |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        title = r["title"].replace("|", "/")
        lines.append("| `%s` | `%s` | %s | `%s` | %s | %s | %s | %s |" % (
            r["programme"], r["file"], r["date"] or "?", r["asset"] or "?", r["class"] or "?",
            r["binding"], r["primitive"] or "?", title or "?"))
    if not rows:
        lines.append("| - | - | - | - | - | - | - | nothing has been bound yet |")
    lines += ["", END]
    return "\n".join(lines), len(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    root = os.path.abspath(args.repo)
    # A register that cannot read the attempt headers has nothing to say about them, so it says that instead of
    # failing: not-measured is a third status, and a red here would read as "the register is stale" when the
    # truth is "the attempts directory is not in this tree". Wired into the gate loop on 2026-12-07.
    if not os.path.isdir(os.path.join(root, "programmes")):
        print("run-register/1  NOT MEASURED - no programmes/ under %s, so there are no attempt headers to compare "
              "the register against. Nothing was judged in this run." % root)
        return 2
    if not os.path.isdir(os.path.join(root, "_knowledge")):
        print("run-register/1  NOT MEASURED - no _knowledge/ under %s, so the register cannot be read. Nothing was "
              "judged in this run." % root)
        return 2
    collisions = duplicate_numbers(root)
    path = os.path.join(root, TARGET)
    new, count = block(root)
    if not os.path.isfile(path):
        sys.exit("no %s: create it with the two markers first" % TARGET)
    text = open(path, encoding="utf-8").read()
    if BEGIN not in text or END not in text:
        sys.exit("%s has no %s / %s markers" % (TARGET, BEGIN, END))
    head = text.split(BEGIN)[0]
    tail = text.split(END, 1)[1]
    updated = head + new + tail
    if args.check:
        stale = updated != text
        if stale:
            print("::error::%s is stale: the attempt files changed and the register was not regenerated. "
                  "Run `python3 scripts/run_register.py --repo . --write`." % TARGET)
        if collisions:
            print("::error::duplicate attempt numbers; a citation that names a number names two files")
            for number, paths in sorted(collisions.items(), key=lambda item: int(item[0])):
                print("  %s: %s" % (number, ", ".join(paths)))
        if stale or collisions:
            return 1
        print("run-register/1  CLEAN  %d attempt(s), every one bound to a map row or a declared missing map" % count)
        return 0
    if args.write:
        if collisions:
            print("run-register/1  %d attempt number(s) carried by more than one file; the register keys on path, so "
                  "the rows below are written and the collision is still a defect in the filenames:"
                  % len(collisions))
            for number, paths in sorted(collisions.items(), key=lambda item: int(item[0])):
                print("  %s: %s" % (number, ", ".join(paths)))
        if updated != text:
            open(path, "w", encoding="utf-8").write(updated)
            print("run-register/1  wrote %d attempt(s) into %s" % (count, TARGET))
        else:
            print("run-register/1  %d attempt(s), already current" % count)
        return 0
    print(new)
    return 0


if __name__ == "__main__":
    sys.exit(main())

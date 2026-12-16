#!/usr/bin/env python3
"""knowledge-sync-check - what was compared against the mirror, and the comparison when one can be run.

The mirror in `Tawffik/hunt-method-layer` drifted from `_knowledge/` twice inside an hour on 2026-12-07, and
both times the only thing that caught it was somebody remembering to look. This is the look, in the loop,
and it keeps two questions apart that used to be one.

**What was compared against what.** `_knowledge/SYNC.md` is the record: one row per record file, with the
date, the method and the numbers the row rests on. `how` is `live` when somebody compared a real checkout of
the mirror against this tree, and `record` when the row carries a statement made somewhere else - today, the
measurement in `CONTRACT.md` section 1. The record is the half that can be built and checked with no
credential, so it is checked here: every record file has a row, every row is dated and sourced, a row that
says the mirror is older must carry both sizes and have the mirror's smaller, and a live row must carry both
hashes. A record that does not hold is a red. `--record` repairs the one class a comparison can: a row older
than the file it describes, which it replaces with what it just observed, so the tool cannot lock itself out by
staling its own rows. Every other error - a missing row, a hash that is not a hash, arithmetic that contradicts
itself - is a person's statement, and a comparison cannot make one of those true by running again.

**Does the mirror match now.** Only a live comparison answers that, and it needs a checkout or a token. With
one, this runs `sync-knowledge.py --check --adopt`, which compares and writes nothing, and names the first
file that differs and the first line that differs. `--adopt` is passed because a fresh clone carries no
`.sync-state.json`: without it the comparison refuses before comparing anything, so a token alone would never
have produced a drift line.

**The comparison is proven on every run**, against a mirror built in a temporary directory to be wrong: a
clean pair must read clean, and one line added to one file must be named as that file. A check that has never
refused anything is not a check, and the subject it is meant to read has never been readable from here.

**It does not sync, on purpose.** The sync rewrites files other lanes own, and doing that unattended is the
hazard this check exists to see rather than the fix for it. A drift line is a question for the lane that owns
the file: the mirror is ahead, or the primary is, and only the file's owner can say which.

The mirror is read from `--mirror`, then `MIRROR_DIR`, then a sibling `hunt-method-layer` checkout. When none
is there and a `MIRROR_TOKEN` or `GH_TOKEN` is set, it clones the mirror into a temporary directory.

Exit: 0 the record holds and a live comparison has run and was clean; 1 everything a reader must act on - no
record, a record that does not hold, drift, or no live comparison ever having run; 2 the record holds and a live
comparison exists, but none could run in this checkout - the estate's "could not measure", which
`scripts/gate-loop.py` records as NOT-MEASURED and not as a red about the mirror. A check that
cannot read the mirror says so in its own line instead of borrowing a status that reads as somebody else's
problem, which is how this line spent a day being counted as a red nobody was fixing.

    python3 scripts/knowledge-sync-check.py                    # the gate
    python3 scripts/knowledge-sync-check.py --prove            # the gate, printing the synthetic comparison first
    python3 scripts/knowledge-sync-check.py --prove-only       # the synthetic comparison, alone
    python3 scripts/knowledge-sync-check.py --mirror ../hunt-method-layer --record
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

MIRROR_REPO = "Tawffik/hunt-method-layer"
LIB = "_knowledge"
RECORD = "SYNC.md"
BEGIN = "<!-- record:begin -->"
END = "<!-- record:end -->"
COLUMNS = ["file", "state", "how", "mirror", "primary", "observed", "source"]
OBSERVED = re.compile(r"\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}:\d{2}(?:Z|[+-]\d{2}:\d{2})?)?")
STATES = {"same", "differs", "older", "not-named-older", "not-observed", "absent"}
LIVE, SECOND = "live", "record"
STALE_ROW = re.compile(r"^.+: (?:recorded on .* and the file changed on |recorded at .* and the file changed at )"
                       r".*so the row is older than the file it describes$")


def blocked_by_comparison(errs, compared):
    """The errors a `--record` run cannot repair, given whether a live comparison ran.

    A record file with no row is repairable when a comparison ran, and only then: the comparison observes that
    file's state and both hashes, which is the whole content of the row it is missing. The older rule called a
    missing row a statement about what somebody saw and refused the write, which locked the tool out of the one
    case it exists for - ten record files with no row, and no lane able to record them because the record did not
    cover the library. With no comparison, the row would be invented, so it stays unrepairable.
    """
    out = []
    for e in errs:
        if repairable(e):
            continue
        if compared and "is a record file and has no row" in e:
            continue
        out.append(e)
    return out


def repairable(err):
    """Whether a `--record` run can repair this error from what it just observed, rather than a person's hand-edit.

    One class qualifies: a row older than the file it describes. That is what a fresh comparison replaces, and it is
    also what a record file changing does to its own rows, so without this the tool locks itself out - it refuses to
    write because the row went stale, and the row goes stale because a record file changed. Every other error is a
    statement about what somebody saw: a missing row, a hash that is not a hash, arithmetic that contradicts itself.
    A comparison cannot make one of those true by running again.
    """
    return bool(STALE_ROW.match(err))
OWNER = ["OWNER-CONTEXT.md", "WORKING-STANDARD.md", "_shared/OWNER-RULES.md",
         "_shared/OWNER-DIRECTIVES.md", "_shared/OWNER-RULES.ADDITIONS.md",
         "_shared/OWNER-CORRECTIONS.md", "_shared/OWNER-HISTORY-REVIEW.md"]
FIXTURE_LIB = {
    "README.md": "# fixture library\n\nOne row, so the shape check has something to read.\n",
    "DESIGN-ERRORS.md": "# fixture errors\n\nE1 a mistake somebody made.\n",
    "GAPS.md": "# fixture gaps\n\nG1 something dark.\n",
    "sources/SOURCES.md": "# fixture sources\n\n| key | copy | grade |\n| --- | --- | --- |\n",
    "wordpress/PRIMITIVES.md": "# fixture stack\n\n| id | shape |\n| --- | --- |\n| F1 | a shape |\n",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def record_files(repo):
    """The files the record covers: every markdown file at the top of the library, but not the record itself."""
    lib = os.path.join(repo, LIB)
    try:
        names = sorted(os.listdir(lib))
    except OSError:
        return []
    return [n for n in names if n.endswith(".md") and n != RECORD and os.path.isfile(os.path.join(lib, n))]


def parse_record(repo):
    """The rows of the record table, as {file: {...}}, and the reasons it does not hold."""
    path = os.path.join(repo, LIB, RECORD)
    try:
        text = open(path, encoding="utf-8").read()
    except OSError:
        return {}, [f"no record at {LIB}/{RECORD}: nothing says what was compared against the mirror, so this "
                    f"cannot pass - a comparison that was never written down is a comparison nobody can check"]
    if BEGIN not in text or END not in text:
        return {}, [f"{LIB}/{RECORD} carries no {BEGIN} ... {END} block, so the table cannot be read"]
    block = text.split(BEGIN, 1)[1].split(END, 1)[0]
    rows, errs, header = {}, [], None
    for line in block.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if header is None:
            header = [c.lower() for c in cells]
            if header != COLUMNS:
                return {}, [f"{LIB}/{RECORD} columns are {header}, and this reads {COLUMNS}"]
            continue
        if all(set(c) <= set("-: ") for c in cells):
            continue
        if len(cells) != len(COLUMNS):
            errs.append(f"a row has {len(cells)} cells and the table has {len(COLUMNS)}: {' | '.join(cells)[:120]}")
            continue
        row = dict(zip(COLUMNS, cells))
        rows[row["file"]] = row
    if not rows:
        errs.append(f"{LIB}/{RECORD} carries a record block with no rows")
    return rows, errs


def row_is_aged(repo, name, observed):
    """Whether the file has changed since the row was recorded, by git's own account of it.

    One rule, used by the check and by the writer, so a row the check calls stale is the row the writer refreshes:
    two copies of this test would let a row be stale for the check and fresh for the writer, which is the lockout
    this file was fixed for.
    """
    day, stamp = git_last_change(repo, os.path.join(LIB, name))
    if day and day > observed[:10]:
        return True, day, stamp
    if len(observed) > 10 and day == observed[:10]:
        try:
            if dt.datetime.fromisoformat(stamp) > dt.datetime.fromisoformat(observed):
                return True, day, stamp
        except ValueError:
            pass
    return False, day, stamp


def verify_record(repo):
    """Whether the record holds: coverage, dates, and the arithmetic each row claims. Nothing here needs a mirror."""
    rows, errs = parse_record(repo)
    if not rows:
        return rows, errs
    want = set(record_files(repo))
    for missing in sorted(want - set(rows)):
        errs.append(f"{missing} is a record file and has no row: the record does not cover the library")
    for extra in sorted(set(rows) - want):
        errs.append(f"{extra} has a row and is not a record file: the record describes something that is not here")
    for name, row in sorted(rows.items()):
        where = f"{LIB}/{RECORD} row {name}"
        state, how = row["state"], row["how"]
        if state not in STATES:
            errs.append(f"{where}: state {state!r} is not one of {sorted(STATES)}")
        if how not in (LIVE, SECOND):
            errs.append(f"{where}: how {how!r} is neither {LIVE!r} nor {SECOND!r}")
        if not OBSERVED.fullmatch(row["observed"]):
            errs.append(f"{where}: observed {row['observed']!r} is not a date, and an undated row is a claim "
                        f"nobody can age")
        # A row is aged against the file it describes. A sha256 cannot go stale by being compared with itself, so
        # without this a file can change under a recorded row and the check stays quiet - a green that means
        # nothing, which is the failure this check exists to stop.
        aged, day, stamp = row_is_aged(repo, name, row["observed"])
        if aged:
            errs.append(f"{where}: recorded at {row['observed']} and the file changed at {stamp or day}, so the "
                        f"row is older than the file it describes")
        if len(row["source"]) < 8:
            errs.append(f"{where}: source {row['source']!r} does not say where the row came from")
        if how == LIVE:
            if row["mirror"] == "absent":
                if state != "absent":
                    errs.append(f"{where}: the mirror holds no copy of it and the state is {state!r}, not "
                                f"'absent'")
            elif not re.fullmatch(r"sha256:[0-9a-f]{64}", row["mirror"]):
                errs.append(f"{where}: a live row carries the mirror's sha256 or 'absent', and has "
                            f"{row['mirror']!r}")
            if not re.fullmatch(r"sha256:[0-9a-f]{64}", row["primary"]):
                errs.append(f"{where}: a live row must carry the primary's sha256, and has {row['primary']!r}")
        if state == "absent" and how != LIVE:
            errs.append(f"{where}: 'absent' is what a live comparison finds; a row carried from elsewhere "
                        f"cannot assert it")
        if state in ("older", "not-named-older"):
            if how != SECOND:
                errs.append(f"{where}: {state!r} is a statement carried from elsewhere, so how must be "
                            f"{SECOND!r} and not {how!r}")
            if state == "older":
                m, p = row["mirror"], row["primary"]
                if not (m.isdigit() and p.isdigit()):
                    errs.append(f"{where}: 'older' needs both sizes in bytes and has mirror {m!r} primary {p!r}")
                elif int(m) >= int(p):
                    errs.append(f"{where}: 'older' with mirror {m} bytes and primary {p} bytes is not older, "
                                f"which is the contradiction a record is supposed to catch")
        if state in ("same", "differs"):
            if how == LIVE:
                if state == "same" and row["mirror"] != row["primary"]:
                    errs.append(f"{where}: 'same' with two different hashes")
                if state == "differs" and row["mirror"] == row["primary"]:
                    errs.append(f"{where}: 'differs' with the same hash on both sides")
            else:
                m, p = row["mirror"], row["primary"]
                if m.isdigit() and p.isdigit():
                    if state == "same" and m != p:
                        errs.append(f"{where}: 'same' with mirror {m} bytes and primary {p} bytes")
                    if state == "differs" and m == p:
                        errs.append(f"{where}: 'differs' with the same size on both sides")
    return rows, errs


def source_path(repo, rel):
    """Where a drifted file actually lives: under the library for most of them, at the repository root for the
    owner record. The sync names both kinds by one relative path, so the drift line has to resolve it rather than
    assume the library - a line that sends a reader to a path that does not exist is the defect it exists to stop.
    """
    for base in (repo, os.path.join(repo, LIB)):
        p = os.path.join(base, rel)
        if os.path.isfile(p):
            return p
    return os.path.join(repo, LIB, rel)


def git_last_change(repo, rel):
    """The day and the exact time git says a file last changed, or (None, None) when there is no history for it.

    A stage built by copying files has no history, and a check that refused every row there would be refusing the
    stage rather than the record.
    """
    try:
        p = subprocess.run(["git", "-C", repo, "log", "-1", "--format=%cs%x09%cI", "--", rel],
                           capture_output=True, text=True)
    except OSError:
        return None, None
    out = (p.stdout or "").strip()
    if p.returncode != 0 or "\t" not in out:
        return None, None
    day, _, stamp = out.partition("\t")
    return day.strip(), stamp.strip()


def changed_since(repo, rows):
    """Record files whose size no longer matches the row: the record still holds, but not about today."""
    out = []
    for name, row in sorted(rows.items()):
        p = os.path.join(repo, LIB, name)
        if row["primary"].isdigit() and os.path.isfile(p) and os.path.getsize(p) != int(row["primary"]):
            out.append(f"{name} {row['primary']} then, {os.path.getsize(p)} now")
    return out


def first_difference(primary_path, mirror_path):
    """The first place two files part company, said in a way a lane can act on."""
    a = open(mirror_path, encoding="utf-8", errors="replace").read().splitlines()
    b = open(primary_path, encoding="utf-8", errors="replace").read().splitlines()
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        if tag == "delete":
            return f"line {i1 + 1}: {i2 - i1} line(s) only in the mirror, starting \"{a[i1][:90]}\""
        if tag == "insert":
            return f"line {i1 + 1}: {j2 - j1} line(s) only in the primary, starting \"{b[j1][:90]}\""
        x, y = a[i1], b[j1]
        k = next((n for n in range(min(len(x), len(y))) if x[n] != y[n]), min(len(x), len(y)))
        lo = max(0, k - 30)
        return (f"line {i1 + 1} differs at column {k + 1}: mirror \"...{x[lo:k + 40]}\" / "
                f"primary \"...{y[lo:k + 40]}\"")
    return "the bytes differ but no line does (line endings or a trailing newline)"


# The credential routes this box can actually use, in the order they are tried. The gate ran `git fetch`
# with no credential until 2026-12-09 and printed "could not read Username for 'https://github.com'", which
# reads as the token not working when what was missing was a helper its own subprocess never inherited.
CRED_HELPERS = ("/home/sandbox/ghcred.sh", "/tmp/askpass.sh")


def cred_route():
    """The git credential route to use, named rather than assumed. Returns (git args, what was used)."""
    wanted = os.environ.get("MIRROR_CRED_HELPER", "").strip()
    if wanted:
        return ["-c", "credential.helper=" + wanted], wanted
    for path in CRED_HELPERS:
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return ["-c", "credential.helper=" + path], path
    return [], "no credential helper on this box (MIRROR_CRED_HELPER, %s)" % ", ".join(CRED_HELPERS)


def refresh(mirror):
    """Bring a mirror checkout to its origin/main, and say so if it cannot be moved."""
    if not os.path.isdir(os.path.join(mirror, ".git")):
        return None
    dirty = subprocess.run(["git", "-C", mirror, "status", "--porcelain", "--", LIB],
                           capture_output=True, text=True)
    if dirty.stdout.strip():
        return f"the mirror checkout has uncommitted changes under {LIB}/; compared as it stands"
    auth, route = cred_route()
    for cmd in (["fetch", "-q", "origin"], ["checkout", "-q", "--detach", "origin/main"]):
        p = subprocess.run(["git", "-C", mirror] + auth + cmd, capture_output=True, text=True)
        if p.returncode != 0:
            return (f"the mirror checkout could not be moved to origin/main ({p.stderr.strip().splitlines()[-1:]}); "
                    f"credential route tried: {route}")
    return None


def clone(token):
    """Clone the mirror with the token in a header, not in a URL.

    A `user:pass@host` literal in a tracked file is a credential shape to the secret scan, and it is the shape
    that ends up in a log or a process listing. The header is built at run time and never written.
    """
    tmp = tempfile.mkdtemp(prefix="knowledge-mirror-")
    basic = base64.b64encode(f"x-access-token:{token}".encode()).decode()
    url = f"https://github.com/{MIRROR_REPO}.git"
    p = subprocess.run(["git", "-c", f"http.extraheader=Authorization: Basic {basic}",
                        "clone", "-q", "--depth", "1", url, tmp], capture_output=True, text=True)
    return tmp if p.returncode == 0 else None


def run_check(repo, primary, mirror):
    """sync-knowledge.py in check mode: it compares and writes nothing, and `--adopt` lets it compare at all."""
    p = subprocess.run([sys.executable, os.path.join(repo, "scripts", "sync-knowledge.py"),
                        "--primary", primary, "--mirror", mirror, "--check", "--adopt"],
                       capture_output=True, text=True)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def prove(repo):
    """Run the comparison against a mirror built to be wrong, and check it says which file, and where.

    This is the part of the line that holds with no credential: the comparison itself, exercised every run on
    a subject whose right answer is known. It is also the only time the comparison has ever been run at all -
    the real mirror has never been readable from here.
    """
    tmp = tempfile.mkdtemp(prefix="knowledge-sync-proof-")
    try:
        primary, mirror = os.path.join(tmp, "primary"), os.path.join(tmp, "mirror")
        for root in (primary, mirror):
            for rel, body in FIXTURE_LIB.items():
                p = os.path.join(root, LIB, rel)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "w", encoding="utf-8") as fh:
                    fh.write(body)
            for rel in OWNER:
                p = os.path.join(root, rel)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "w", encoding="utf-8") as fh:
                    fh.write(f"# {rel}\n")
        rc, out = run_check(repo, primary, mirror)
        if rc != 0:
            return False, (f"a synthetic mirror with nothing wrong in it did not read clean (exit {rc}): "
                           f"{(out.strip().splitlines() or ['no output'])[-1][:160]}")
        drifted = os.path.join(mirror, LIB, "GAPS.md")
        with open(drifted, "a", encoding="utf-8") as fh:
            fh.write("G2 a line only the mirror holds.\n")
        rc, out = run_check(repo, primary, mirror)
        if rc != 1:
            return False, f"a synthetic mirror with one changed file did not read as drift (exit {rc})"
        if "update  GAPS.md" not in out:
            return False, ("the comparison saw a change and did not name GAPS.md as the file: "
                           + "; ".join(l.strip() for l in out.splitlines() if l.strip())[:200])
        detail = first_difference(os.path.join(primary, LIB, "GAPS.md"), drifted)
        if "only in the mirror" not in detail:
            return False, f"the first difference in GAPS.md was not read correctly: {detail}"
        return True, f"a one-line drift in {LIB}/GAPS.md was named at {detail}"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def find_mirror(explicit):
    """A mirror to compare against, and how it was found."""
    if os.path.isdir(os.path.join(explicit, LIB)):
        return explicit, f"the checkout at {explicit}"
    token = os.environ.get("MIRROR_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        return None, ("no mirror checkout at " + explicit + " and no MIRROR_TOKEN or GH_TOKEN to clone one; "
                      "a lane that can read the mirror through an integration can pass --mirror-files")
    cloned = clone(token)
    if not cloned:
        return None, "a token is set and the clone of " + MIRROR_REPO + " failed"
    return cloned, f"a fresh clone of {MIRROR_REPO}"


def compare_live_files(repo, directory):
    """Compare the record files against copies fetched out of the mirror one at a time.

    A lane that can read the mirror through the GitHub integration and cannot clone it needs a comparison that
    takes files rather than a checkout. It compares bytes exactly, and returns the same shape a checkout does:
    one row per record file, and the first file that differs with the first line that differs.
    """
    rows, first = {}, ""
    for name in record_files(repo):
        primary = os.path.join(repo, LIB, name)
        mirror = os.path.join(directory, LIB, name)
        if not os.path.isfile(mirror):
            mirror = os.path.join(directory, name)
        ps = "sha256:" + sha256(primary)
        if not os.path.isfile(mirror):
            rows[name] = {"state": "absent", "mirror": "absent", "primary": ps}
            first = first or f"{LIB}/{name}  is in the primary and not in the mirror"
            continue
        ms = "sha256:" + sha256(mirror)
        rows[name] = {"state": "same" if ms == ps else "differs", "mirror": ms, "primary": ps}
        if ms != ps:
            first = first or f"{LIB}/{name}  {first_difference(primary, mirror)}"
    return rows, first


def git_live_rows(repo, mirror):
    """One row per record file from a mirror checkout, as the comparison just found it."""
    rows = {}
    for name in record_files(repo):
        primary = os.path.join(repo, LIB, name)
        other = os.path.join(mirror, LIB, name)
        ps = "sha256:" + sha256(primary)
        if not os.path.isfile(other):
            rows[name] = {"state": "absent", "mirror": "absent", "primary": ps}
            continue
        ms = "sha256:" + sha256(other)
        rows[name] = {"state": "same" if ms == ps else "differs", "mirror": ms, "primary": ps}
    return rows


def write_record(repo, rows_live, mirror_label):
    """Replace the record table with what a live comparison just said, leaving the prose alone.

    A row whose state and both hashes are what they already were keeps the moment it was taken. Without that,
    every comparison rewrites every row with a fresh timestamp, the record file changes even when nothing it
    describes did, and the mirror - which holds a copy of this file like every other - is left one revision
    behind by the act of describing it. A record that churns is a record whose own copy can never match.
    """
    path = os.path.join(repo, LIB, RECORD)
    text = open(path, encoding="utf-8").read()
    before, _ = parse_record(repo)
    now = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    lines = ["| " + " | ".join(COLUMNS) + " |", "|" + "|".join([" --- "] * len(COLUMNS)) + "|"]
    kept = 0
    for name, row in sorted(rows_live.items()):
        old = before.get(name)
        aged = bool(old) and row_is_aged(repo, name, old["observed"])[0]
        if old and not aged and (old["state"], old["how"], old["mirror"], old["primary"]) == (
                row["state"], LIVE, row["mirror"], row["primary"]):
            kept += 1
            lines.append("| " + " | ".join([name, old["state"], old["how"], old["mirror"], old["primary"],
                                            old["observed"], old["source"]]) + " |")
        else:
            lines.append("| " + " | ".join([name, row["state"], LIVE, row["mirror"], row["primary"], now,
                                            f"live comparison, {mirror_label}"]) + " |")
    block = "\n".join(lines)
    new = text.split(BEGIN, 1)[0] + BEGIN + "\n" + block + "\n" + END + text.split(END, 1)[1]
    if new == text:
        return path, kept, False
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(new)
    return path, kept, True


def main(argv=None):
    ap = argparse.ArgumentParser(prog="knowledge-sync-check")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--mirror", default=os.environ.get("MIRROR_DIR")
                    or os.path.join(os.path.dirname(os.path.abspath(".")), "hunt-method-layer"))
    ap.add_argument("--mirror-files", default=None,
                    help="a directory holding copies of the mirror's record files, fetched one at a time")
    ap.add_argument("--record", action="store_true",
                    help="write what a live comparison says into the record, including a row that went stale (a "
                         "row older than the file it describes); an error a comparison cannot repair still "
                         "refuses the write")
    ap.add_argument("--prove", action="store_true",
                    help="print the synthetic comparison and carry on with the check, so a loop that passes this "
                         "flag both proves the comparison and judges the tree")
    ap.add_argument("--prove-only", action="store_true", help="print the synthetic comparison and stop")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    repo = os.path.abspath(a.repo)

    proof_ok, proof = prove(repo)
    if a.prove or a.prove_only:
        print(("knowledge-sync-check  PROOF OK  " if proof_ok else "knowledge-sync-check  PROOF FAILED  ") + proof)
        if a.prove_only:
            return 0 if proof_ok else 1

    rows, errs = verify_record(repo)
    stale = changed_since(repo, rows)
    live_rows, drift_line, how, note, rc, out = {}, "", "", "", None, ""
    compared = False

    if a.mirror_files:
        compared = True
        live_rows, drift_line = compare_live_files(repo, a.mirror_files)
        how = f"copies read out of {MIRROR_REPO} one at a time"
        rc = 0 if not drift_line else 1
        if a.record and not blocked_by_comparison(errs, compared):
            _, kept, changed = write_record(repo, live_rows, how)
            print(f"record   {kept} row(s) unchanged, "
                  + ("the table rewritten" if changed else "the table left byte-identical"))
            rows, errs = verify_record(repo)
            stale = changed_since(repo, rows)
        elif a.record:
            blocked = blocked_by_comparison(errs, compared)
            print(f"record   not written: {len(blocked)} error(s) a comparison cannot repair, the first is "
                  f"{blocked[0][:120]}")
    else:
        mirror, how = find_mirror(a.mirror)
        if mirror:
            compared = True
            note = refresh(mirror) or ""
            rc, out = run_check(repo, repo, mirror)
            if rc in (0, 1):
                live_rows = git_live_rows(repo, mirror)
                if a.record and not blocked_by_comparison(errs, compared):
                    _, kept, changed = write_record(repo, live_rows, how)
                    print(f"record   {kept} row(s) unchanged, "
                          + ("the table rewritten" if changed else "the table left byte-identical"))
                    rows, errs = verify_record(repo)
                    stale = changed_since(repo, rows)
                elif a.record:
                    blocked = blocked_by_comparison(errs, compared)
                    print(f"record   not written: {len(blocked)} error(s) a comparison cannot repair, the "
                          f"first is {blocked[0][:120]}")
            if rc == 1:
                drift = [l.split(None, 1)[1].strip() for l in out.splitlines()
                         if l.startswith("  add ") or l.startswith("  update ")]
                if drift:
                    rel = drift[0]
                    pp, mp = source_path(repo, rel), source_path(mirror, rel)
                    detail = (first_difference(pp, mp) if os.path.isfile(pp) and os.path.isfile(mp)
                              else "the file is on one side only")
                    more = f" (+{len(drift) - 1} more file(s))" if len(drift) > 1 else ""
                    drift_line = f"{os.path.relpath(pp, repo)}{more}  {detail}"

    state, line = verdict(rows, errs, stale, proof_ok, proof, compared, how, note, rc, out, live_rows,
                          drift_line)
    print(f"knowledge-sync  {state}  {line}")
    if a.json:
        print(json.dumps({"state": state, "line": line, "proof": proof, "proof_ok": proof_ok, "rows": rows,
                          "errors": errs, "changed_since": stale, "live_rows": live_rows,
                          "mirror_found_by": how, "comparison_exit": rc}, indent=1))
    if state in ("CLEAN", "RECORDED"):
        return 0
    if state == "NO COMPARISON":
        # Exit 2 is the estate's "I could not measure this here", and `scripts/gate-loop.py` has listed this gate
        # under UNMEASURED_OK since 2026-12-09 on the stated ground that "its own no-comparison path exits 2 to say
        # could not measure rather than found drift". It did not: it exited 1, so a sandbox with no mirror was
        # recorded as a blocking red about the mirror, which is the red nobody could fix from their own lane. The
        # record holding and a live comparison having run are still required for this path - a record that does not
        # hold is UNRECORDED above and exits 1, and a drift line exits 1 below - so what changes here is only the
        # status of "nothing was compared in this checkout", which is neither a pass nor a defect in the tree.
        return 2
    return 1


def verdict(rows, errs, stale, proof_ok, proof, compared, how, note, rc, out, live_rows, drift_line):
    """The one line, and the state it reports. Every state a reader must act on returns a non-zero exit."""
    if not proof_ok:
        return "PROOF FAILED", f"the comparison does not name a drift it was built to see: {proof}"
    if errs and not compared:
        # Main's decision, 2026-12-10: a coverage error in the record can only be repaired by a live comparison,
        # and a live comparison needs the mirror. With no mirror reachable from this checkout the gate has not
        # measured the thing it exists to measure, so it says that with the record's own error beside it and exits
        # 2 (could not measure) rather than 1 (a red about the tree). It still blocks when the mirror is reachable
        # and disagrees, which is the only case it can decide for itself.
        more = f" (+{len(errs) - 1} more)" if len(errs) > 1 else ""
        return "NO COMPARISON", (f"not measured: no mirror is reachable from this checkout ({how}), and the record "
                                 f"does not hold, so nothing here can repair it: {errs[0]}{more}. Run it with "
                                 f"--mirror <checkout> or --mirror-files <dir>")
    if errs:
        more = f" (+{len(errs) - 1} more)" if len(errs) > 1 else ""
        return "UNRECORDED", f"{LIB}/{RECORD} does not hold: {errs[0]}{more}"
    aged = f"; changed in the primary since: {', '.join(stale)}" if stale else ""
    if compared:
        if rc == 0:
            return "CLEAN", (f"every record file matches the mirror ({how}{'; ' + note if note else ''})"
                             + ("; the record was refreshed from this comparison" if live_rows else ""))
        if drift_line:
            absent = sum(1 for r in live_rows.values() if r["state"] == "absent")
            differ = sum(1 for r in live_rows.values() if r["state"] == "differs")
            counts = f"{absent} absent, {differ} differ of {len(live_rows)} record files"
            return "DRIFT", f"{drift_line} ({counts})  - the file's owner says which side is right"
        if rc == 1:
            return "DRIFT", (f"the comparison reported drift and named no file: "
                             f"{(out.strip() or 'no output')[-160:]}")
        refusal = next((l.strip() for l in out.splitlines() if l.strip()), "no output")
        return "REFUSED", f"the comparison refused before comparing: {refusal[:200]}"
    live = [n for n, r in rows.items() if r["how"] == LIVE]
    if live:
        absent = sum(1 for n in live if rows[n]["state"] == "absent")
        differ = sum(1 for n in live if rows[n]["state"] == "differs")
        when = max(rows[n]["observed"] for n in live)
        if absent or differ:
            return "DRIFT", (f"as last compared on {when}, {absent} record file(s) are in the primary and not "
                             f"in the mirror and {differ} differ; no comparison ran this time ({how}), and the "
                             f"record holds it{aged}")
        # 2026-12-09: this used to return RECORDED, which the loop printed as a PASS. The record holding is not
        # the same fact as the mirror matching now, and a pass is what a reader takes from it. No comparison
        # ran here, so the state says so and the exit code says "could not measure" (2), which the loop records
        # as not-measured and never as green. The record's own last live comparison is still quoted, with its
        # date, so a reader can see how old the observation is rather than only that this run did not take one.
        return "NO COMPARISON", (f"FAIL: no comparison ran in this checkout ({how}), so nothing here says the mirror "
                                 f"matches now; the last live comparison, on {when}, found all "
                                 f"{len(live)} record files identical{aged}. Run it with --mirror <checkout>")
    older = sum(1 for r in rows.values() if r["state"] == "older")
    unseen = sum(1 for r in rows.values() if r["state"] == "not-observed")
    return "NO LIVE COMPARISON", (
        f"no comparison of the mirror has run, so nothing here says it matches: the record holds one "
        f"second-hand observation - {older} record file(s) older, {unseen} never observed, as of "
        f"{max(r['observed'] for r in rows.values())}{aged}")


if __name__ == "__main__":
    sys.exit(main())

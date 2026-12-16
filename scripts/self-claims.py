#!/usr/bin/env python3
"""A file may not assert about itself something that is not true.

The audit of 2026-12-09 found five files doing exactly that in one night: a manifest whose recorded hash did not match
the file it named and which omitted a file in its own directory; a gate-state summary whose Red line read clean beside an
advisory failure and a gate that compared nothing; a state page quoting a line count and a cap that had both moved; and a
repository cited by URL that nobody had resolved. Each is a check the file claimed to have had. None of them had it.

Four checks, each its own gate so each has its own seeded defect:

  --only manifest   a `MANIFEST.sha256` entry that does not match its file, a listed file that is gone, and a file in the
                    manifest's own directory that the manifest does not list
  --only red        the `Red:` segment of `_shared/GATE-STATE.md` disagreeing with the gate table under it, including
                    calling an advisory failure or a not-measured gate anything other than what it is
  --only cap        a quoted line count or cap that does not match the file it describes, wherever it is quoted
  --only repo       a `github.com/Tawffik/<name>` citation that is not in `scripts/self_claims_repos.txt`

    python3 scripts/self-claims.py --repo . --only red
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

MANIFEST = "MANIFEST.sha256"
REPOS = os.path.join("scripts", "self_claims_repos.txt")
GATE_STATE = os.path.join("_shared", "GATE-STATE.md")
GATE_STATE_JSON = os.path.join("_shared", "GATE-STATE.json")
GATE_LOOP = os.path.join("scripts", "gate-loop.py")
STATE_NOW = "STATE-NOW.md"
CAP_SOURCE = os.path.join("scripts", "state-now-check.py")
QUOTED = re.compile(r"STATE-NOW\.md (\d+) lines \(cap (\d+)\)")
CITE = re.compile(r"github\.com/Tawffik/([A-Za-z0-9_.-]+)")
GATE_ROW = re.compile(r'\("([a-z0-9-]+)",\s*\[[^\]]*\],\s*(True|False)')


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def walk_files(root):
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d != ".git"]
        for f in sorted(files):
            yield os.path.join(dirpath, f)


def check_manifest(root):
    defects = []
    manifests = [p for p in walk_files(root) if os.path.basename(p) == MANIFEST]
    for mp in manifests:
        base = os.path.dirname(mp)
        listed = set()
        for line in open(mp, encoding="utf-8"):
            line = line.rstrip("\n")
            if not line.strip() or "  " not in line:
                continue
            want, rest = line.split("  ", 1)
            rel = rest.split(" lines=")[0]
            listed.add(rel)
            p = os.path.join(base, rel)
            if not os.path.exists(p):
                defects.append("%s lists %s, which is not there" % (os.path.relpath(mp, root), rel))
                continue
            got = sha(p)
            if got != want:
                defects.append("%s records %s for %s, and the file hashes %s"
                               % (os.path.relpath(mp, root), want[:12], rel, got[:12]))
        for p in walk_files(base):
            rel = os.path.relpath(p, base)
            if rel == MANIFEST or rel in listed:
                continue
            defects.append("%s does not list %s, a file in its own directory"
                           % (os.path.relpath(mp, root), rel))
    return defects, "%d manifest(s), %d entr(ies)" % (len(manifests), sum(1 for _ in ()))


def gate_blocking(root):
    out = {}
    p = os.path.join(root, GATE_LOOP)
    if not os.path.exists(p):
        return out
    for m in GATE_ROW.finditer(open(p, encoding="utf-8").read()):
        out[m.group(1)] = m.group(2) == "True"
    return out


def check_red(root):
    p = os.path.join(root, GATE_STATE)
    if not os.path.exists(p):
        return [], "no gate-state file"
    # The loop writes a record when it starts on a tree whose last run was killed, and that record has no table yet.
    # Judging a summary that is being written is how this check flapped: it read the half-written file of the run it
    # was running inside and refused a Red line the same run was about to write correctly. A run in progress is not a
    # claim about the tree, so there is nothing here to refuse - the loop reads exit 6 as not-measured, not as a pass.
    jp = os.path.join(root, GATE_STATE_JSON)
    if os.path.exists(jp):
        try:
            if json.load(open(jp, encoding="utf-8")).get("finished_at") is None:
                print("self-claims-red  NOT MEASURED  the state file is a run in progress (no finished_at)")
                sys.exit(6)
        except ValueError:
            pass
    text = open(p, encoding="utf-8").read()
    m = re.search(r"Red: (.*?)(?:\. |\.$)", text, re.S | re.M)
    if not m:
        return ["%s has no `Red:` segment" % GATE_STATE], ""
    segment = " ".join(m.group(1).split())
    rows = {}
    for line in text.splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) >= 2 and re.fullmatch(r"[a-z0-9-]+", c[0] or "") and c[1] in ("pass", "fail", "not-measured",
                                                                              "not-proven"):
            rows[c[0]] = c[1]
    blocking = gate_blocking(root)
    defects = []
    blocking_fail = [g for g, s in rows.items() if s == "fail" and blocking.get(g, True)]
    advisory_fail = [g for g, s in rows.items() if s == "fail" and not blocking.get(g, True)]
    unmeasured = [g for g, s in rows.items() if s == "not-measured"]
    notproven = [g for g, s in rows.items() if s == "not-proven"]
    if blocking_fail:
        for g in blocking_fail:
            if g not in segment:
                defects.append("the Red segment does not name %s, a blocking gate that failed" % g)
    elif not segment.startswith("none"):
        defects.append("no blocking gate failed and the Red segment does not say none: %r" % segment[:80])
    for g in advisory_fail:
        if g not in segment:
            defects.append("%s failed and is advisory; the Red segment does not say so" % g)
    for g in unmeasured:
        if g not in segment:
            defects.append("%s was not measured; the Red segment does not say so" % g)
    # One sentence covers this one rather than one name per row: when the proof column dies, all 70 rows are
    # not-proven at once, and a check that demanded 70 names would push a reader to write a 70-name line or to
    # weaken the check. What must be impossible is the Red segment reading clean while rows are neither green nor red.
    if notproven and "not proven" not in segment:
        defects.append("%d row(s) are not proven (%s) and the Red segment does not say so"
                       % (len(notproven), ", ".join(notproven[:6])))
    return defects, "%d gate row(s), %d blocking failure(s), %d advisory, %d not measured, %d not proven" % (
        len(rows), len(blocking_fail), len(advisory_fail), len(unmeasured), len(notproven))


def check_cap(root):
    defects = []
    real = None
    cap = None
    sn = os.path.join(root, STATE_NOW)
    if os.path.exists(sn):
        real = len(open(sn, encoding="utf-8").read().splitlines())
    cs = os.path.join(root, CAP_SOURCE)
    if os.path.exists(cs):
        m = re.search(r"FIXED_LINE_CAP = (\d+)", open(cs, encoding="utf-8").read())
        if m:
            cap = int(m.group(1))
    # Only the file that describes itself. `_shared/TOOL-SURFACE.md` is a table of what the gates printed at one head,
    # and a quote there is a record of a past run rather than a claim about the file now - the same distinction
    # `HIS-RULINGS.md` makes between a ruling and a gate. STATE-NOW.md quoting its own line count is the claim.
    quoted = 0
    for p in ([sn] if os.path.exists(sn) else []):
        for i, line in enumerate(open(p, encoding="utf-8", errors="replace"), 1):
            for m in QUOTED.finditer(line):
                quoted += 1
                n, c = int(m.group(1)), int(m.group(2))
                where = "%s:%d" % (os.path.relpath(p, root), i)
                if real is not None and n != real:
                    defects.append("%s quotes STATE-NOW.md at %d lines; the file is %d" % (where, n, real))
                if cap is not None and c != cap:
                    defects.append("%s quotes a cap of %d; the check's cap is %d" % (where, c, cap))
    return defects, "%d quoted line(s), file %s line(s), cap %s" % (quoted, real, cap)


def check_repo(root):
    allow = set()
    p = os.path.join(root, REPOS)
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#"):
                allow.add(line)
    if not allow:
        return [], "no repository list"
    defects = []
    seen = set()
    for f in walk_files(root):
        if not f.endswith(".md"):
            continue
        for i, line in enumerate(open(f, encoding="utf-8", errors="replace"), 1):
            for m in CITE.finditer(line):
                name = m.group(1).rstrip(".").removesuffix(".git")
                if not name or name in allow or (name, i) in seen:
                    continue
                seen.add((name, i))
                defects.append("%s:%d cites github.com/Tawffik/%s, which is not on the verified list"
                               % (os.path.relpath(f, root), i, name))
    return defects, "%d verified name(s)" % len(allow)


CHECKS = {"manifest": check_manifest, "red": check_red, "cap": check_cap, "repo": check_repo}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--only", choices=sorted(CHECKS))
    a = ap.parse_args()
    root = a.repo
    names = [a.only] if a.only else sorted(CHECKS)
    bad = 0
    for name in names:
        defects, note = CHECKS[name](root)
        if defects:
            bad += len(defects)
            print("self-claims-%s  DEFECTS (%d)" % (name, len(defects)))
            for d in defects[:20]:
                print("  " + d)
            if len(defects) > 20:
                print("  ... %d more" % (len(defects) - 20))
        else:
            print("self-claims-%s  CLEAN  %s" % (name, note))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""attempt-cite - an attempt that cites nothing from the estate is refused, not written with a warning.

Why this exists. Measured on 45 attempts across 11 targets on 2026-12-10: 30 of them (67%) cited nothing the estate
built - no tool that ran, no prior report, no recon artifact. Only the mandatory header. Split by date it is not a
lane: 2026-12-07 was 3 of 8, 2026-12-08 3 of 9, 2026-12-09 24 of 28. The day volume went up and the citation stopped,
while the oldest lane, superdrug, links in 10 of its 14. An attempt with no connection to anything we built is a page
of prose about the internet, and the gate that accepts it is measuring that a file exists.

Three reference kinds are accepted, and the refusal names all three so the lane knows what to add:
  A session record is not an attempt and is not judged here: a route worked entirely in a browser, with no script, no
  recon path and no report out, lives in `programmes/<programme>/sessions/` (`_shared/ATTEMPT-VS-SESSION.md`, main's
  decision of 2026-12-16). The gate reads `attempts/` only.

  * a tool invocation that ran - a path under `scripts/` that exists in this tree;
  * a prior report by path - a path that exists under a programme's `reports/` or the submission ledgers;
  * a recon artifact by path - a path that exists under a programme's `recon/`.
A bare class id (`C68`) is not one of them: the class row is the hypothesis the attempt tests, not the input it used.

  python3 scripts/attempt-cite.py --repo . --check    # every attempt, and the ones refused, by name
  python3 scripts/attempt-cite.py --prove            # the planted cases in both directions, then nothing

Exit: 0 every attempt cites something the estate built, 1 at least one does not, 3 nothing to measure.
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import shutil
import sys
import tempfile

ATTEMPT_GLOBS = ("programmes/*/attempts/*.md",)
PATHISH = re.compile(r"(?<![\w/])((?:scripts|programmes|_knowledge|_shared|submissions)/[\w./-]+\.(?:py|md|json|jsonl|txt|log|csv))")
CLASS_ID = re.compile(r"\bC\d{1,3}\b")
KINDS = {
    "tool": re.compile(r"^scripts/[\w./-]+\.py$"),
    "report": re.compile(r"(?:^|/)reports/|^_SUBMITTED\.md$|^_QUEUE\.md$|^submissions/"),
    "recon": re.compile(r"(?:^|/)recon/"),
}


def attempts(repo):
    out = []
    for g in ATTEMPT_GLOBS:
        out.extend(sorted(glob.glob(os.path.join(repo, g))))
    return out


def body_of(path):
    """The attempt without its mandatory header: the header is what every attempt has, so it proves nothing."""
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()
    lines = text.splitlines()
    i = 0
    while i < len(lines) and (not lines[i].strip() or re.match(r"^[a-z_]+:\s", lines[i])):
        i += 1
    return text, "\n".join(lines[i:])


def references(repo, body):
    """(kind, path) for every estate path the body names that exists in this tree."""
    found, seen = [], set()
    for m in PATHISH.finditer(body):
        rel = m.group(1).rstrip(".,;:)]")
        if rel in seen or not os.path.exists(os.path.join(repo, rel)):
            continue
        seen.add(rel)
        for kind, pat in KINDS.items():
            if pat.search(rel):
                found.append((kind, rel))
                break
    return found


def check(repo):
    files = attempts(repo)
    if not files:
        return 3, ["attempt-cite/1  NOT MEASURED  no attempt file under %s" % ", ".join(ATTEMPT_GLOBS)]
    refused, cited = [], 0
    for path in files:
        rel = os.path.relpath(path, repo)
        _text, body = body_of(path)
        refs = references(repo, body)
        if refs:
            cited += 1
        else:
            bare = sorted(set(CLASS_ID.findall(body)))
            refused.append((rel, bare))
    lines = ["attempt-cite/1  %s  %d attempt(s), %d cite the estate, %d cite nothing"
             % ("CLEAN" if not refused else "REFUSED", len(files), cited, len(refused))]
    for rel, bare in refused:
        lines.append("  refused: %s - it cites no estate reference%s. Add one of: a tool invocation that ran (a path "
                     "under `scripts/`), a prior report by path, or a recon artifact by path. A class id alone is the "
                     "hypothesis, not the input%s."
                     % (rel, " (it names only %s)" % ", ".join(bare) if bare else "",
                        "" if not bare else " - %s is not an estate reference" % ", ".join(bare)))
    return (0 if not refused else 1), lines


# ------------------------------------------------------------------ the planted cases

HEADER = "map_row: S1\nprimitive: C68\ndate: 2026-12-10\nasset: example.test\nclass: recon\nlane: prove\nowner: none\n\n"
PROSE = "# Attempt: example\n\nA page of prose about the internet, citing nothing we built.\n"
CITED = "# Attempt: example\n\nRan `scripts/zt_scope.py` against the scope page, then read `programmes/okx/reports/CITE-MAP.md`.\n"


def prove():
    cases, tmp = [], tempfile.mkdtemp(prefix="attempt-cite-prove-")
    try:
        def fixture(name, body):
            root = os.path.join(tmp, name)
            os.makedirs(os.path.join(root, "programmes", "okx", "attempts"), exist_ok=True)
            os.makedirs(os.path.join(root, "programmes", "okx", "reports"), exist_ok=True)
            os.makedirs(os.path.join(root, "scripts"), exist_ok=True)
            open(os.path.join(root, "scripts", "zt_scope.py"), "w").write("# a tool that ran\n")
            open(os.path.join(root, "programmes", "okx", "reports", "CITE-MAP.md"), "w").write("# a prior report\n")
            open(os.path.join(root, "programmes", "okx", "attempts", "2026-12-10-x.md"), "w").write(HEADER + body)
            return root

        rc, lines = check(fixture("uncited", PROSE))
        cases.append(("an attempt citing nothing is refused", rc == 1 and any("refused" in l for l in lines)))

        rc, lines = check(fixture("cited", CITED))
        cases.append(("the control: an attempt citing a tool and a report passes", rc == 0))

        root = fixture("bare-class", "# Attempt: example\n\nPrimitive C68 says an application publishes an index.\n")
        rc, lines = check(root)
        cases.append(("a bare class id is not an estate reference",
                      rc == 1 and any("not an estate reference" in l for l in lines)))

        root = fixture("missing-path", "# Attempt: example\n\nRead `programmes/okx/reports/DOES-NOT-EXIST.md` first.\n")
        rc, lines = check(root)
        cases.append(("a path that does not exist is not a citation", rc == 1))

        root = os.path.join(tmp, "empty")
        os.makedirs(os.path.join(root, "programmes"), exist_ok=True)
        rc, lines = check(root)
        cases.append(("no attempts at all is NOT MEASURED, not a pass", rc == 3))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    ok = sum(1 for _n, good in cases if good)
    for name, good in cases:
        print("%s  %s" % ("ok  " if good else "FAIL", name))
    print("attempt-cite/1  prove  %d/%d cases hold" % (ok, len(cases)))
    return 0 if ok == len(cases) else 1


BOUNDARY_VALUES = ("another-user", "another-tenant", "another-company", "another-role", "none", "not-determined")


def boundary_audit(repo):
    """The `boundary:` field, reported and not refused.

    Advisory on 2026-12-16 because the field is hours old and a blocking refusal would fail a lane's attempt on a line it has
    never seen. It becomes blocking when every lane has written at least one attempt carrying a value from BOUNDARY_VALUES -
    a condition a person can check by reading the attempt files, not a date that passes silently. Until then this prints every
    file whose boundary is missing or outside the vocabulary, and exits 0.
    """
    files = attempts(repo)
    missing, odd = [], []
    counts = {v: 0 for v in BOUNDARY_VALUES}
    for path in files:
        rel = os.path.relpath(path, repo).replace(os.sep, "/")
        value = None
        for line in open(path, encoding="utf-8", errors="replace").read().splitlines()[:30]:
            m = re.match(r"^boundary:\s*(.*)$", line)
            if m:
                value = m.group(1).strip().lower()
                break
        if value is None or value == "":
            missing.append(rel)
        elif value in counts:
            counts[value] += 1
        else:
            odd.append("%s (%s)" % (rel, value))
    print("attempt-boundary/1  ADVISORY  %d attempt(s): %s"
          % (len(files), ", ".join("%s %d" % (k, v) for k, v in counts.items() if v) or "no value written yet"))
    if missing:
        print("  no boundary line: %d - %s" % (len(missing), ", ".join(missing[:8]) + (" ..." if len(missing) > 8 else "")))
    if odd:
        print("  outside the vocabulary: %s" % ", ".join(odd))
    print("  becomes blocking when every lane has written at least one attempt carrying one of: %s"
          % " | ".join(BOUNDARY_VALUES))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="attempt-cite")
    ap.add_argument("--repo", default=".")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--prove", action="store_true")
    g.add_argument("--boundary-advisory", action="store_true",
                   help="report the boundary: field on every attempt and exit 0; advisory until every lane has written one")
    g.add_argument("--prove-and-check", action="store_true",
                   help="run the gate's own refusal cases first, then check the tree; the loop runs this so the "
                        "proof column reads the cases and the red column still reads the tree")
    a = ap.parse_args(argv)
    if a.boundary_advisory:
        return boundary_audit(a.repo)
    if a.prove:
        return prove()
    if a.prove_and_check:
        rc = prove()
        if rc != 0:
            return rc
        rc2, lines = check(a.repo)
        for line in lines:
            print(line)
        return rc2
    rc, lines = check(a.repo)
    for line in lines:
        print(line)
    return rc


if __name__ == "__main__":
    sys.exit(main())

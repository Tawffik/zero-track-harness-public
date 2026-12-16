#!/usr/bin/env python3
"""finding-cite.py - a finding file must cite at least one row id on an axis.

Measured on 2026-12-09: of the 130 markdown files under `programmes/*/findings/` and
`programmes/*/reports/`, none of the finding statements named a library row. An attempt already has
to name one (map row plus primitive, or a primitive when the map does not exist yet); a finding is
the record the library is supposed to learn from, so it is the file that most needs the citation and
it was the layer that never had to carry it. The same measurement found why part of the debt was
unpayable: a stack row such as `_knowledge/mattermost/PRIMITIVES.md` row 85 could not be named at
all, because this gate only accepted `C<n>` ids and class row ids. A row that is the right row and
cannot be named is the format failing, not the author.

So the citation space is three namespaces, all read through `scripts/zt_bind.py` so the binder and
this gate cannot disagree about which ids exist:

  * a `C<n>` row in a `_knowledge/**/PRIMITIVES.md`;
  * a class row id such as `IDOR-5` in `_knowledge/classes/knowledge/<CLASS>.md`;
  * a stack row, named as `mattermost row 85`, `mattermost-85`, `row 86 of the mattermost library`,
    or by the file path `_knowledge/mattermost/PRIMITIVES.md` with `row 85` anywhere in the same file.

A `C<n>` row counts only in a citation context - one of `row`, `rows`, `primitive`, `primitives`, `cites`,
`citing`, `cite`, `see`, `from`, `per`, an arrow, within forty characters of the token on the same line. That
narrowing exists because the id space collides with prose: a programme that numbers its own claims `C1`, `C2` was
counted as citing the library's `C1`, a row about an MCP tool allowlist, and a reader following that citation lands
on a technique the document never used. A bare `C<n>` in a title is a label; a row is named with a word beside it.
The class ids (`IDOR-5`) and the stack rows are unaffected - their shapes do not collide with anything.

The gate refuses on the absence of a citation and never on the quality of one: whether a citation is
apt is a reading task, and a gate that tries it will be wrong often enough to be ignored.

A file has three answers, not two. It cites a row; or it opens with a line saying `No row applies` and
the reason, which is an examined answer and is counted as one; or it is exempt because its path is in
the grandfather list. The first two are read; the third is not, and the summary line keeps them apart
so the headline number can be the read one.

The file's own answer decides. When a no-row line names a neighbouring row inside its reason - the row
it considered and rejected, or the nearest row and why it does not reach - the file is still a no-row
answer: those ids say what was looked at, not what found the finding. Only a file with no no-row line
is counted as citing.

The files that predate the rule are written down in `scripts/finding_cite_allow.txt` with the reason,
so the debt is counted and printed instead of being hidden. That list is closed: it may shrink and it
may not grow, and the count in its header is checked here, because a grandfather list that can grow
silently is the same defect as the number being zero in the first place.

Usage:
    python3 scripts/finding-cite.py --repo .            # report
    python3 scripts/finding-cite.py --repo . --strict   # exit 1 on any finding with no citation
    python3 scripts/finding-cite.py --selftest          # the seeded cases

Exit codes: 0 every finding cites a row or is grandfathered; 1 a finding cites none (--strict), or the
allow list grew past its closed count; 2 the tree cannot be read.
"""
from __future__ import annotations

import argparse
import glob
import importlib.util
import os
import re
import sys
import tempfile

ALLOW = os.path.join("scripts", "finding_cite_allow.txt")
FINDING_GLOBS = ["programmes/*/findings/**/*.md",
                 "programmes/*/reports/**/*.md"]
# A DUPECHECK.md is metadata about a report - what the programme's published list returned and what our own
# record returned - so it cites a bucket and a grep, not a library row. Counting it as a finding asks a check
# file for a primitive it cannot have; the reports it sits beside are judged as before.
NOT_A_FINDING = {"dupecheck.md"}
TOKEN = re.compile(r"[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)*-\d+|\bC\d+\b")
CAP = re.compile(r"^#\s*entries:\s*(\d+)\b", re.M)
PATH_ROW = re.compile(r"_knowledge/([a-z0-9_-]+)/primitives\.md")
NO_ROW = re.compile(r"^\s*no row applies\b.*$", re.I | re.M)

# A bare `C<n>` is the one id shape that can appear in prose for a reason that is not a citation: a programme
# numbers its own claims `C1`, `C2`, and the library has rows with those exact ids. Seven Cloudinary documents were
# counted as citing a row on that collision alone, and the row they resolved to described an unrelated technique
# (an MCP tool allowlist), which is worse than no citation because the reader follows it and lands somewhere wrong.
# So a `C<n>` counts only in a citation context: one of these words within SCOPED_CHARS of the token on its own line.
SCOPED = re.compile(r"\b(?:row|rows|primitive|primitives|cites|citing|cite|see|from|per|names?|named)\b|\u2192|->", re.I)
SCOPED_CHARS = 40
C_ROW = re.compile(r"C\d+$")


def scoped(text, tok):
    """True when the `C<n>` token appears where a row is being named, not merely where the string occurs."""
    for m in re.finditer(r"\b" + re.escape(tok) + r"\b", text):
        start = text.rfind("\n", 0, m.start()) + 1
        end = text.find("\n", m.end())
        if end == -1:
            end = len(text)
        lo = max(start, m.start() - SCOPED_CHARS)
        hi = min(end, m.end() + SCOPED_CHARS)
        if SCOPED.search(text[lo:hi]):
            return True
    return False


def load_bind(repo):
    path = os.path.join(repo, "scripts", "zt_bind.py")
    spec = importlib.util.spec_from_file_location("zt_bind_for_finding_cite", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def findings(repo):
    out = []
    for pattern in FINDING_GLOBS:
        out += sorted(glob.glob(os.path.join(repo, pattern), recursive=True))
    return [os.path.relpath(p, repo).replace(os.sep, "/") for p in out
            if os.path.basename(p).lower() not in NOT_A_FINDING]


def allow(repo):
    """(entries, closed count or None). A missing header means no cap: the selftest uses that."""
    path = os.path.join(repo, ALLOW)
    out, cap = {}, None
    if not os.path.exists(path):
        return out, cap
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    m = CAP.search(text)
    if m:
        cap = int(m.group(1))
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        out[parts[0]] = parts[1] if len(parts) > 1 else ""
    return out, cap


def citations(text, ids, stacks):
    """The row names this text carries that resolve in the library."""
    found = set()
    for tok in TOKEN.findall(text):
        if tok not in ids:
            continue
        if C_ROW.match(tok) and not scoped(text, tok):
            continue
        found.add(tok)
    low = text.lower()
    for stack, rows in stacks.items():
        for n in rows:
            s = str(n)
            if ("%s row %s" % (stack, s) in low
                    or "%s-%s" % (stack, s) in low
                    or "row %s of the %s" % (s, stack) in low):
                found.add("%s-%s" % (stack, s))
    for m in PATH_ROW.finditer(low):
        stack = m.group(1)
        if stack in stacks:
            for n in re.findall(r"\brow\s+(\d+)\b", low):
                if int(n) in stacks[stack]:
                    found.add("%s-%s" % (stack, n))
    return found


def capture(repo):
    """What run() prints, for the selftest cases that read the summary line."""
    import contextlib
    import io as _io
    buf = _io.StringIO()
    with contextlib.redirect_stdout(buf):
        run(repo, strict=False)
    return buf.getvalue()


def run(repo, strict=False):
    bind = load_bind(repo)
    ids = bind.library_ids(repo) | bind.class_row_ids(repo)
    stacks = bind.stack_rows(repo)
    allowed, cap = allow(repo)
    files = findings(repo)
    citing, no_row, grand, refused = [], [], [], []
    for rel in files:
        with open(os.path.join(repo, rel), encoding="utf-8") as fh:
            text = fh.read()
        got = citations(text, ids, stacks)
        norow = NO_ROW.search(text)
        if norow:
            # The file's own answer decides. A no-row line that names a neighbour row inside its reason is
            # still a no-row answer; the ids there say what was considered, not what found the finding.
            no_row.append((rel, norow.group(0).strip()))
        elif got:
            citing.append((rel, sorted(got)))
        elif rel in allowed:
            grand.append(rel)
        else:
            refused.append(rel)
    for rel, got in citing:
        print("CITES   %s -> %s" % (rel, ", ".join(got)))
    for rel, line in no_row:
        print("NO-ROW  %s: %s" % (rel, line))
    for rel in grand:
        print("ALLOWED %s (no row cited; %s)" % (rel, allowed.get(rel, "no reason written")))
    for rel in refused:
        print("REFUSED %s: names no library row; cite the row it comes from - a `C<n>` row, a class "
              "row id such as `IDOR-5`, or a stack row as `mattermost row 85` - or add it to %s with "
              "the reason" % (rel, ALLOW))
    grew = cap is not None and len(allowed) > cap
    if grew:
        print("REFUSED %s holds %d entries and its header closes it at %d: the grandfather list may "
              "shrink and may not grow, so a new finding must cite rather than be added here"
              % (ALLOW, len(allowed), cap))
    print("\nfinding-cite/1  findings %d  citing %d  no-row %d  examined %d  exempt %d  refused %d"
          % (len(files), len(citing), len(no_row), len(citing) + len(no_row), len(grand), len(refused)))
    if strict and (refused or grew):
        return 1
    return 0


def selftest():
    ok = 0
    total = 0
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "_knowledge", "classes", "knowledge"))
        os.makedirs(os.path.join(tmp, "_knowledge", "demo"))
        os.makedirs(os.path.join(tmp, "scripts"))
        with open(os.path.join(tmp, "_knowledge", "classes", "PRIMITIVES.md"), "w", encoding="utf-8") as fh:
            fh.write("| Id | Shape |\n| --- | --- |\n| C46 | a row |\n")
        with open(os.path.join(tmp, "_knowledge", "classes", "knowledge", "IDOR-ADMIN.md"), "w", encoding="utf-8") as fh:
            fh.write("| Id | Shape |\n| --- | --- |\n| IDOR-5 | a subresource |\n")
        with open(os.path.join(tmp, "_knowledge", "demo", "PRIMITIVES.md"), "w", encoding="utf-8") as fh:
            fh.write("| Id | Shape |\n| --- | --- |\n| 85 | a row reached by id |\n")
        with open(os.path.join(tmp, "scripts", "zt_bind.py"), "w", encoding="utf-8") as fh:
            fh.write('''import os, re
ID_ROW = re.compile(r"^\\|\\s*(C\\d+)\\s*\\|")
CLASS_ROW = re.compile(r"^\\|\\s*([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-\\d+)\\s*\\|")
PRIM_ROW = re.compile(r"^\\|\\s*(\\d+)\\s*\\|")

def library_ids(root):
    p = os.path.join(root, "_knowledge", "classes", "PRIMITIVES.md")
    return {m.group(1) for m in (ID_ROW.match(l) for l in open(p, encoding="utf-8").read().splitlines()) if m}

def class_row_ids(root):
    base = os.path.join(root, "_knowledge", "classes", "knowledge")
    ids = set()
    for name in sorted(os.listdir(base)):
        for l in open(os.path.join(base, name), encoding="utf-8").read().splitlines():
            m = CLASS_ROW.match(l)
            if m:
                ids.add(m.group(1))
    return ids

def stack_rows(root):
    out = {}
    base = os.path.join(root, "_knowledge")
    for name in sorted(os.listdir(base)):
        p = os.path.join(base, name, "PRIMITIVES.md")
        if os.path.isfile(p):
            out[name] = {int(m.group(1)) for m in (PRIM_ROW.match(l) for l in open(p, encoding="utf-8").read().splitlines()) if m}
    return out
''')
        d = os.path.join(tmp, "programmes", "demo", "reports", "finding-1-demo")
        os.makedirs(d)
        with open(os.path.join(d, "REPORT.md"), "w", encoding="utf-8") as fh:
            fh.write("# a finding that names C46\n")
        with open(os.path.join(d, "FINDING-BOOK-demo.md"), "w", encoding="utf-8") as fh:
            fh.write("# a finding that names no row at all\n")
        bind = load_bind(tmp)
        ids = bind.library_ids(tmp) | bind.class_row_ids(tmp)
        stacks = bind.stack_rows(tmp)
        cases = [
            ("a resolving id counts, an id the library does not hold does not",
             citations("see C46 and IDOR-5 and C99", ids, stacks) == {"C46", "IDOR-5"}),
            ("a stack row is citable by name, three ways",
             citations("demo row 85", ids, stacks) == {"demo-85"}
             and citations("demo-85", ids, stacks) == {"demo-85"}
             and citations("row 85 of the demo library", ids, stacks) == {"demo-85"}),
            ("a stack file path plus a row number is a citation",
             citations("see _knowledge/demo/PRIMITIVES.md, row 85", ids, stacks) == {"demo-85"}),
            ("a stack row the library does not hold is not a citation",
             citations("demo row 99", ids, stacks) == set()),
        ]
        for name, passed in cases:
            print(("PASS " if passed else "FAIL ") + name)
            ok += bool(passed)
            total += 1
        rc = run(tmp, strict=True)
        print(("PASS" if rc == 1 else "FAIL") + " a finding that names no row is refused (exit %d)" % rc)
        ok += rc == 1
        total += 1
        with open(os.path.join(d, "FINDING-BOOK-demo.md"), "w", encoding="utf-8") as fh:
            fh.write("# a finding examined and closed with no row\n\nNo row applies: the class has no\n"
                     "row and the gap is recorded here.\n")
        rc = run(tmp, strict=True)
        print(("PASS" if rc == 0 else "FAIL") + " a finding that says no row applies is examined, not refused (exit %d)" % rc)
        ok += rc == 0
        total += 1
        with open(os.path.join(d, "FINDING-BOOK-demo.md"), "w", encoding="utf-8") as fh:
            fh.write("# a finding closed with no row, naming the neighbour it rejected\n\n"
                     "No row applies: the nearest row is C46 and it does not reach this shape.\n")
        out = capture(tmp)
        passed = ("no-row 1" in out
                  and "NO-ROW  programmes/demo/reports/finding-1-demo/FINDING-BOOK-demo.md" in out
                  and "CITES   programmes/demo/reports/finding-1-demo/FINDING-BOOK-demo.md" not in out)
        print(("PASS " if passed else "FAIL ") + " a no-row answer that names a neighbour row is still a no-row answer")
        ok += bool(passed)
        total += 1
        with open(os.path.join(d, "FINDING-BOOK-demo.md"), "w", encoding="utf-8") as fh:
            fh.write("# a finding that names no row at all\n")
        with open(os.path.join(tmp, "scripts", "finding_cite_allow.txt"), "w", encoding="utf-8") as fh:
            fh.write("programmes/demo/reports/finding-1-demo/FINDING-BOOK-demo.md historical, predates the rule\n")
        rc = run(tmp, strict=True)
        print(("PASS" if rc == 0 else "FAIL") + " a grandfathered finding is counted, not refused (exit %d)" % rc)
        ok += rc == 0
        total += 1
        with open(os.path.join(tmp, "scripts", "finding_cite_allow.txt"), "w", encoding="utf-8") as fh:
            fh.write("# entries: 1\n"
                     "programmes/demo/reports/finding-1-demo/FINDING-BOOK-demo.md historical, predates the rule\n"
                     "programmes/demo/reports/finding-1-demo/REPORT.md added after the list closed\n")
        rc = run(tmp, strict=True)
        print(("PASS" if rc == 1 else "FAIL") + " a grandfather list that grows past its closed count is refused (exit %d)" % rc)
        ok += rc == 1
        total += 1
    print("\nfinding-cite selftest: %s (%d/%d)" % ("OK" if ok == total else "FAILED", ok, total))
    return 0 if ok == total else 1


def main(argv):
    ap = argparse.ArgumentParser(prog="finding-cite")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    try:
        return run(os.path.abspath(a.repo), a.strict)
    except (OSError, ValueError) as exc:
        print("finding-cite: %s" % exc)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Check that every row id cited in a map resolves, and that the ids it defines are unique.

Three findings, in the order they matter:
  A. cited but undefined        - a reader who searches for that id finds nothing.
                                  This is what produced a false `map_missing`.
  B. defined twice              - two rows fighting over one id. The per-row
                                  cross-read tables in section 8 re-list ids as
                                  first cells, so those sections are excluded.
  C. index cells naming ids that are not defined - the section 9 round index
                                  must only point at rows that exist.

A FOREIGN ID SPACE IS RESOLVED FROM THE FILE THE LINE NAMES, NOT FROM A CONSTANT.

The first version of this checker carried a table of the foreign spaces someone had remembered - how many ids
each file defined, at the time it was written - and it went wrong in the same way twice: it counted 52 class ids
against a file that now defines 62, and it did not know the second programme's map at all, so a line naming that
map and citing its I2 read as undefined. A gate that reds on a correct citation is worse than the defect it was
built to catch, because the next person turns it off.

So a citation that names a file is resolved against that file: the file's own rows are read, and if it defines the
id, the citation is real. A space nobody has seen before needs no entry anywhere, and a file that grows needs no
maintenance here. Two rules remain, and both are load-bearing rather than conveniences:
  * sections 8.1 to 8.6 of the map re-list existing row ids as first cells, so they are not definitions;
  * a class-axis id takes its context from the enclosing heading, because that table's ids are the class axis's
    and the heading is what says so.

Usage:
    python3 scripts/check-map-ids.py programmes/superdrug/SYSTEM-MAP.md
    python3 scripts/check-map-ids.py --all          # every programmes/*/SYSTEM-MAP.md and programmes/*/MAP.md
    python3 scripts/check-map-ids.py --all --prove  # the refusal and acceptance cases first, then the tree

Exit: 0 clean, 1 a finding, 2 the cases did not hold or nothing to check.
"""
import os
import re
import sys
import collections
import glob
import tempfile

ID = re.compile(r'\b([CDEGIX])(\d+)\b')
BARE = re.compile(r'^([CDEGIX])(\d+)$')
# A row may annotate its own id - `E10 **(revised 09:02, was wrong)**` - and it is still the row that defines E10.
# The definition test accepts an id followed by an annotation marker; a citation cell that names two ids at once
# (E9/E10) still does not count as a definition, which is what the prove cases hold.
DEFINED = re.compile(r'^([CDEGIX])(\d+)(?:\s*(?:\*\*|\(|\u2014|\u2013|-|:)|$)')
# A path named on a line. Only used to decide which file a citation belongs to, so a bare filename is enough:
# the tree is searched for it by basename when the written path does not resolve from the root.
MD = re.compile(r'[\w./-]+\.md\b')
# A space can also be named in words rather than by a path: the map says "the class axis carries that row" and the
# reader knows where to look. This table holds NAMES, never counts, so it cannot drift the way the old constants did;
# a space it does not know needs no entry at all when the line names a file.
SPACE_WORDS = {"C": ("class axis", "PRIMITIVES.md"), "E": ("identity-token model",)}

ROOT = "."
_RESOLVED = {}


def repo_root(map_path):
    d = os.path.dirname(os.path.abspath(map_path))
    while True:
        if os.path.isdir(os.path.join(d, "programmes")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return os.path.dirname(os.path.abspath(map_path))
        d = parent


def files_named(name):
    """Every file a written path could mean: the path from the root, then anything with that basename."""
    if name in _RESOLVED:
        return _RESOLVED[name]
    out = []
    p = os.path.join(ROOT, name)
    if os.path.isfile(p):
        out.append(p)
    base = os.path.basename(name)
    for top in ("programmes", "_knowledge", "_shared", "."):
        for d, _, fs in os.walk(os.path.join(ROOT, top)):
            if base in fs:
                q = os.path.join(d, base)
                if q not in out:
                    out.append(q)
    _RESOLVED[name] = out
    return out


def defined_in(path):
    """The ids a file defines in the first cell of one of its rows. No section exclusions: a foreign file's own
    re-list tables are its business, and the worst this can do is accept a citation the file does list."""
    if path in _RESOLVED:
        return _RESOLVED[path]
    ids = set()
    try:
        text = open(path, encoding="utf-8").read()
    except OSError:
        _RESOLVED[path] = ids
        return ids
    for line in text.split("\n"):
        if not line.startswith("|"):
            continue
        cells = [c.strip().strip("`*").strip() for c in line.strip().strip("|").split("|")]
        if cells and BARE.match(cells[0]):
            ids.add(cells[0])
    _RESOLVED[path] = ids
    return ids


def check(path):
    lines = open(path, encoding="utf-8").read().split("\n")

    def section_of(i):
        s = None
        for l in lines[:i]:
            m = re.match(r'^#{2,3} (\d+(?:\.\d+)?|[0-9]+[a-z]?)\.?\s', l)
            if m:
                s = m.group(1)
        return s

    def section_heading(i):
        for l in reversed(lines[:i]):
            if re.match(r'^#{2,3} ', l):
                return l
        return ""

    defined = collections.defaultdict(list)
    for i, l in enumerate(lines, 1):
        if not l.startswith("|"):
            continue
        if (section_of(i - 1) or "") in ("8.1", "8.2", "8.3", "8.4", "8.5", "8.6"):
            continue   # these tables re-list existing rows; not definitions
        cells = [c.strip().strip("`*").strip() for c in l.strip().strip("|").split("|")]
        if cells and DEFINED.match(cells[0]):
            m = DEFINED.match(cells[0])
            defined[m.group(1) + m.group(2)].append(i)

    cited = collections.defaultdict(set)
    for i, l in enumerate(lines, 1):
        for m in ID.finditer(l):
            cited[m.group(0)].add(i)

    def allowlisted(rid, where):
        if rid[0] == "C":
            for w in where:
                if "class axis" in section_heading(w).replace("-", " "):
                    return True
        for w in where:
            line = lines[w - 1]
            names = [n for n in MD.findall(line) if os.path.basename(n) != os.path.basename(path)]
            if names:
                # A line that names a file is judged on that file and nothing else: if the file does not define
                # the id, the citation is wrong even when the sentence also says "the class axis carries it".
                for f in (f for n in names for f in files_named(n)):
                    if rid in defined_in(f):
                        return True
                continue
            if any(word in line for word in SPACE_WORDS.get(rid[0], ())):
                return True
        return False

    undefined = sorted(r for r in cited if r not in defined and not allowlisted(r, cited[r]))
    dups = {k: v for k, v in sorted(defined.items()) if len(v) > 1}

    idx_bad = set()
    in_idx = False
    for i, l in enumerate(lines, 1):
        if re.match(r'^## 9\.', l) or re.match(r'^### 9[a-z]\.', l):
            in_idx = True
            continue
        if re.match(r'^## ', l):
            in_idx = False
        if in_idx and l.startswith("|"):
            for m in ID.finditer(l):
                r = m.group(0)
                if r not in defined and not allowlisted(r, {i}):
                    idx_bad.add(r)

    return {"path": path, "lines": lines, "defined": defined, "cited": cited,
            "undefined": undefined, "dups": dups, "idx_bad": idx_bad}


def report(res):
    lines, undefined = res["lines"], res["undefined"]
    print("file:                      ", res["path"])
    print("rows defined:              ", len(res["defined"]))
    print("distinct ids cited:        ", len(res["cited"]))
    print("A. cited but undefined:    ", len(undefined), " ".join(undefined))
    for r in undefined:
        for w in sorted(res["cited"][r])[:2]:
            print("     ", r, "line", w, ":", lines[w - 1][:110])
    print("B. defined twice:          ", len(res["dups"]), {k: v for k, v in res["dups"].items()})
    print("C. index names undefined:  ", len(res["idx_bad"]), " ".join(sorted(res["idx_bad"])))
    return 1 if (undefined or res["dups"] or res["idx_bad"]) else 0


# --- the cases ---------------------------------------------------------------------------------------------------
# Each case is a small map, checked on its own, plus the files its citations name. The acceptance cases are the
# point: the previous version refused both of them, and a check that refuses a correct citation gets turned off.

HEAD = "## 8. Rows\n\n| Id | What |\n| --- | --- |\n| G1 | a row |\n| G2 | another row |\n\n"


def case_clean():
    return HEAD + "G1 is cited here.\n", 0, "a citation of an id the map defines"


def case_undefined():
    return HEAD + "the sentence cites G99, which no row defines.\n", 1, "a citation of an id no row defines"


def case_duplicate():
    return HEAD + "| G1 | a second row fighting for the same id |\n", 1, "an id defined twice"


def case_index():
    return HEAD + "## 9. Rounds\n\n| Round | Rows |\n| --- | --- |\n| 1 | G77 |\n", 1, \
        "a section 9 index cell naming an id that does not exist"


def case_foreign_by_path():
    return HEAD + "see C60 in `_knowledge/classes/PRIMITIVES.md` for the class.\n", 0, \
        "a citation of a foreign id above any remembered count, with its file named"


def case_foreign_unseen_space():
    return HEAD + "the second programme's map names it `programmes/aswatson/MAP.md` I2.\n", 0, \
        "a citation of a foreign id space nobody wrote a table for, with its file named"


def case_foreign_unqualified():
    return HEAD + "the sentence cites I2 with no file named.\n", 1, \
        "a foreign id cited with no file named, which is what a reader cannot follow"


def case_foreign_named_in_words():
    return HEAD + "the class axis carries that row: C39, a proxy that authenticates every route.\n", 0, \
        "a class-axis id named in words on the line, which is how the map talks about its own classes"


def case_path_that_does_not_define_it():
    return HEAD + "the sentence cites C99 in `_knowledge/classes/PRIMITIVES.md`.\n", 1, \
        "a citation naming a file that does not define that id"


CASES = [case_clean, case_undefined, case_duplicate, case_index, case_foreign_by_path,
         case_foreign_unseen_space, case_foreign_named_in_words, case_foreign_unqualified,
         case_path_that_does_not_define_it]


def prove():
    global ROOT, _RESOLVED
    held = 0
    with tempfile.TemporaryDirectory(prefix="map-ids-prove-") as tmp:
        # a throwaway tree holding the two foreign files the cases cite, so the cases do not depend on tonight's map
        os.makedirs(os.path.join(tmp, "_knowledge", "classes"))
        os.makedirs(os.path.join(tmp, "programmes", "aswatson"))
        with open(os.path.join(tmp, "_knowledge", "classes", "PRIMITIVES.md"), "w", encoding="utf-8") as fh:
            fh.write("| Id | Class |\n| --- | --- |\n" + "".join("| C%d | class %d |\n" % (n, n) for n in range(1, 63)))
        with open(os.path.join(tmp, "programmes", "aswatson", "MAP.md"), "w", encoding="utf-8") as fh:
            fh.write("| Id | Row |\n| --- | --- |\n| I2 | a row of the other map |\n")
        real_root, real_resolved = ROOT, _RESOLVED
        for case in CASES:
            text, want, name = case()
            path = os.path.join(tmp, "map.md")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
            ROOT, _RESOLVED = tmp, {}
            res = check(path)
            got = 1 if (res["undefined"] or res["dups"] or res["idx_bad"]) else 0
            ok = got == want
            held += ok
            print("  %s  %-64s exit %d, wanted %d" % ("held" if ok else "MISSED", name, got, want))
        ROOT, _RESOLVED = real_root, real_resolved
    if held != len(CASES):
        print("map-ids  prove  FAILED  %d of %d cases held: the check cannot be trusted on the tree until they do."
              % (held, len(CASES)))
        return 1
    print("map-ids  prove  CLEAN  %d of %d cases held, including both foreign spaces and the path-qualified refusal"
          % (held, len(CASES)))
    return 0


def main(argv):
    global ROOT
    args = [a for a in argv if not a.startswith("--")]
    flags = {a for a in argv if a.startswith("--")}
    if "--prove" in flags and prove():
        return 1
    if "--all" in flags:
        found = sorted(glob.glob(os.path.join(ROOT, "programmes", "*", "SYSTEM-MAP.md")) +
                       glob.glob(os.path.join(ROOT, "programmes", "*", "MAP.md")))
        args = found
    if not args:
        print("map-ids  NOTHING TO CHECK: no map was named and no programme carries one.")
        return 2
    rc = 0
    for path in args:
        ROOT = repo_root(path)
        _RESOLVED.clear()
        rc = max(rc, report(check(path)))
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

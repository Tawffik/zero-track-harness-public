#!/usr/bin/env python3
"""system-check - fail when the estate stops running on one system.

Four questions, one answer each, and every defect names the file and the line:

  1. STAGE. A stage token in a file that speaks the work ladder must be one of S0-S6, and the
     name beside it must be the name the ladder gives it. A token from another family in a work
     file is the defect: the file has borrowed a vocabulary it does not own.
  2. COUNT. The lane count is the registry's, and no other file states a different one. This
     delegates to scripts/registry.py --check and scripts/registry-counts.py rather than
     re-implementing them: one rule, one implementation.
  3. STATE. One file is the state. A line that says "the current state is X" where X is not it, a
     line that sends a lane to a different first work file, and a second file carrying a STATE
     stamp are all the same defect: a reader sent to a file that does not own the answer.
  4. GATE. Every gate declared in _shared/SYSTEM.json has a sha256, and the sha256 is recomputed
     from the bytes in the tree. A gate whose bytes moved is a gate nobody pinned.

And one loop closed across the two copies: every sha256 printed in _shared/SYSTEM.md must be
declared in _shared/SYSTEM.json, and every gate sha256 in the json must appear in the document. A
document and a machine copy that drift apart is how "we are on the same gate" stops meaning
anything.

    python3 scripts/system-check.py --repo .
    python3 scripts/system-check.py --repo . --json
    python3 scripts/system-check.py --prove    # plant each defect, then judge the tree: a gate that
                                               # cannot fail is not a gate, so this one shows its red

Exit: 0 clean, 1 at least one defect, 2 cannot check (no declaration file).
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

DECLARATION = os.path.join("_shared", "SYSTEM.json")
DOCUMENT = os.path.join("_shared", "SYSTEM.md")

STAGE_TOKEN = re.compile(r"(?<![\w.])S(\d{1,2})(?![\w])")
STAGE_CONTEXT = re.compile(r"stage|pipeline|ladder|rung|gate", re.I)
# The ladder has fifteen rungs. A token numbered above the top rung is not a stage in any
# family, and judging it produces a defect nobody can fix: the fix is to stop reading a
# scenario id as a stage. Same for the shapes below, which are how this estate writes a
# scenario id, a source id and a document label.
def stage_defect(rel, n, line, family, allowed, vocabs):
    """The stage defect on one line, or None. Shared with the control so both judge alike."""
    for m in STAGE_TOKEN.finditer(line):
        sid = "S" + m.group(1)
        ladder = None
        mk = LADDER_MARK.search(line[:m.start()])
        if mk:
            ladder = mk.group(1).lower()
        if ladder:
            want = {s["id"] for s in vocabs[ladder]["stages"]}
            if sid in want:
                continue
            return ("%s line %d says %s after `%s`; the %s ladder has no %s"
                    % (rel, n, sid, ladder, ladder, sid))
        if sid in allowed:
            continue
        if not is_stage_token(line, m):
            continue
        return ("%s line %d says %s; a %s file may only use %s - write `work %s` or "
                "`lifecycle %s` if the token means one of those ladders"
                % (rel, n, sid, family, "/".join(sorted(allowed)), sid, sid))
    return None


CONTROL_FIXTURES = [
    # (line, family, is this a defect?)
    ("| the pipeline runs stage S12 then stops |", "work", True),      # a real misuse still fires
    ("| SW-M-AZ-03 | negative `:69` | S56 `:683` |", "work", False),   # a scenario row is not a stage
    ("| the ladder is S1 to S15 |", "work", True),                     # bare, and above the work ladder
    ("| lifecycle S9 is where the draft is written |", "work", False), # explicit, and S9 exists
    ("| work S3 is the measurement step |", "work", False),            # explicit, work ladder
    ("| lifecycle S99 is not a rung |", "work", True),                 # explicit does not license a fake rung
]


def run_control(vocabs):
    """Judge the fixtures with the same function the repository is judged with."""
    allowed = {s["id"] for s in vocabs["work"]["stages"]}
    bad = []
    for line, family, want in CONTROL_FIXTURES:
        got = stage_defect("<control>", 1, line, family, allowed, vocabs) is not None
        if got != want:
            bad.append("control: %r should%s be a defect and was%s"
                       % (line, "" if want else " not", "" if got else " not"))
    return bad


STAGE_TOP_RUNG = 15
SCENARIO_LINE_REF = re.compile(r"\bS\d{1,2}\b`?\s*:?\s*`?:\d+")
DOC_LABEL = re.compile(r"[A-Z][A-Z-]*\s+S\d{1,2}\b")
PAREN_SOURCE_REF = re.compile(r"\(S\d{1,2}(?:\s*,\s*S\d{1,2})*\)")
# A token may say which ladder it belongs to. `lifecycle S9` is judged against the lifecycle
# vocabulary wherever it appears; `work S3` against the work vocabulary. A bare token is
# judged against the file's own family, which is what makes a bare one a defect in a work
# file: it is ambiguous, and ambiguity is the thing being fixed.
LADDER_MARK = re.compile(r"(lifecycle|work)\s+$", re.I)


def is_stage_token(line, m):
    """Is this S-token being used as a lifecycle stage, or as something else that looks like one?"""
    digits = m.group(1)
    if int(digits) > STAGE_TOP_RUNG:
        return False                      # above the last rung: cannot be a stage anywhere
    if digits.startswith("0"):
        return False                      # S01/S04 is this estate's scenario-id spelling
    sid = "S" + digits
    if "[A: %s" % sid in line:
        return False                      # a source citation, not a stage
    if SCENARIO_LINE_REF.search(line):
        return False                      # a scenario row citing a line: S56 `:683`
    if PAREN_SOURCE_REF.search(line):
        return False                      # (S10, S11) - a source list, not a stage
    window = line[max(0, m.start() - 24):m.end()]
    if DOC_LABEL.search(window):
        return False                      # SYSTEM-MAP S8, BOARD S3 - a document label
    return True


STAGE_HEADING = re.compile(r"^###\s+(S\d{1,2})\s*[-:]\s*(.+?)\s*$")
STATE_IS = re.compile(r"the (?:current|live) state is\s+`([^`]+)`", re.I)
FIRST_WORK = re.compile(r"first work file is\s+`?([A-Za-z0-9_./-]+)", re.I)
STATE_STAMP = re.compile(r"^STATE\s+20\d\d-\d\d-\d\dT", re.M)
HEX64 = re.compile(r"\b[0-9a-f]{64}\b")
LANE_CLAIM = re.compile(r"(?<![\w./-])(\d+)\s+lane(?:s|\(s\))?(?=$|[^A-Za-z0-9])", re.I)
TASK_CLAIM = re.compile(r"(?<![\w./-])(\d+)\s+task(?:s|\(s\))?(?=$|[^A-Za-z0-9])", re.I)

SKIP_DIRS = {".git", "node_modules", "dist", "build", ".venv", "__pycache__"}


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def walk_markdown(repo):
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if name.endswith(".md"):
                yield os.path.relpath(os.path.join(root, name), repo)


def family_files(repo, spec):
    seen, out = set(), []
    for rel in spec.get("files", []):
        if os.path.isfile(os.path.join(repo, rel)) and rel not in seen:
            seen.add(rel)
            out.append(rel)
    for pattern in spec.get("globs", []):
        for hit in sorted(glob.glob(os.path.join(repo, pattern))):
            rel = os.path.relpath(hit, repo)
            if rel not in seen:
                seen.add(rel)
                out.append(rel)
    return out


# ---------------------------------------------------------------- 1. the stage ladder

def check_stages(repo, decl):
    defects, read_files = [], []
    vocabs = decl["vocabularies"]
    work = vocabs["work"]
    work_ids = {s["id"] for s in work["stages"]}
    work_names = {s["id"]: s["name"] for s in work["stages"]}
    any_family = set(decl.get("any_family", []))
    owned = {}
    for family, spec in vocabs.items():
        for rel in family_files(repo, spec):
            owned.setdefault(rel, family)

    # the ladder itself: a heading that renames a stage is a second vocabulary
    method = work.get("source")
    if method and os.path.isfile(os.path.join(repo, method)):
        for n, line in enumerate(read(os.path.join(repo, method)).splitlines(), 1):
            m = STAGE_HEADING.match(line)
            if not m:
                continue
            sid, name = m.group(1), m.group(2).strip()
            want = work_names.get(sid)
            if want is None:
                defects.append("%s line %d names %s, which is not in the work ladder %s"
                               % (method, n, sid, "/".join(sorted(work_ids))))
            elif name.lower() != want.lower():
                defects.append("%s line %d names %s '%s'; the ladder names it '%s'"
                               % (method, n, sid, name, want))

    # every S-token in every markdown file must belong to that file's family
    for rel in walk_markdown(repo):
        family = owned.get(rel, "work")
        allowed = {s["id"] for s in vocabs[family]["stages"]}
        if rel in any_family:
            allowed = {s["id"] for spec in vocabs.values() for s in spec["stages"]}
        for n, line in enumerate(read(os.path.join(repo, rel)).splitlines(), 1):
            # A token on a line that is not talking about stages is not judged: S3 is also a bucket,
            # and a gate that fails on a word it misread is switched off the first night it fires.
            if not STAGE_CONTEXT.search(line):
                continue
            d = stage_defect(rel, n, line, family, allowed, vocabs)
            if d:
                defects.append(d)
    read_files = sorted(owned)
    return defects, read_files


# ---------------------------------------------------------------- 2. the count

def check_counts(repo):
    defects, ran = [], []
    for script in ("scripts/registry.py", "scripts/registry-counts.py"):
        path = os.path.join(repo, script)
        if not os.path.isfile(path):
            defects.append("%s is missing, so the lane count has no instrument" % script)
            continue
        args = [sys.executable, path, "--repo", repo]
        if script.endswith("registry.py"):
            args.append("--check")
        proc = subprocess.run(args, capture_output=True, text=True)
        ran.append({"script": script, "exit": proc.returncode})
        if proc.returncode != 0:
            for line in (proc.stderr or proc.stdout).strip().splitlines():
                if line.strip():
                    defects.append(line.strip())
    return defects, ran


# ---------------------------------------------------------------- 3. the state file

def check_state(repo, decl):
    defects, read_files = [], []
    state_file = decl["state_file"]
    for rel in walk_markdown(repo):
        text = read(os.path.join(repo, rel))
        read_files.append(rel)
        lines = text.splitlines()
        for n, line in enumerate(lines, 1):
            m = STATE_IS.search(line)
            if m and m.group(1).strip() != state_file:
                defects.append("%s line %d says the current state is `%s`; it is `%s`"
                               % (rel, n, m.group(1).strip(), state_file))
            m = FIRST_WORK.search(line)
            if m and m.group(1).strip().strip("`") != state_file:
                defects.append("%s line %d sends a lane to `%s` as the first work file; it is `%s`"
                               % (rel, n, m.group(1).strip().strip("`"), state_file))
            claim = line.replace("STATE-NOW.md", "")
            if "STATE-NOW.md" in line and "pointer" not in line.lower() and \
                    re.search(r"(?:is|as|be)\s+(?:the\s+)?(?:current\s+|live\s+|authoritative\s+)?(?:state|first work file)"
                              r"|first work file is", claim, re.I):
                defects.append("%s line %d names STATE-NOW.md as state; that file stopped carrying state "
                               "on 2026-12-14 and points at `%s`" % (rel, n, state_file))
        if rel != state_file and STATE_STAMP.search(text):
            n = text[:STATE_STAMP.search(text).start()].count("\n") + 1
            defects.append("%s line %d carries a STATE stamp; `%s` is the only file that may"
                           % (rel, n, state_file))
    return defects, read_files


# ---------------------------------------------------------------- 4. the gates

def check_gates(repo, decl, strict=False):
    defects, rows = [], []
    pins_path = os.path.join(repo, "_shared", "GATE-PINS.json")
    pins = {}
    if os.path.isfile(pins_path):
        try:
            pins = json.loads(read(pins_path)).get("pins", {})
        except json.JSONDecodeError:
            defects.append("_shared/GATE-PINS.json is not valid json, so no external gate is pinned")
    for gate in decl.get("gates", []):
        job, want = gate["job"], gate["sha256"]
        row = {"job": job, "path": gate.get("path"), "declared": want, "commit": gate.get("commit"),
               "state": "unchecked"}
        if gate.get("external"):
            pinned = pins.get(job)
            if pinned and pinned != want:
                defects.append("_shared/GATE-PINS.json pins %s at %s; %s declares %s"
                               % (job, pinned, DECLARATION, want))
                row["state"] = "pin disagrees"
            else:
                row["state"] = "attested (%s), not verified here" % (gate.get("attested_by") or "no lane")
            rows.append(row)
            continue
        path = os.path.join(repo, gate["path"])
        if not os.path.isfile(path):
            defects.append("%s is the %s gate and is not in the tree" % (gate["path"], job))
            row["state"] = "missing"
            rows.append(row)
            continue
        got = sha256(path)
        if got != want:
            defects.append("%s is not the %s gate: %s declares %s, the bytes hash to %s"
                           % (gate["path"], job, DECLARATION, want, got))
            row["state"] = "bytes moved"
        else:
            row["state"] = "verified"
        row["found"] = got
        if not gate.get("commit"):
            row["state"] = "hashed, no commit"
            if strict:
                defects.append("%s is declared with a sha256 and no commit sha; a hash without a commit is not a pin"
                               % gate.get("path"))
        rows.append(row)
    return defects, rows


# ---------------------------------------------------------------- the loop between the two copies

def check_document(repo, decl):
    defects = []
    path = os.path.join(repo, DOCUMENT)
    if not os.path.isfile(path):
        return ["%s is missing: the readable half of the system is not in the tree" % DOCUMENT]
    text = read(path)
    declared = {g["sha256"] for g in decl.get("gates", [])}
    for n, line in enumerate(text.splitlines(), 1):
        for h in HEX64.findall(line):
            if h not in declared:
                defects.append("%s line %d prints a sha256 that %s does not declare: %s"
                               % (DOCUMENT, n, DECLARATION, h))
    for gate in decl.get("gates", []):
        if gate["sha256"] not in text:
            defects.append("%s declares a %s gate at %s that %s never prints"
                           % (DECLARATION, gate["job"], gate["sha256"], DOCUMENT))
    # the document is a claimant: it may not state a lane count the registry does not
    registry = os.path.join(repo, decl["registry"])
    if os.path.isfile(registry):
        lanes = tasks = None
        for line in read(registry).splitlines():
            if line.lstrip().startswith("- **"):
                m = LANE_CLAIM.search(line)
                if m and lanes is None:
                    lanes = int(m.group(1))
                m = TASK_CLAIM.search(line)
                if m and tasks is None:
                    tasks = int(m.group(1))
        for n, line in enumerate(text.splitlines(), 1):
            m = LANE_CLAIM.search(line)
            if m and lanes is not None and int(m.group(1)) != lanes:
                defects.append("%s line %d states %s lane(s); %s states %d"
                               % (DOCUMENT, n, m.group(1), decl["registry"], lanes))
            m = TASK_CLAIM.search(line)
            if m and tasks is not None and int(m.group(1)) != tasks:
                defects.append("%s line %d states %s task(s); %s states %d"
                               % (DOCUMENT, n, m.group(1), decl["registry"], tasks))
    return defects


# ---------------------------------------------------------------- the whole check

def check(repo, strict=False):
    path = os.path.join(repo, DECLARATION)
    if not os.path.isfile(path):
        return None, ["%s is missing; nothing declares the vocabulary, the state file or the gates" % DECLARATION]
    try:
        decl = json.loads(read(path))
    except json.JSONDecodeError as exc:
        return None, ["%s is not valid json (%s)" % (DECLARATION, exc)]
    stage_defects, stage_files = check_stages(repo, decl)
    count_defects, counts_ran = check_counts(repo)
    state_defects, state_files = check_state(repo, decl)
    gate_defects, gates = check_gates(repo, decl, strict)
    doc_defects = check_document(repo, decl)
    # The control runs on every invocation, not on request. A check whose control is optional
    # is how 52 false positives survived long enough to look like a finding: the number was
    # reported and the proof was a flag nobody passed.
    control_failures = run_control(decl["vocabularies"])
    stage_defects = stage_defects + control_failures
    return {
        "defects": stage_defects + count_defects + state_defects + gate_defects + doc_defects,
        "control": "pass" if not control_failures else "FAIL",
        "by_check": {"stage": len(stage_defects), "count": len(count_defects),
                     "state": len(state_defects), "gate": len(gate_defects), "document": len(doc_defects)},
        "stage_files": len(stage_files),
        "state_files": len(state_files),
        "counts": counts_ran,
        "gates": gates,
    }, []


def prove():
    """Plant each defect in a throwaway copy and check that the gate goes red on it."""
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cases, failures = [], []

    def stage_tree():
        tmp = tempfile.mkdtemp(prefix="system-check-")
        decl_path = os.path.join(here, "_shared/SYSTEM.json")
        wanted = ["_shared/SYSTEM.json", "_shared/SYSTEM.md", "_shared/LANE-REGISTRY.md",
                  "_knowledge/METHOD.md", "BOOT.md", "scripts/system-check.py",
                  "scripts/registry.py", "scripts/registry-counts.py"]
        try:
            wanted += [g["path"] for g in json.loads(read(decl_path)).get("gates", []) if not g.get("external")]
        except (OSError, json.JSONDecodeError):
            pass
        for rel in wanted:
            src = os.path.join(here, rel)
            if not os.path.isfile(src):
                continue
            dst = os.path.join(tmp, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst)
        # the delegates are not what is under test here; a clean no-op stands in for them
        for rel in ("scripts/registry.py", "scripts/registry-counts.py"):
            dst = os.path.join(tmp, rel)
            if os.path.isfile(dst):
                open(dst, "w", encoding="utf-8").write("import sys\nsys.exit(0)\n")
        return tmp

    def expect(name, mutate, want):
        tmp = stage_tree()
        try:
            mutate(tmp)
            result, errors = check(tmp)
            got = 2 if result is None else (1 if result["defects"] else 0)
            cases.append({"case": name, "want": want, "got": got,
                          "first": (result["defects"][0] if result and result["defects"] else
                                    (errors[0] if errors else ""))})
            if got != want:
                failures.append(name)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def add(path, text):
        def run(tmp):
            p = os.path.join(tmp, path)
            open(p, "a", encoding="utf-8").write(text)
        return run

    def edit(path, old, new):
        def run(tmp):
            p = os.path.join(tmp, path)
            body = read(p)
            open(p, "w", encoding="utf-8").write(body.replace(old, new, 1))
        return run

    def drop(tmp):
        os.remove(os.path.join(tmp, "_shared/SYSTEM.json"))

    def plant_moved_gate(tmp):
        p = os.path.join(tmp, "_shared/SYSTEM.json")
        body = read(p)
        decl = json.loads(body)
        want = [g["sha256"] for g in decl["gates"] if not g.get("external")][0]
        open(p, "w", encoding="utf-8").write(body.replace(want, "0" * 64, 1))

    expect("a stage from another family in a work file",
           add("BOOT.md", "\nwe are at stage S9 on this target\n"), 1)
    expect("a renamed stage in the ladder", edit("_knowledge/METHOD.md",
                                                 "### S4 - Identity and permission map",
                                                 "### S4 - Identity map"), 1)
    expect("a second file claiming to be state",
           add("BOOT.md", "\nThe current state is `_shared/STATE-OLD.md`.\n"), 1)
    expect("a lane sent to the pointer as first work file",
           add("BOOT.md", "\nits first work file is `STATE-NOW.md`\n"), 1)
    expect("a gate whose bytes moved", plant_moved_gate, 1)
    expect("a document printing an undeclared hash",
           add("_shared/SYSTEM.md", "\nthe gate is %s\n" % ("a" * 64)), 1)
    expect("no declaration at all", drop, 2)
    expect("a declared gate missing from the tree",
           lambda tmp: os.remove(os.path.join(tmp, "scripts/ahead.py")), 1)
    return cases, failures


def main(argv=None):
    ap = argparse.ArgumentParser(description="fail when the estate stops running on one system")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--prove", action="store_true",
                    help="plant each defect in a throwaway copy and require the check to fire on it; "
                         "says nothing about the tree you are standing in")
    ap.add_argument("--clean", action="store_true",
                    help="judge the tree only; this is the half that goes green after the pointer edits")
    ap.add_argument("--strict", action="store_true",
                    help="also fail a gate that carries a sha256 with no commit sha")
    args = ap.parse_args(argv)

    if args.prove:
        cases, failures = prove()
        for c in cases:
            print("%s %-48s want %d, got %d%s" % ("PASS" if c["want"] == c["got"] else "FAIL",
                                                  c["case"], c["want"], c["got"],
                                                  "" if c["want"] == c["got"] else "  -> " + c["first"][:120]))
        if failures:
            print("system-check: %d of %d planted case(s) did not fire" % (len(failures), len(cases)))
            return 1
        print("system-check: PROVEN  %d of %d planted case(s) fire; this proves the gate, not the tree"
              % (len(cases), len(cases)))
        return 0

    result, errors = check(args.repo, args.strict)
    if result is None:
        for e in errors:
            print("system-check: %s" % e, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=1, ensure_ascii=False))
        return 1 if result["defects"] else 0
    if result["defects"]:
        for d in result["defects"]:
            print("system-check: %s" % d, file=sys.stderr)
        b = result["by_check"]
        print("system-check: FAIL  %d defect(s) - stage %d, count %d, state %d, gate %d, document %d "
              "(control %s)"
              % (len(result["defects"]), b["stage"], b["count"], b["state"], b["gate"], b["document"],
                 result.get("control", "?")),
              file=sys.stderr)
        return 1
    print("system-check: CLEAN  stage %d file(s), state %d file(s), %d gate(s) (%s); control %s"
          % (result["stage_files"], result["state_files"], len(result["gates"]),
             ", ".join("%s %s" % (g["job"], g["state"]) for g in result["gates"]),
             result.get("control", "?")))
    return 0


if __name__ == "__main__":
    sys.exit(main())

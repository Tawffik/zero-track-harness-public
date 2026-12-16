#!/usr/bin/env python3
"""verifier-count - the number "17 verifiers" gets a file that owns it, or it is not a number.

    python3 scripts/verifier-count.py --write          # count from the ABH checkout, write gates/VERIFIER-COUNT.json
    python3 scripts/verifier-count.py --check          # the committed count still matches the tree
    python3 scripts/verifier-count.py --prove          # planted cases

Why. His drawing's VERIFY node says "17 verifiers plus a falsifier". No file owned the number: `rg verifier`
in the harness returned nothing, and the count moved with whoever was talking. A number that no file owns is a
claim, and this estate's rule is that a proven claim carries its path.

What it counts, and where each comes from:

  verifier modules   `bughunter/tools/verifiers/*.py` in the ABH checkout, excluding `base.py`, `__init__.py`
                     and `__main__.py` - the files that fetch and judge. The checkout is the pin named in
                     `gates/SOURCE-ROOTS.json` (`abh-pin`) or `--abh PATH`.
  gate checks        `CHECKS` in the harness's `app/gate.py`, read as source, not imported.
  falsifier          `bughunter/agents/falsifier.md` if it exists: the drawing's second half.

The output also carries the commit the checkout is at, so a count read months later says which tree it
counted. `--check` fails when the committed number differs from the tree's, which is the only way "17" can
stay honest: either it matches, or the drawing drops the number.
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

OUT = os.path.join("gates", "VERIFIER-COUNT.json")
SKIP = {"base.py", "__init__.py", "__main__.py", "seal.py", "sra_seal.py"}

# The fifteen classes, copied into this tree on 2026-12-15 so the count is a fact about a commit a fresh clone has.
# Before this, `abh_path()` fell through to `/tmp/abh-pub` and `/tmp/Agentic-Bug-Hunter` when nothing pinned a
# checkout, and `gates/SOURCE-ROOTS.json` - the file the docstring above names as the pin - has never existed in this
# tree. So on a fresh clone the number was counted from a directory that clone does not have, and the drawing's 17 was
# checked against a temporary checkout. The gate measured something the repository did not contain.
VENDORED = os.path.join("verification", "verifiers")
PIN = os.path.join("verification", "PIN.json")


def vendored_dir(repo):
    """The vendored verifier directory in this tree, or ""."""
    d = os.path.join(repo, VENDORED)
    return d if os.path.isdir(d) else ""


def pin_doc(repo):
    try:
        return json.loads(open(os.path.join(repo, PIN), encoding="utf-8").read())
    except (OSError, ValueError):
        return None


def verifiers_of(root):
    """The directory holding the verifier modules, for either shape of source: a checkout or the vendored copy."""
    if not root:
        return ""
    for cand in (os.path.join(root, "bughunter", "tools", "verifiers"), root,
                 os.path.join(root, "verification", "verifiers")):
        if os.path.isdir(cand) and os.path.basename(cand) == "verifiers":
            return cand
    return ""


def source_of(abh, repo=""):
    """Where the count was read from, said so that a reader can tell a checkout on this box from this tree."""
    vdir = verifiers_of(abh)
    if vdir and repo and os.path.abspath(vdir) == os.path.abspath(os.path.join(repo, VENDORED)):
        up = (pin_doc(repo) or {}).get("upstream") or {}
        return {"vendored": True, "dir": os.path.relpath(vdir, repo).replace(os.sep, "/"),
                "upstream": up.get("repo"), "commit": up.get("commit") or "not found",
                "commit_kind": "the upstream commit the copy was taken from, not this tree's HEAD"}
    return {"vendored": False, "checkout": abh or "not found", "commit": git_head(abh) if abh else "not found"}


def pin_defects(repo):
    """Every way the vendored copy disagrees with its pin. A copy that drifts from the pin is a count of something else."""
    pin = pin_doc(repo)
    if pin is None:
        return ["%s is absent or does not parse, so the vendored copy has nothing to be checked against" % PIN]
    vdir = vendored_dir(repo)
    if not vdir:
        return ["%s is absent, so there is nothing vendored to check" % VENDORED]
    out = []
    files = pin.get("files") or {}
    for name, meta in sorted(files.items()):
        path = os.path.join(vdir, name)
        if not os.path.isfile(path):
            out.append("%s: pinned and absent from the tree" % name)
            continue
        got = hashlib.sha256(open(path, "rb").read()).hexdigest()
        if got != (meta or {}).get("sha256"):
            out.append("%s: sha256 %s, pin says %s" % (name, got[:12], str((meta or {}).get("sha256"))[:12]))
    fal = pin.get("falsifier") or {}
    if fal.get("path"):
        fp = os.path.join(repo, fal["path"])
        if not os.path.isfile(fp):
            out.append("%s: pinned and absent from the tree" % fal["path"])
        elif hashlib.sha256(open(fp, "rb").read()).hexdigest() != fal.get("sha256"):
            out.append("%s: sha256 does not match the pin" % fal["path"])
    counted = set(pin.get("counted") or [])
    present = set(f for f in os.listdir(vdir) if f.endswith(".py"))
    for name in sorted(present - set(files)):
        out.append("%s: in the tree and not in the pin" % name)
    for name in sorted(counted - present):
        out.append("%s: in the pin's counted list and absent from the tree" % name)
    return out



def harness_path(repo):
    """The harness repo, which owns app/gate.py: `zt` in SOURCE-ROOTS.json, else this repo."""
    if os.path.isfile(os.path.join(repo, "app", "gate.py")):
        return repo                      # this repo is the harness: never guess past it
    cfg = os.path.join(repo, "gates", "SOURCE-ROOTS.json")
    if os.path.isfile(cfg):
        try:
            roots = json.loads(open(cfg, encoding="utf-8").read())
        except Exception:
            roots = {}
        if roots.get("zt") and os.path.isfile(os.path.join(roots["zt"], "app", "gate.py")):
            return roots["zt"]
    for guess in (os.environ.get("ZT_HARNESS", ""), "/tmp/zth"):
        if guess and os.path.isfile(os.path.join(guess, "app", "gate.py")):
            return guess
    return ""


def abh_path(repo, given):
    if given:
        return given
    cfg = os.path.join(repo, "gates", "SOURCE-ROOTS.json")
    if os.path.isfile(cfg):
        try:
            roots = json.loads(open(cfg, encoding="utf-8").read())
        except Exception:
            roots = {}
        for name in ("abh-pin", "abh"):
            if roots.get(name) and os.path.isdir(roots[name]):
                return roots[name]
    for guess in ("/tmp/abh-pub", "/tmp/Agentic-Bug-Hunter"):
        if os.path.isdir(guess):
            return guess
    return ""


def git_head(path):
    try:
        r = subprocess.run(["git", "-C", path, "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
        return r.stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def count(abh, harness_repo, repo=""):
    verifiers_dir = verifiers_of(abh)
    modules = []
    if os.path.isdir(verifiers_dir):
        modules = sorted(f[:-3] for f in os.listdir(verifiers_dir)
                         if f.endswith(".py") and f not in SKIP)
    checks = []
    gate = os.path.join(harness_repo, "app", "gate.py") if harness_repo else ""
    if gate and os.path.isfile(gate):
        m = re.search(r"CHECKS\s*=\s*\(([^)]*)\)", open(gate, encoding="utf-8").read(), re.S)
        if m:
            checks = re.findall(r"\"([a-z_]+)\"", m.group(1))
    # The falsifier is the drawing's second half and it is vendored beside the classes, so this field is a fact about
    # this tree too: a checkout's own agents directory, or the vendored copy next to the vendored verifiers.
    falsifier = (os.path.isfile(os.path.join(abh, "bughunter", "agents", "falsifier.md"))
                 or os.path.isfile(os.path.join(os.path.dirname(verifiers_dir), "agents", "falsifier.md")))
    return {
        "schema": "zt-verifier-count/1",
        "generated_by": "scripts/verifier-count.py",
        "source": source_of(abh, repo),
        "verifier_modules": len(modules),
        "verifier_names": modules,
        "gate_checks": len(checks) if harness_repo else None,
        "gate_check_names": checks if harness_repo else [],
        "gate_source": (os.path.join(harness_repo, "app", "gate.py") if harness_repo else
                        "not counted: no harness checkout on this box"),
        "falsifier_present": falsifier,
        "note": "The drawing says 17 verifiers. This file owns the number: it is verifier_modules above, "
                "counted from the checkout named in source, and the drawing drops 17 unless it equals this.",
    }


def write(repo, abh):
    """Write the count, or refuse and leave the committed one alone.

    A writer with no checkout to count from does not write a count of zero - it writes nothing. Until 2026-12-15 it
    did: `--write` on a box without the ABH checkout replaced the file that owns the number with
    `verifier_modules: 0`, `verifier_names: []`, `gate_checks: null` and `falsifier_present: false`, and then died on
    the line that prints the result, so the number the estate cites was destroyed by a command that reported a
    traceback. A zero here is not a count, it is the absence of one, and absence must not overwrite a number.
    """
    if not abh or not os.path.isdir(abh):
        return None
    doc = count(abh, harness_path(repo), repo)
    os.makedirs(os.path.join(repo, "gates"), exist_ok=True)
    text = json.dumps(doc, indent=1, sort_keys=True) + "\n"
    path = os.path.join(repo, OUT)
    old = open(path, encoding="utf-8").read() if os.path.isfile(path) else None
    if old != text:
        open(path, "w", encoding="utf-8").write(text)
    return doc


# The fields that are compared, and why the two name lists are among them. The number alone cannot see a
# substitution: replace `xss.py` with `xss2.py` and the count stays fifteen while the fifteen verifiers a reader
# trusts are no longer the ones counted. Until 2026-12-15 only the three scalars were compared, so that swap was
# green. The lists are the evidence the number stands on, so they are compared with it.
COMPARED = ("verifier_modules", "verifier_names", "gate_checks", "gate_check_names", "falsifier_present")


def pin_state(repo):
    """Which half of the source is missing: no checkout on this box, or no pin in this tree naming one.

    They are different facts and they used to read the same. The docstring above names `gates/SOURCE-ROOTS.json`
    as where the checkout is pinned, and that file is not in this tree at all - so a box without the clone and a
    tree without the pin both printed `no ABH checkout on this box`, and only the first of them is about the box.
    A reader who cannot tell them apart cannot fix either.
    """
    cfg = os.path.join(repo, "gates", "SOURCE-ROOTS.json")
    if not os.path.isfile(cfg):
        return "gates/SOURCE-ROOTS.json is absent from this tree, so no pin names the checkout either"
    try:
        roots = json.loads(open(cfg, encoding="utf-8").read())
    except Exception as exc:
        return "gates/SOURCE-ROOTS.json does not parse (%s)" % exc
    for name in ("abh-pin", "abh"):
        if roots.get(name):
            return "gates/SOURCE-ROOTS.json pins `%s` at %s, which is not on this box" % (name, roots[name])
    return "gates/SOURCE-ROOTS.json names no `abh-pin`"


def check(repo, abh):
    """The committed count is the number; a box without the checkout reads it and says so.

    A count is a fact about a commit, not about the box the check runs on. So: with a checkout, the committed
    file must match a fresh count; without one, the committed file is the answer and the difference is reported
    as UNVERIFIED - never as a defect, because a red suite on a box that simply has no clone teaches people to
    ignore the suite.

    Returns (defects, compared). `compared` is the part that was missing: without a checkout nothing was compared,
    and the caller used to print `ok: the committed count matches the tree it names` anyway - a sentence that
    claims a comparison the run never made, in the same output that says UNVERIFIED. A reader takes the last line.
    """
    path = os.path.join(repo, OUT)
    if not os.path.isfile(path):
        return ["%s is missing; run --write" % OUT], False
    committed = json.loads(open(path, encoding="utf-8").read())
    if not abh or not os.path.isdir(abh):
        print("UNVERIFIED no ABH checkout on this box: reading the committed count (%d verifier modules, "
              "falsifier %s) from %s rather than recounting - %s"
              % (committed.get("verifier_modules") or 0, committed.get("falsifier_present"), OUT, pin_state(repo)))
        return [], False
    doc = count(abh, harness_path(repo), repo)
    defects = pin_defects(repo) if source_of(abh, repo).get("vendored") else []
    for key in COMPARED:
        if committed.get(key) != doc.get(key):
            defects.append("%s: committed %r, tree %r" % (key, committed.get(key), doc.get(key)))
    return defects, True


def prove():
    import shutil
    import tempfile

    root = tempfile.mkdtemp(prefix="verifier-count-")
    abh = os.path.join(root, "abh")
    vdir = os.path.join(abh, "bughunter", "tools", "verifiers")
    os.makedirs(vdir)
    os.makedirs(os.path.join(abh, "bughunter", "agents"))
    for name in ("base.py", "__init__.py", "idor.py", "cors.py", "ssti.py"):
        open(os.path.join(vdir, name), "w").write("x = 1\n")
    open(os.path.join(abh, "bughunter", "agents", "falsifier.md"), "w").write("role\n")
    os.makedirs(os.path.join(root, "app"))
    open(os.path.join(root, "app", "gate.py"), "w").write('CHECKS = ("attempts", "knowledge", "scope")\n')
    cases = []
    doc = write(root, abh)
    cases.append(("three verifier modules counted, base skipped", doc["verifier_modules"], 3))
    cases.append(("three gate checks read from source", doc["gate_checks"], 3))
    cases.append(("the falsifier is seen", doc["falsifier_present"], True))
    cases.append(("after --write the count is current", check(root, abh)[0], []))
    cases.append(("a checkout means the count was compared, not only read", check(root, abh)[1], True))
    open(os.path.join(vdir, "xss.py"), "w").write("x = 1\n")
    cases.append(("a new module makes the committed count stale, count and names both",
                  len(check(root, abh)[0]), 2))
    # A substitution keeps the number and changes what it counts. This is the case the scalar comparison could
    # not see, and it is the one that matters: fifteen is only worth anything if it is the same fifteen.
    os.remove(os.path.join(vdir, "xss.py"))
    os.rename(os.path.join(vdir, "idor.py"), os.path.join(vdir, "idor2.py"))
    swapped = check(root, abh)[0]
    cases.append(("a renamed module with the same count is refused", len(swapped), 1))
    cases.append(("that refusal names the module list", "verifier_names" in (swapped[0] if swapped else ""), True))
    os.rename(os.path.join(vdir, "idor2.py"), os.path.join(vdir, "idor.py"))
    cases.append(("putting the name back makes it current again", check(root, abh)[0], []))
    # No checkout: the committed file is read and said to be uncompared, and nothing claims a match.
    cases.append(("with no checkout the committed count is read, not refused", check(root, "")[0], []))
    cases.append(("with no checkout nothing is compared", check(root, "")[1], False))
    cases.append(("the unverified message names the absent pin, not only the box",
                  "SOURCE-ROOTS" in pin_state(root), True))
    before = open(os.path.join(root, OUT), encoding="utf-8").read()
    cases.append(("with no checkout --write refuses instead of writing a zero", write(root, ""), None))
    cases.append(("a refused --write left the committed count untouched",
                  open(os.path.join(root, OUT), encoding="utf-8").read() == before, True))
    cases.append(("the untouched file still carries its modules",
                  json.loads(open(os.path.join(root, OUT), encoding="utf-8").read())["verifier_modules"], 3))
    shutil.rmtree(root, ignore_errors=True)
    bad = 0
    for name, got, want in cases:
        ok = got == want
        bad += 0 if ok else 1
        print("%-52s %s" % (name, "ok" if ok else "FAIL got %r want %r" % (got, want)))
    print("verifier-count/1  prove  %d/%d cases hold" % (len(cases) - bad, len(cases)))
    return 0 if bad == 0 else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="the file that owns the verifier count")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--abh", default="")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--prove", action="store_true")
    args = ap.parse_args(argv)
    abh = abh_path(args.repo, args.abh)
    if not abh:
        # No checkout on this box: count the copy in this tree, which is the whole point of vendoring it.
        abh = vendored_dir(args.repo)
    # The cases run first and the tree is judged in the same run, which is the shape every other gate here uses
    # (`method-instance --prove`, `state-source-gate --prove`, `lifecycle-claims --prove`). Until 2026-12-15
    # `--prove` returned before judging, and the loop ran `--check`, so this gate's six cases ran only when a
    # person typed them and `_shared/GATE-STATE.md` recorded the gate as unproven on every run.
    if args.prove:
        rc = prove()
        if rc != 0:
            return rc
    if args.write:
        doc = write(args.repo, abh)
        if doc is None:
            print("REFUSED  %s is not written: there is no ABH checkout on this box to count the verifiers from, "
                  "and a count of zero is the absence of a count rather than a number. The committed file is "
                  "untouched. Name the checkout with --abh PATH or a pin in gates/SOURCE-ROOTS.json." % OUT)
            return 2
        print("wrote %s: %d verifier modules, %s gate checks, falsifier %s, from %s"
              % (OUT, doc["verifier_modules"], doc["gate_checks"] if doc["gate_checks"] is not None else "not counted",
                 "present" if doc["falsifier_present"] else "absent", doc["source"]["commit"]))
    defects, compared = check(args.repo, abh)
    for d in defects:
        print("DEFECT %s" % d)
    if defects:
        return 1
    if compared:
        print("ok: the committed count matches the tree it names")
    else:
        print("UNVERIFIED: the committed count was read, not compared - nothing in this run counted the verifiers, "
              "so this run says nothing about whether the number is still right")
    return 0


if __name__ == "__main__":
    sys.exit(main())

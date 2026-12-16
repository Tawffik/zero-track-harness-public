"""Planted cases for the vendored verifier layer: the count is a fact about a commit a fresh clone has.

The item is "the verifier layer is outside the repository - the count the drawing got wrong is still a number read from
a temporary checkout". So the cases that matter are the ones about a tree with nothing on the box: before this change
`scripts/verifier-count.py` fell through to `/tmp/abh-pub` when nothing pinned a checkout, and a fresh clone therefore
counted the verifiers from a directory it did not have. Every case here builds a throwaway tree and asks the counter
what it says about that tree alone.

The last case reads the committed `gates/VERIFIER-COUNT.json` in this repository, because the defect being fixed is a
sentence in that file: its `source` named `/tmp/abh-pub`.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TOOL = REPO / "scripts" / "verifier-count.py"

NAMES = ["auth_bypass", "business_logic", "cache_poison", "cors", "graphql_idor", "idor", "llm_exfil",
         "mass_assignment", "oob", "redirect", "sensitive_file", "sqli", "ssrf", "ssti", "xss"]
SKIP = ["base.py", "__init__.py", "__main__.py", "seal.py", "sra_seal.py"]


def run(root, *args):
    p = subprocess.run([sys.executable, str(TOOL), "--repo", root] + list(args), capture_output=True, text=True)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def vendored_tree(tmp, names=None):
    """A tree that carries the fifteen classes and a pin, and no checkout anywhere on the box."""
    names = names or NAMES
    vdir = os.path.join(tmp, "verification", "verifiers")
    os.makedirs(vdir)
    os.makedirs(os.path.join(tmp, "verification", "agents"))
    os.makedirs(os.path.join(tmp, "scripts"))
    os.makedirs(os.path.join(tmp, "gates"))
    files = {}
    for name in [n + ".py" for n in names] + SKIP:
        with open(os.path.join(vdir, name), "w") as fh:
            fh.write("# %s\nx = 1\n" % name)
        files[name] = {"sha256": hashlib.sha256(("# %s\nx = 1\n" % name).encode()).hexdigest(),
                       "bytes": len(("# %s\nx = 1\n" % name).encode())}
    fal = os.path.join(tmp, "verification", "agents", "falsifier.md")
    with open(fal, "w") as fh:
        fh.write("---\nname: falsifier\n---\n")
    pin = {"schema": "zt-verifier-pin/1", "upstream": {"repo": "Tawffik/Agentic-Bug-Hunter", "commit": "a471dd6"},
           "vendored_at": "verification/verifiers", "counted": [n + ".py" for n in names], "skipped": SKIP,
           "verifier_modules": len(names), "files": files,
           "falsifier": {"path": "verification/agents/falsifier.md",
                         "sha256": hashlib.sha256(open(fal, "rb").read()).hexdigest()}}
    with open(os.path.join(tmp, "verification", "PIN.json"), "w") as fh:
        json.dump(pin, fh, indent=1)


def c_a_fresh_tree_counts_its_own_fifteen(tmp):
    vendored_tree(tmp)
    rc, out = run(tmp, "--write")
    if rc != 0:
        return False, out
    doc = json.load(open(os.path.join(tmp, "gates", "VERIFIER-COUNT.json")))
    src = doc.get("source") or {}
    ok = (doc["verifier_modules"] == 15 and doc["falsifier_present"] is True
          and src.get("vendored") is True and src.get("dir") == "verification/verifiers"
          and "/tmp" not in json.dumps(src) and src.get("upstream") == "Tawffik/Agentic-Bug-Hunter")
    return ok, json.dumps({"modules": doc["verifier_modules"], "source": src})


def c_the_committed_count_is_clean_after_a_write(tmp):
    vendored_tree(tmp)
    run(tmp, "--write")
    rc, out = run(tmp, "--check")
    return rc == 0 and "ok: the committed count matches" in out, out


def c_a_drifted_vendored_file_is_refused(tmp):
    vendored_tree(tmp)
    run(tmp, "--write")
    path = os.path.join(tmp, "verification", "verifiers", "xss.py")
    with open(path, "a") as fh:
        fh.write("# edited after the pin\n")
    rc, out = run(tmp, "--check")
    return rc == 1 and "sha256" in out and "xss.py" in out, out


def c_an_unpinned_module_is_refused(tmp):
    vendored_tree(tmp)
    run(tmp, "--write")
    with open(os.path.join(tmp, "verification", "verifiers", "xss2.py"), "w") as fh:
        fh.write("# a sixteenth\n")
    rc, out = run(tmp, "--check")
    return rc == 1 and "not in the pin" in out, out


def c_a_tree_with_neither_a_clone_nor_a_copy_writes_nothing(tmp):
    os.makedirs(os.path.join(tmp, "scripts"))
    os.makedirs(os.path.join(tmp, "gates"))
    rc, out = run(tmp, "--write")
    absent = not os.path.exists(os.path.join(tmp, "gates", "VERIFIER-COUNT.json"))
    return rc == 2 and absent and "REFUSED" in out, out


def c_the_committed_count_in_this_repo_names_no_temporary_checkout(tmp):
    """The regression guard on the real file: the number the drawing cites may not be read from outside the tree."""
    path = os.path.join(str(REPO), "gates", "VERIFIER-COUNT.json")
    if not os.path.isfile(path):
        return False, "gates/VERIFIER-COUNT.json is missing"
    doc = json.load(open(path))
    src = doc.get("source") or {}
    ok = (src.get("vendored") is True and src.get("dir") == "verification/verifiers"
          and "/tmp" not in json.dumps(src) and doc.get("verifier_modules") == 15)
    return ok, json.dumps({"modules": doc.get("verifier_modules"), "source": src})


def case(name, fn):
    tmp = tempfile.mkdtemp()
    try:
        ok, detail = fn(tmp)
    except Exception as exc:
        ok, detail = False, "%s: %s" % (type(exc).__name__, exc)
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else "\n      " + str(detail).replace("\n", "\n      ")))
    return ok


if __name__ == "__main__":
    cases = [("a fresh tree counts its own fifteen, from inside the tree", c_a_fresh_tree_counts_its_own_fifteen),
             ("the committed count is clean after a write", c_the_committed_count_is_clean_after_a_write),
             ("a vendored file that drifted from the pin is refused", c_a_drifted_vendored_file_is_refused),
             ("a module the pin does not carry is refused", c_an_unpinned_module_is_refused),
             ("a tree with neither a clone nor a copy writes nothing",
              c_a_tree_with_neither_a_clone_nor_a_copy_writes_nothing),
             ("the committed count in this repo names no temporary checkout",
              c_the_committed_count_in_this_repo_names_no_temporary_checkout)]
    results = [case(n, f) for n, f in cases]
    print("\n%d/%d cases behaved" % (sum(results), len(results)))
    raise SystemExit(0 if all(results) else 1)

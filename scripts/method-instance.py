#!/usr/bin/env python3
"""method-instance/1 - a per-target lifecycle derives from the fixed base, or this gate refuses it.

The owner's rule, 2026-12-09: the lifecycle is a fixed base, customised per target, and per target it is
derived, not rebuilt. The failure it names is not a bad document but a document that stops being read: a
base is written, a target copies it, the base moves, and the copy goes on saying what the base used to say
while reading as current.

The instance set is not a second taxonomy. `_knowledge/METHOD.md` says which file carries a target's stage:
`_knowledge/targets/<target>/PIPELINE.md`, read with the ledger open, where the base says which stage comes
next and the ledger says which stage the target is in. So this gate reads the path the base itself names,
and a new family of per-target files would have to be named by the base before it is covered here.

Two properties, both structural, neither a reading of the prose:

  M1  the instance names the base. A file that carries the stages and never points at `METHOD.md` was
      rebuilt from a copy of it; the next edit to the base reaches nothing, which is the defect.
  M2  no section of the instance is mostly the base's words. For every section of at least 40 words, the
      share of its 6-word shingles that also occur anywhere in the base must stay under 0.30.

Why those two numbers. Measured on 2026-12-09 against the five instances in the tree: the highest section
is superdrug's section 4 at 0.081, and the longest run of words any instance shares with the base is 17,
a base phrase quoted once inside a target cell. A section copied from the base scores 1.0. The bar at 0.30
is four times the worst real section and a third of a copied one, so it refuses the copy without touching
anything the tree actually does. A lane that needs a base rule quoted in a per-target file cites the
section instead, and the rule stays in the file that owns it.

Nothing here grades prose: no sentence is judged for being good, true or useful, only for being the base's
own words in a second place. A section that reads badly and is the target's own scores near zero and passes.

Where the line sits, and why it is a boundary rather than a hole. This refuses the copy and the near-copy. A
section that rewrites the base in its own words drops under the bar and passes, and that is the gate declining
a judgement it would make badly: a gate that grades prose is wrong often enough to be read as noise, and noise
gets skipped, which is how the copy this gate exists to catch gets through. The rewrite is a reader's job, and
M1's pointer is what puts the base in front of that reader.

Why this paragraph is worded as a boundary and not as a list of gaps: the first version named only what the gate does
not catch, and a limit described only as a gap reads as an admission that nothing enforces it. A boundary says what
the gate decides and what the decision costs; a hole says only what falls through.

    python3 scripts/method-instance.py --repo .            # the tree
    python3 scripts/method-instance.py --repo . --prove    # the refusal cases first, then the tree
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile

BASE = os.path.join("_knowledge", "METHOD.md")
INSTANCES = os.path.join("_knowledge", "targets", "*", "PIPELINE.md")
SHINGLE = 6
MIN_WORDS = 40
BAR = 0.30
TOKEN = re.compile(r"[a-z0-9_./`-]+")


def words(text):
    return TOKEN.findall(text.lower())


def shingles(tokens, n=SHINGLE):
    return {tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1)}


def sections(text):
    """(heading, body) per section, split at any markdown heading line."""
    out, head, body = [], "(preamble)", []
    for line in text.splitlines():
        if line.startswith("#"):
            if head != "(preamble)" or body:
                out.append((head, "\n".join(body)))
            head, body = line.strip(), []
        else:
            body.append(line)
    out.append((head, "\n".join(body)))
    return out


def longest_shared(tokens, base_tokens):
    """The longest run of consecutive words this text shares with the base, for the refusal message."""
    best, best_at = 0, 0
    prev = [0] * (len(base_tokens) + 1)
    for i in range(1, len(tokens) + 1):
        cur = [0] * (len(base_tokens) + 1)
        for j in range(1, len(base_tokens) + 1):
            if tokens[i - 1] == base_tokens[j - 1]:
                cur[j] = prev[j - 1] + 1
                if cur[j] > best:
                    best, best_at = cur[j], i
        prev = cur
    return best, " ".join(tokens[max(0, best_at - best):best_at])


def check(repo):
    """(instances_read, defects, worst) - defects are (relpath, rule, why)."""
    base_path = os.path.join(repo, BASE)
    if not os.path.isfile(base_path):
        return 0, [], None, f"the base {BASE} is not in the tree, so there is nothing to derive from"
    base_text = open(base_path, encoding="utf-8", errors="replace").read()
    base_tokens = words(base_text)
    base_shingles = shingles(base_tokens)
    paths = sorted(p for p in
                   (os.path.join(d, f) for d, _, fs in os.walk(os.path.join(repo, "_knowledge", "targets"))
                    for f in fs if f == "PIPELINE.md"))
    defects, worst = [], (0.0, "")
    for path in paths:
        rel = os.path.relpath(path, repo).replace(os.sep, "/")
        text = open(path, encoding="utf-8", errors="replace").read()
        if "METHOD.md" not in text:
            defects.append((rel, "M1", "carries the stages and never names `_knowledge/METHOD.md`: it was "
                                        "rebuilt from a copy of the base, so an edit to the base reaches nothing"))
        for heading, body in sections(text):
            toks = words(body)
            if len(toks) < MIN_WORDS:
                continue
            sh = shingles(toks)
            if not sh:
                continue
            share = len(sh & base_shingles) / len(sh)
            if share > worst[0]:
                worst = (share, f"{rel} {heading}")
            if share >= BAR:
                run, phrase = longest_shared(toks, base_tokens)
                defects.append((rel, "M2", f"section `{heading}` is {share:.2f} of the base's words against a "
                                           f"{BAR:.2f} bar, and shares a {run}-word run with it: \"{phrase[:120]}\" - "
                                           f"cite the base section instead of restating it"))
    return len(paths), defects, worst, ""


def run(repo, quiet=False):
    count, defects, worst, fatal = check(repo)
    if fatal:
        print(f"method-instance/1  NOT MEASURED - {fatal}")
        return 2
    if count == 0:
        print(f"method-instance/1  NOT MEASURED - no per-target ledger under _knowledge/targets/*/PIPELINE.md, so a "
              f"CLEAN here would be a green over zero files")
        return 2
    if defects:
        print(f"method-instance/1  base={BASE}  instances={count}  REFUSED ({len(defects)})")
        for rel, rule, why in defects:
            print(f"  {rule}  {rel}  {why}")
        print("  A per-target lifecycle derives from the base: name it, and carry only what is this target's.")
        return 1
    if not quiet:
        print(f"method-instance/1  base={BASE}  instances={count}  CLEAN  every instance names the base and none of "
              f"its sections is base text (highest {worst[0]:.3f} against a {BAR:.2f} bar, {worst[1]})")
    return 0


def prove():
    """The refusal cases, on throwaway trees built from the real base, with the control run first."""
    here = os.path.dirname(os.path.abspath(__file__))
    real = os.path.join(os.path.dirname(here), BASE)
    if not os.path.isfile(real):
        print(f"method-instance/1  prove  NOT MEASURED - {BASE} is not in this tree, so the cases cannot be built")
        return 2
    base_text = open(real, encoding="utf-8", errors="replace").read()
    # The planted defect is a genuine section of the base, not a sentence written to look like one.
    section = ""
    for heading, body in sections(base_text):
        if heading.startswith("## The pipeline"):
            section = heading + "\n" + body
            break
    if len(words(section)) < MIN_WORDS:
        print("method-instance/1  prove  NOT MEASURED - the base no longer carries a '## The pipeline' section to "
              "copy, so the planted case would be a sentence nobody can recognise as the base's")
        return 2
    derived = ("# PIPELINE.md - fixture\n\n"
               "**Stage: S2 - estate recon.** Set against `_knowledge/METHOD.md`, which says which stage comes next.\n\n"
               "## 1. Stage state\n\n"
               "| Stage | State | The number that proves it | Where it is written |\n"
               "| --- | --- | --- | --- |\n"
               "| S0 Authorisation | done | 7 in-scope assets, named list, read 2026-12-09 | `SCOPE.md` |\n"
               "| S2 Estate recon | partial: 2 of 7 assets | 41 hosts from certificate transparency, 2 with a dated "
               "snapshot | `recon/` |\n\n"
               "## 2. What is dark\n\n"
               "The console answers 401 on every tenant route before it resolves a resource, measured 2026-12-09 in "
               "31 requests with a 404 control on an invented prefix, so route existence is not reachable here.\n")
    cases = [("a derived instance that names the base and carries only this target's numbers", derived, 0),
             ("a section copied from the base, with the base named in the file", derived + "\n" + section, 1),
             ("the same copied section with the base never named", derived.replace("`_knowledge/METHOD.md`", "") + "\n" + section, 1),
             ("a rebuilt instance that carries the base's stages and no pointer to it",
              "# PIPELINE.md - fixture\n\n## 1. Stage state\n\n" + section, 1)]
    held, results = 0, []
    with tempfile.TemporaryDirectory(prefix="method-instance-prove-") as tmp:
        for what, text, want in cases:
            root = os.path.join(tmp, "case")
            os.makedirs(os.path.join(root, "_knowledge", "targets", "fixture"), exist_ok=True)
            os.makedirs(os.path.join(root, "_knowledge"), exist_ok=True)
            open(os.path.join(root, BASE), "w", encoding="utf-8").write(base_text)
            open(os.path.join(root, "_knowledge", "targets", "fixture", "PIPELINE.md"), "w", encoding="utf-8").write(text)
            p = subprocess.run([sys.executable, os.path.join(here, "method-instance.py"), "--repo", root],
                               capture_output=True, text=True)
            ok = p.returncode == want
            held += ok
            results.append((what, p.returncode, want, ok, (p.stdout.strip().splitlines() or [""])[-1][:160]))
        # The negative control: a gate that passes over an empty tree cannot refuse anything.
        empty = os.path.join(tmp, "empty")
        os.makedirs(os.path.join(empty, "_knowledge"), exist_ok=True)
        open(os.path.join(empty, BASE), "w", encoding="utf-8").write(base_text)
        p = subprocess.run([sys.executable, os.path.join(here, "method-instance.py"), "--repo", empty],
                           capture_output=True, text=True)
        ok = p.returncode == 2
        held += ok
        results.append(("a tree with no instance at all", p.returncode, 2, ok,
                        (p.stdout.strip().splitlines() or [""])[-1][:160]))
    for what, got, want, ok, said in results:
        print(f"{'PASS' if ok else 'FAIL'}  {what}: exit {got}, wanted {want}")
        if not ok:
            print(f"      gate said: {said}")
    print(f"method-instance/1  prove  {held}/{len(results)} cases hold")
    return 0 if held == len(results) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(prog="method-instance")
    ap.add_argument("--repo", default=".", help="the tree whose per-target ledgers are read")
    ap.add_argument("--prove", action="store_true", help="run the refusal cases first, then the tree")
    a = ap.parse_args(argv)
    if a.prove:
        rc = prove()
        if rc != 0:
            return rc
    return run(a.repo)


if __name__ == "__main__":
    sys.exit(main())

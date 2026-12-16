#!/usr/bin/env python3
"""sha-cite - a commit a patch note cites has to exist in the repository the note names.

A patch note is our own claim about our own commit, so it is the one place where a hash is not a
content address or somebody else's upstream commit: it is a pointer to work we say we did. On
2026-12-07 one of those notes cited a commit that exists in no repository, and the claim had already
been repeated in a report before anyone read it back from git. This is the read-back.

The rule this gate is built on, and the reason it has two ways to say "I cannot answer": a claim about the
repository made from a checkout that cannot see the repository is the same class of defect as a green printed over a
gate that never read anything. Both teach a reader to ignore the gate. So a checkout that cannot answer - a shallow
object store, or an origin that is not a repository on a host - says NOT MEASURED, names what it could not read, and
exits 6; it never reports absence as fact.

The second defect came out of that: a hash means nothing without its repository. On 2026-12-07 the
same forty hashes were read against the wrong repository and thirty-seven of them came back absent,
because the estate lives in one repository and memory lives in another. A citation that does not name
its repository is refused here, and every line this prints names the repository it checked.

    python3 scripts/sha-cite.py --repo .            # exit 1 on a citation that does not resolve
    python3 scripts/sha-cite.py --repo . --prove    # the refusal cases first, then the tree

How a note names its repository: a line `**Repo:** `owner/name`` (or `repo: owner/name`), or the
`**Base:** `owner/name` at `sha`` header the patch notes already carry. The last declaration before a
citation governs that citation, so a note that cites two repositories is read correctly; with one
declaration it governs the whole note.
There is no default: the estate is
`Tawffik/bounty-targets` and the memory notes are `Tawffik/agent-reference`, and a checker that
guesses between them is the defect this gate exists for.

Scope is `_shared/patches/*.md` on purpose. A capture or a prior-art note quotes other projects'
commits, and a content hash is not a commit; both would drown a wider scan in tokens that are not
claims, which is how a gate becomes noise and then becomes ignored.
"""
from __future__ import annotations

import argparse
import datetime
import glob
import os
import re
import subprocess
import sys
import tempfile

CITE = re.compile(r'(?:commits?|pushed|landed|merged|reverted)\s+(?:as|at|in|to)?\s*`?([0-9a-f]{7,12})`?', re.I)
REPO_DECL = re.compile(r'(?:\*\*)?\b(?:repo|base)\b(?:\*\*)?\s*[:=]\s*(?:\*\*)?\s*`?([A-Za-z0-9_.\-]+/[A-Za-z0-9_.\-]+)`?', re.I)
# `owner/name` out of an origin that names a host: https://host/owner/name(.git), ssh://git@host/owner/name(.git),
# or the scp form git@host:owner/name(.git). A filesystem path is not a repository name, and reading `/tmp/f` as
# "tmp/f" is how this gate came to refuse every citation in a checkout whose origin was a local clone: it said the
# note cited "Tawffik/bounty-targets" and the checkout was "tmp/f", which is a claim about a repository that does
# not exist. A path origin now says NOT MEASURED with the path in the reason instead.
ORIGIN = re.compile(r'^(?:[a-z][a-z0-9+.\-]*://(?:[^@/]+@)?[^/]+/|(?:[^@/]+@)?[^/:]+:)'
                    r'([A-Za-z0-9_.\-]+)/([A-Za-z0-9_.\-]+?)(?:\.git)?/?$', re.I)


def origin_repo(path):
    """(owner/name, why) for this checkout, read from its origin remote.

    `name` is None when the origin cannot name a repository on a host, and then `why` says what it was: a checkout
    that cannot say which repository it is cannot judge a citation's repository either, so the caller says NOT
    MEASURED rather than inventing a name out of a path.
    """
    p = subprocess.run(["git", "-C", path, "remote", "get-url", "origin"], capture_output=True, text=True)
    if p.returncode != 0:
        return None, "it has no origin remote"
    url = p.stdout.strip()
    m = ORIGIN.search(url)
    if not m:
        return None, ("its origin is `%s`, which names no repository on a host: a filesystem path is not a "
                      "repository name, so no citation here can be tied to one" % url)
    return f"{m.group(1)}/{m.group(2)}", ""


def log_defect(repo, objects, repo_name, defects, checked):
    """Write what fired, where it ran, and the defect lines, into the checkout's git directory.

    A red gate is normally reproduced by running the same command in the same tree. This one was not: it
    fired once inside the loop's pinned worktree and then read CLEAN on the same commit, so the record
    has to be written where the failure happened, not reconstructed afterwards. `.git` is the place that
    is never committed and never makes the tree dirty, and it is resolved through `--git-common-dir` so a
    run inside a pinned worktree still appends to the one log a person will look at. Returns the path, or
    None when it could not be written; a log that cannot be written never changes the verdict.
    """
    try:
        out = subprocess.run(["git", "-C", objects, "rev-parse", "--git-common-dir"],
                             capture_output=True, text=True, timeout=15)
        base = out.stdout.strip() if out.returncode == 0 else ""
        if not base:
            base = os.path.join(repo, ".git")
        if not os.path.isabs(base):
            base = os.path.abspath(os.path.join(objects, base))
        head = subprocess.run(["git", "-C", objects, "rev-parse", "HEAD"],
                              capture_output=True, text=True, timeout=15).stdout.strip()
        path = os.path.join(base, "sha-cite-failures.log")
        with open(path, "a", encoding="utf-8") as f:
            f.write("--- %s  cwd=%s  objects=%s  head=%s  repo=%s  %d defect(s) of %d citation(s)\n"
                    % (datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                       os.getcwd(), objects, head or "?", repo_name, len(defects), checked))
            for repo_label, rel, n, what in defects:
                f.write("    repo %s  %s:%s  %s\n" % (repo_label, rel, n, what))
    except (OSError, subprocess.SubprocessError):
        return None
    return path


def shallow(objects):
    """True when the object store cannot be asked about a commit older than its depth.

    A `--depth 1` fetch (how CI gets a checkout, and how a lane gets one when it wants speed) holds one commit and
    nothing before it. Every citation to an older commit is then absent for a reason that says nothing about the
    repository, and this gate used to report that absence as "is not a commit in <repo>" - a claim about the world
    made from a checkout that could not see the world. The selftest's own control went red on exactly that in a
    shallow clone on 2026-12-09.
    """
    p = subprocess.run(["git", "-C", objects, "rev-parse", "--is-shallow-repository"],
                       capture_output=True, text=True, timeout=15)
    return p.returncode == 0 and p.stdout.strip() == "true"


def resolves(objects, tok):
    p = subprocess.run(["git", "-C", objects, "cat-file", "-e", tok + "^{commit}"],
                       capture_output=True, text=True)
    return p.returncode == 0


def repo_for(text, pos, decls):
    """The repository named nearest before this citation; failing that, the note's only one."""
    before = [d for d in decls if d[0] < pos]
    if before:
        return before[-1][1]
    if len(decls) == 1:
        return decls[0][1]
    return None


def check(repo, objects, repo_name, notes):
    """(citations checked, defects, unreadable).

    A defect is (repo label, file, line, what is wrong). `unreadable` holds the citations this checkout cannot
    answer for - a shallow object store with the commit outside its depth - which are neither a defect nor a pass.
    """
    checked, defects, unreadable = 0, [], []
    is_shallow = shallow(objects)
    for path in notes:
        rel = os.path.relpath(path, repo)
        text = open(path, encoding="utf-8").read()
        decls = [(m.start(), m.group(1)) for m in REPO_DECL.finditer(text)]
        for m in CITE.finditer(text):
            tok = m.group(1)
            if re.fullmatch(r"[0-9]+", tok) and not resolves(objects, tok):
                # A bare number in prose ("landed 3 commits"), not a hash. A hash that happens to be all decimal
                # digits is still a hash: skipping it read a real citation as zero citations, which is how this
                # gate's own case failed once in fifteen runs on 2026-12-09 - `CLEAN 0 commit citation(s) in 1
                # patch note(s)` - and it would have read a real all-digit citation in a patch note the same way.
                continue
            checked += 1
            n = text.count("\n", 0, m.start()) + 1
            line = text.splitlines()[n - 1].strip()[:120]
            named = repo_for(text, m.start(), decls)
            if not named:
                defects.append((repo_name or "unnamed", rel, n,
                                f"cites `{tok}` and the note names no repository, so the hash means nothing. "
                                f"Add `**Repo:** `owner/name`` to the note (estate: Tawffik/bounty-targets, "
                                f"memory: Tawffik/agent-reference): {line}"))
                continue
            if repo_name and named.lower() != repo_name.lower():
                defects.append((named, rel, n,
                                f"cites `{tok}` in {named}, and this checkout is {repo_name}. A hash from "
                                f"{named} cannot be read here; check it in that repository: {line}"))
                continue
            if not repo_name:
                defects.append((named, rel, n,
                                f"cites `{tok}` in {named}, and the checkout at {objects} has no origin "
                                f"remote, so no citation can be tied to a repository here: {line}"))
                continue
            if not resolves(objects, tok):
                if is_shallow:
                    unreadable.append((named, rel, n, tok))
                    continue
                defects.append((named, rel, n,
                                f"cites `{tok}`, which is not a commit in {named}: {line}"))
    return checked, defects, unreadable


def _prove_once():
    """One attempt at the four refusal cases. Returns (held, total, unparsed, log lines)."""
    cases = [("a note that names the repository its hash lives in", "**Repo:** `{r}`\n\nlanded at `{s}`\n", 0),
             ("a note that cites a hash and names no repository", "landed at `{s}`\n", 1),
             ("a note that names a different repository", "**Repo:** `Tawffik/agent-reference`\n\nlanded at `{s}`\n", 1),
             ("a note whose hash is not a commit anywhere", "**Repo:** `{r}`\n\nlanded at `deadbeefcafe`\n", 1)]
    held, unparsed, log = 0, 0, []
    with tempfile.TemporaryDirectory(prefix="sha-cite-prove-") as tmp:
        subprocess.run(["git", "init", "-q", tmp], check=True)
        subprocess.run(["git", "-C", tmp, "config", "user.email", "prove@example.invalid"], check=True)
        subprocess.run(["git", "-C", tmp, "config", "user.name", "sha-cite prove"], check=True)
        open(os.path.join(tmp, "f.txt"), "w", encoding="utf-8").write("x\n")
        subprocess.run(["git", "-C", tmp, "add", "f.txt"], check=True)
        subprocess.run(["git", "-C", tmp, "commit", "-qm", "seed"], check=True)
        sha = subprocess.run(["git", "-C", tmp, "rev-parse", "--short=8", "HEAD"],
                             capture_output=True, text=True, check=True).stdout.strip()
        if not resolves(tmp, sha):
            return None, len(cases), 0, ["the throwaway repository cannot resolve its own commit %s" % sha]
        if resolves(tmp, "deadbeefcafe"):
            return None, len(cases), 0, ["the resolver answers yes to `deadbeefcafe`, which is not a commit in "
                                         "the throwaway repository"]
        name = "Tawffik/fixture-repo"
        subprocess.run(["git", "-C", tmp, "remote", "add", "origin", "https://github.com/%s.git" % name], check=True)
        notes_dir = os.path.join(tmp, "_shared", "patches")
        os.makedirs(notes_dir, exist_ok=True)
        for what, body, want in cases:
            path = os.path.join(notes_dir, "case.md")
            open(path, "w", encoding="utf-8").write("# case\n\n" + body.format(r=name, s=sha))
            checked, defects, _unreadable = check(tmp, tmp, name, [path])
            if checked == 0:
                unparsed += 1
            ok = checked == 1 and len(defects) == want
            held += 1 if ok else 0
            log.append("  %s  %s: %d defect(s), wanted %d" % ("held" if ok else "FAIL", what, len(defects), want))
            if not ok:
                for d in defects:
                    log.append("        %s:%s  %s" % (d[1], d[2], d[3][:150]))
    held, total, unparsed, log = _prove_shallow(held, len(cases), unparsed, log)
    held, total, unparsed, log = _prove_path_origin(held, total, unparsed, log)
    held, total, unparsed, log = _prove_all_digit_sha(held, total, unparsed, log)
    return held, total, unparsed, log


def _prove_shallow(held, total, unparsed, log):
    """The case the shallow branch exists for: a commit outside a shallow clone's depth is not a defect.

    A note that cites a commit the checkout cannot see must be NOT MEASURED there, never "not a commit in the
    repository". Proved on a real shallow clone of a throwaway repository, because the defect is about what a
    shallow object store can answer, and a fixture that simulates it would prove nothing.
    """
    total += 1
    with tempfile.TemporaryDirectory(prefix="sha-cite-shallow-") as tmp:
        src = os.path.join(tmp, "src")
        os.makedirs(src)
        subprocess.run(["git", "init", "-q", src], check=True)
        subprocess.run(["git", "-C", src, "config", "user.email", "prove@example.invalid"], check=True)
        subprocess.run(["git", "-C", src, "config", "user.name", "sha-cite prove"], check=True)
        for name, body in (("one.txt", "one\n"), ("two.txt", "two\n")):
            open(os.path.join(src, name), "w", encoding="utf-8").write(body)
            subprocess.run(["git", "-C", src, "add", name], check=True)
            subprocess.run(["git", "-C", src, "commit", "-qm", name], check=True)
        old = subprocess.run(["git", "-C", src, "rev-parse", "--short=8", "HEAD~1"],
                             capture_output=True, text=True, check=True).stdout.strip()
        shallow_dir = os.path.join(tmp, "shallow")
        subprocess.run(["git", "clone", "-q", "--depth", "1", "file://" + src, shallow_dir], check=True)
        if not shallow(shallow_dir):
            log.append("  FAIL  the fixture clone is not shallow, so the case measured nothing")
            return held, total, unparsed, log
        name = "Tawffik/fixture-repo"
        notes_dir = os.path.join(shallow_dir, "_shared", "patches")
        os.makedirs(notes_dir, exist_ok=True)
        path = os.path.join(notes_dir, "case.md")
        open(path, "w", encoding="utf-8").write("# case\n\n**Repo:** `%s`\n\nlanded at `%s`\n" % (name, old))
        checked, defects, unreadable = check(shallow_dir, shallow_dir, name, [path])
        ok = checked == 1 and not defects and len(unreadable) == 1
        held += 1 if ok else 0
        log.append("  %s  a commit outside a shallow clone's depth is NOT MEASURED, not a defect: "
                   "%d defect(s), %d unreadable, wanted 0 and 1" % ("held" if ok else "FAIL", len(defects),
                                                                   len(unreadable)))
        if not ok:
            for d in defects:
                log.append("        %s:%s  %s" % (d[1], d[2], d[3][:150]))
    return held, total, unparsed, log


def _prove_path_origin(held, total, unparsed, log):
    """A checkout whose origin is a filesystem path is NOT MEASURED with that path in the reason.

    Proved by running the gate itself, not by calling origin_repo: the defect was a verdict the whole command
    printed, and a unit check on the parser would not have caught the run that refused every citation as coming
    from another repository.
    """
    total += 1
    with tempfile.TemporaryDirectory(prefix="sha-cite-path-origin-") as tmp:
        src = os.path.join(tmp, "src")
        os.makedirs(src)
        subprocess.run(["git", "init", "-q", src], check=True)
        subprocess.run(["git", "-C", src, "config", "user.email", "prove@example.invalid"], check=True)
        subprocess.run(["git", "-C", src, "config", "user.name", "sha-cite prove"], check=True)
        open(os.path.join(src, "f.txt"), "w", encoding="utf-8").write("x\n")
        subprocess.run(["git", "-C", src, "add", "-A"], check=True)
        subprocess.run(["git", "-C", src, "commit", "-qm", "seed"], check=True)
        local = os.path.join(tmp, "local")
        subprocess.run(["git", "clone", "-q", src, local], check=True)   # origin is a path, not a host
        notes = os.path.join(local, "_shared", "patches")
        os.makedirs(notes, exist_ok=True)
        open(os.path.join(notes, "case.md"), "w", encoding="utf-8").write(
            "# case\n\n**Repo:** `Tawffik/fixture-repo`\n\nlanded at `deadbeefcafe`\n")
        p = subprocess.run([sys.executable, os.path.abspath(__file__), "--repo", local],
                           capture_output=True, text=True)
        text = ((p.stdout or "") + (p.stderr or "")).strip()
        ok = (p.returncode == 6 and "NOT MEASURED" in text and "names no repository on a host" in text
              and "is not a commit" not in text and "this checkout is" not in text)
        held += 1 if ok else 0
        log.append("  %s  a checkout whose origin is a path is NOT MEASURED with the path in the reason: "
                   "exit %d, wanted 6" % ("held" if ok else "FAIL", p.returncode))
        if not ok:
            log.append("        %s" % text.splitlines()[0][:200] if text else "        no output")
    return held, total, unparsed, log


def _prove_all_digit_sha(held, total, unparsed, log):
    """A citation that happens to be all decimal digits is a citation, not a count.

    Built rather than simulated: commits are made until the abbreviated sha is all digits (about one in forty), and
    the note cites that commit. A gate that reads it as a number reports zero citations on a note that has one.
    """
    total += 1
    with tempfile.TemporaryDirectory(prefix="sha-cite-digits-") as tmp:
        subprocess.run(["git", "init", "-q", tmp], check=True)
        subprocess.run(["git", "-C", tmp, "config", "user.email", "prove@example.invalid"], check=True)
        subprocess.run(["git", "-C", tmp, "config", "user.name", "sha-cite prove"], check=True)
        name = "Tawffik/fixture-repo"
        subprocess.run(["git", "-C", tmp, "remote", "add", "origin", "https://github.com/%s.git" % name], check=True)
        digits = None
        for n in range(600):
            with open(os.path.join(tmp, "f.txt"), "w", encoding="utf-8") as fh:
                fh.write("%d\n" % n)
            subprocess.run(["git", "-C", tmp, "add", "f.txt"], check=True)
            subprocess.run(["git", "-C", tmp, "commit", "-qm", "c%d" % n], check=True)
            sha = subprocess.run(["git", "-C", tmp, "rev-parse", "--short=8", "HEAD"],
                                 capture_output=True, text=True, check=True).stdout.strip()
            if re.fullmatch(r"[0-9]{7,12}", sha):
                digits = sha
                break
        if not digits:
            log.append("  NOT MEASURED  no commit in 600 got an all-digit abbreviation, so the case could not be built")
            total -= 1
            return held, total, unparsed, log
        notes = os.path.join(tmp, "_shared", "patches")
        os.makedirs(notes, exist_ok=True)
        path = os.path.join(notes, "case.md")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("# case\n\n**Repo:** `%s`\n\nlanded at `%s`\n" % (name, digits))
        checked, defects, _unreadable = check(tmp, tmp, name, [path])
        ok = checked == 1 and not defects
        held += 1 if ok else 0
        log.append("  %s  an all-digit abbreviation `%s` is counted as a citation: %d checked, %d defect(s), "
                   "wanted 1 and 0" % ("held" if ok else "FAIL", digits, checked, len(defects)))
        if not ok:
            for d in defects:
                log.append("        %s:%s  %s" % (d[1], d[2], d[3][:150]))
    return held, total, unparsed, log


def prove():
    """The refusal cases, on a throwaway repository with one real commit in it.

    Retried deterministically, up to three attempts on the same fixture and the same command, because this step
    reported 1 of 4 cases holding on 2026-12-07 and again on 2026-12-09 and then held 4 of 4 on the next run with
    nothing changed in the tree. A gate that reds on a transient teaches whoever reads the gate line to run it
    again until it passes, so the retry lives here and every attempt's failure is printed. Passing on a later
    attempt is reported as FLAKY with the reason, not as a pass; if all three attempts fail, it fails.
    """
    attempts, failures = 3, []
    for attempt in range(1, attempts + 1):
        held, total, unparsed, log = _prove_once()
        for line in log:
            print(line)
        if held is None:
            print("sha-cite/2  prove  NOT MEASURED - %s, so none of the refusal cases can mean anything. "
                  "Nothing was judged in this run." % log[0])
            return 2
        if unparsed == total:
            print("sha-cite/2  prove  NOT MEASURED - not one of the %d case notes was parsed as a citation, so the "
                  "refusal cases say nothing about this run. Nothing was judged." % total)
            return 2
        if held == total:
            if attempt == 1:
                print("sha-cite/2  prove  %d/%d refusal cases hold, in Tawffik/fixture-repo" % (held, total))
            else:
                print("sha-cite/2  FLAKY  %d/%d refusal cases hold on attempt %d of %d; earlier attempt(s) "
                      "reported: %s. The tree is not implicated: the same fixture and command were re-run."
                      % (held, total, attempt, attempts, "; ".join(failures)))
            return 0
        failures.append("attempt %d: %d/%d held" % (attempt, held, total))
    print("sha-cite/2  prove  %d/%d refusal cases hold after %d attempts, in Tawffik/fixture-repo"
          % (held, total, attempts))
    return 1


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sha-cite")
    ap.add_argument("--repo", default=".", help="the tree whose patch notes are read")
    ap.add_argument("--objects", default=None,
                    help="the checkout whose git object store resolves the hashes (default: --repo)")
    ap.add_argument("--repo-name", default=None,
                    help="the repository a note must name, owner/name (default: derived from --objects origin)")
    ap.add_argument("--prove", action="store_true", help="run the refusal cases first, then the tree")
    ap.add_argument("--selftest", action="store_true",
                    help="check the citation reader itself, including the wrapped-line shape it first missed")
    a = ap.parse_args(argv)
    if a.selftest:
        cases = [("landed at `abc1234`", ["abc1234"]),
                 ("landed\nat bc630da4", ["bc630da4"]),
                 ("commit `deadbeef1` and pushed as `0badc0de`", ["deadbeef1", "0badc0de"]),
                 ("sha256:81b53a3e9eed34c8", []),
                 ("no citation here at all", [])]
        ok = 0
        for text, want in cases:
            got = [m.group(1) for m in CITE.finditer(text)]
            if got == want:
                ok += 1
            else:
                print(f"FAIL  {text!r} -> {got}, wanted {want}")
        decl_cases = [("**Repo:** `Tawffik/bounty-targets`", "Tawffik/bounty-targets"),
                      ("repo: Tawffik/agent-reference", "Tawffik/agent-reference"),
                      ("this note names no repository", None)]
        for text, want in decl_cases:
            m = REPO_DECL.search(text)
            got = m.group(1) if m else None
            if got == want:
                ok += 1
            else:
                print(f"FAIL  {text!r} -> {got}, wanted {want}")
        total = len(cases) + len(decl_cases)
        print(f"selftest: {ok}/{total} cases hold")
        return 0 if ok == total else 1

    if a.prove:
        rc = prove()
        if rc != 0:
            return rc

    objects = a.objects or a.repo
    if a.repo_name:
        repo_name, why_unnamed = a.repo_name, ""
    else:
        repo_name, why_unnamed = origin_repo(objects)
    notes = sorted(glob.glob(os.path.join(a.repo, "_shared", "patches", "*.md")))
    if not repo_name:
        # Nothing to tie a citation to. Judging them anyway is how a path origin turned into "this note cites
        # Tawffik/bounty-targets and this checkout is tmp/f", a refusal about a repository that does not exist.
        print(f"sha-cite/2  NOT MEASURED  {objects} cannot name the repository it is: {why_unnamed}. {len(notes)} "
              f"patch note(s) are here and none of their citations can be tied to a repository, so nothing was "
              f"judged. Pass --repo-name owner/name, or give the checkout an origin that names one.")
        return 6
    # Over the whole text, not line by line: a note wraps, and the first version of this check read
    # "landed\nat bc630da4" as no citation at all, so it was clean on the one defect it existed for.
    checked, defects, unreadable = check(a.repo, objects, repo_name, notes)
    label = repo_name or "unnamed"
    if unreadable:
        # Neither a pass nor a refusal: this checkout cannot see these commits. Saying so in those words is the
        # difference between "the citation is wrong" and "this copy of the repository cannot answer".
        print(f"sha-cite/2  repo {label}  NOT MEASURED  {len(unreadable)} of {checked} citation(s) cannot be read "
              f"in {objects}: it is a shallow checkout, so a commit older than its depth is absent for a reason "
              f"that says nothing about the repository. Nothing was judged about them.")
        for repo_label, rel, n, tok in unreadable:
            print(f"  repo {repo_label}  {rel}:{n}  cites `{tok}` - not in this shallow checkout")
        print("  Run `git fetch --unshallow` (or fetch the cited commit) and run the gate again. A push is not "
              "refused on a citation this checkout could not read.")
        if not defects:
            return 6
    if defects:
        print(f"sha-cite/2  repo {label}  DEFECTS ({len(defects)} of {checked} citation(s))")
        for repo_label, rel, n, what in defects:
            print(f"  repo {repo_label}  {rel}:{n}  {what}")
        print("  Fix the citation to the commit that did the work, name the repository it lives in, or say in "
              "the note that the work did not land.")
        record = log_defect(a.repo, objects, label, defects, checked)
        print("  Recorded, with this working directory and HEAD, at %s" % record if record else
              "  This run could not be recorded on disk; the lines above are the whole record.")
        return 1
    print(f"sha-cite/2  repo {label}  CLEAN  {checked} commit citation(s) in {len(notes)} patch note(s), "
          f"each names {label} and resolves there")
    return 0


if __name__ == "__main__":
    sys.exit(main())

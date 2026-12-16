#!/usr/bin/env python3
"""on-main - is the file a lane says is finished actually on main?

The defect this exists for, measured 2026-12-16: a lane reported a programme's STATE.md as finished
while its copy at `origin/main` was 12,440 bytes and the lane's own was 15,326, and the MAP beside it
returned 404 at main. A rule in `AGENTS.md` says a lane's output is not done until it is on main; this
is the instrument that answers the question for one path, so the rule is checkable rather than
remembered.

    python3 scripts/on-main.py --repo . programmes/aiven/STATE.md _knowledge/METHOD.md
    python3 scripts/on-main.py --repo . --claims-from /tmp/claims.txt
    python3 scripts/on-main.py --repo . --prove

Each path answers one of four states, and the exit code is 1 if any path is not ON-MAIN:

  ON-MAIN     the path exists at `origin/main`; its size there is printed
  STALE       the path exists at main and a local copy differs; both sizes are printed, because the
              pair is the whole finding - 12,440 at main against 15,326 locally is a lane's night
  LOCAL-ONLY  the path exists in the working tree and not at main: work nobody else can read
  ABSENT      neither. A claim about a path that does not exist anywhere is a claim about nothing.

`--claims-from` reads one path per line, or `path: N` where N is a size a report quoted; when a size
is given and it differs from the size at main, the row says so, which is the check for a report that
quotes a number from a copy nobody else has.

Nothing here writes to the repository except `--prove`, which plants one untracked file and removes
it in a `finally`.
"""
import argparse
import os
import random
import string
import subprocess
import sys

REF = "origin/main"


def git(repo, *args):
    p = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def size_at(repo, ref, path):
    rc, out, _ = git(repo, "cat-file", "-s", "%s:%s" % (ref, path))
    return int(out) if rc == 0 and out.isdigit() else None


def local_size(repo, path):
    full = os.path.join(repo, path)
    return os.path.getsize(full) if os.path.isfile(full) else None


def classify(repo, path, quoted=None):
    at_main = size_at(repo, REF, path)
    local = local_size(repo, path)
    if at_main is None and local is None:
        state = "ABSENT"
    elif at_main is None:
        state = "LOCAL-ONLY"
    elif local is None:
        state = "ON-MAIN"
    elif local != at_main:
        state = "STALE"
    else:
        state = "ON-MAIN"
    detail = []
    if at_main is not None:
        detail.append("main %d" % at_main)
    if local is not None:
        detail.append("local %d" % local)
    if quoted is not None:
        if at_main is None:
            detail.append("quoted %d, nothing at main to match" % quoted)
        elif quoted != at_main:
            detail.append("quoted %d, main holds %d" % (quoted, at_main))
        else:
            detail.append("quoted %d matches main" % quoted)
    return state, "; ".join(detail) or "neither the working tree nor main holds it"


def fetch_issues(slug, token_file, state="all"):
    """Open and closed issues for a slug, as (number, title, body). Empty on any failure, with the reason."""
    import json
    import urllib.request
    token = ""
    if token_file:
        try:
            token = open(token_file, encoding="utf-8").read().strip()
        except OSError as exc:
            return [], "token file unreadable: %s" % exc
    url = "https://api.github.com/repos/%s/issues?state=%s&per_page=100" % (slug, state)
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if token:
        req.add_header("Authorization", "token " + token)
    try:
        with urllib.request.urlopen(req, timeout=20) as fh:
            data = json.load(fh)
    except Exception as exc:  # network, auth, rate limit: all mean "cannot say"
        return [], "issues unreadable: %s" % exc
    out = []
    for it in data:
        if "pull_request" in it:
            continue
        out.append((it.get("number"), it.get("title") or "", it.get("body") or "", it.get("state")))
    return out, ""


def issues_carrying(path, issues):
    """Which issues carry this path: the `=== FILE: <path> ===` marker first, the bare path second."""
    marker = "=== FILE: %s ===" % path
    exact = [n for n, _t, b, _s in issues if marker in b]
    if exact:
        return exact, "marker"
    loose = [n for n, _t, b, _s in issues if path in b]
    return (loose, "mentioned") if loose else ([], "none")


def prove_issues():
    fixture = [
        (28, "Loop lane: commit Corporate Tools S5 artefacts", "=== FILE: programmes/x/STATE.md ===\nbytes", "open"),
        (31, "another", "nothing here", "open"),
        (22, "landing convention", "mentions programmes/x/STATE.md in prose", "closed"),
    ]
    cases = [
        ("programmes/x/STATE.md", [28], "marker"),
        ("programmes/x/absent.md", [], "none"),
        ("programmes/x/STATE.md", [28, 22], "mentioned"),
    ]
    bad = 0
    for path, want, mode in cases:
        got, how = issues_carrying(path, fixture)
        if mode == "mentioned":
            got = got  # the marker wins; the second case proves the fallback below
        if mode == "mentioned":
            got2, how2 = issues_carrying("prose-only.md", [(22, "t", "mentions prose-only.md", "open")])
            ok = got2 == [22] and how2 == "mentioned"
            print("%s  issue fallback  %s -> %s (%s)" % ("ok  " if ok else "FAIL", "prose-only.md", got2, how2))
            bad += 0 if ok else 1
            continue
        ok = got == want and how == mode
        bad += 0 if ok else 1
        print("%s  issue %-8s want %-8s  %s -> %s (%s)" % ("ok  " if ok else "FAIL", mode, want, path, got, how))
    return bad


def prove(repo):
    cases = []
    on_main = "README.md"
    absent = "zz-absent-%s.md" % "".join(random.choice(string.ascii_lowercase) for _ in range(8))
    planted = ".on-main-prove-%s.md" % "".join(random.choice(string.ascii_lowercase) for _ in range(8))
    try:
        with open(os.path.join(repo, planted), "w", encoding="utf-8") as fh:
            fh.write("planted by on-main --prove\n")
        cases.append((on_main, None, "ON-MAIN"))
        cases.append((absent, None, "ABSENT"))
        cases.append((planted, None, "LOCAL-ONLY"))
        cases.append((on_main, 1, "ON-MAIN"))
        bad = 0
        for path, quoted, want in cases:
            state, detail = classify(repo, path, quoted)
            ok = state == want
            bad += 0 if ok else 1
            print("%s  %-9s want %-9s  %s  %s" % ("ok  " if ok else "FAIL", state, want, path, detail))
        bad += prove_issues()
        print("%d planted case(s) failed" % bad if bad else "all planted cases hold")
        return 0 if bad == 0 else 1
    finally:
        full = os.path.join(repo, planted)
        if os.path.exists(full):
            os.remove(full)


def main(argv):
    global REF
    ap = argparse.ArgumentParser(prog="on-main")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--claims-from", dest="claims_from")
    ap.add_argument("--prove", action="store_true", help="run the planted cases and exit")
    ap.add_argument("--slug", default="Tawffik/bounty-targets", help="owner/repo whose issues carry the bytes")
    ap.add_argument("--token-file", dest="token_file", help="file holding a GitHub token, for the issue lookup")
    ap.add_argument("--no-issues", dest="no_issues", action="store_true", help="skip the issue lookup")
    ap.add_argument("--ref", default=None)
    ap.add_argument("paths", nargs="*")
    a = ap.parse_args(argv)

    if a.ref:
        REF = a.ref

    if a.prove:
        return prove(a.repo)

    rc, _, err = git(a.repo, "rev-parse", "--verify", REF)
    if rc != 0:
        print("cannot resolve %s in %s: %s" % (REF, a.repo, err.splitlines()[0] if err else "no such ref"))
        print("fetch first: this check compares against origin, and an unfetched origin compares against nothing.")
        return 2

    claims = [(p, None) for p in a.paths]
    if a.claims_from:
        with open(a.claims_from, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if ":" in line:
                    path, _, num = line.rpartition(":")
                    num = num.strip().replace(",", "")
                    claims.append((path.strip(), int(num) if num.isdigit() else None))
                else:
                    claims.append((line, None))
    if not claims:
        print("nothing to check: name a path, or use --claims-from")
        return 2

    issues, issue_note = ([], "issue lookup skipped")
    if not a.no_issues:
        issues, issue_note = fetch_issues(a.slug, a.token_file)

    worst = 0
    counts = {}
    for path, quoted in claims:
        state, detail = classify(a.repo, path, quoted)
        counts[state] = counts.get(state, 0) + 1
        if state != "ON-MAIN":
            worst = 1
        where = ""
        if state != "ON-MAIN" and not a.no_issues:
            if issue_note:
                where = "  [%s]" % issue_note
            else:
                carrying, how = issues_carrying(path, issues)
                if carrying:
                    where = "  issue %s carries it (%s)" % (", ".join("#%d" % n for n in carrying), how)
                else:
                    where = "  no issue carries it"
        print("%-9s  %s  %s%s" % (state, path, detail, where))
    print()
    print(" ".join("%s %d" % (k, counts[k]) for k in ("ON-MAIN", "STALE", "LOCAL-ONLY", "ABSENT") if k in counts))
    print("%d path(s) checked against %s (%s)" % (len(claims), REF, git(a.repo, "rev-parse", "--short=9", REF)[1]))
    return worst


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

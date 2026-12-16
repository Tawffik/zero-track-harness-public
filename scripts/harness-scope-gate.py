#!/usr/bin/env python3
"""harness-scope - a run that reached a third-party host without naming its links or its scope is a red.

Why a gate and not a note. On 2026-12-08 a default run of `scripts/harness-run.py` started at the chain's
first link, `fetch`, which contacts third-party hosts; it rewrote three programmes' `subdomains.txt`
before it was stopped, and the only protection standing between a default run and that was a flag a
person had to remember. That is the shape this estate keeps paying for: a rule that lives in somebody's
memory rather than in the tree.

What this reads. `_shared/HARNESS-STATE.json`, written by the runner, and `_shared/harness-links.json`,
which marks which links leave the estate (`third_party: true`). A state file is red when it carries a
verdict for a third-party link - anything other than `not-run` - and the run that wrote it either did not
name its own links or named no scope. A run that named both is a run somebody asked for, and it passes.

A state also has to describe the tree it is read in, or its green is a green about other code. On
2026-12-09 the recorded state was nine runs old and its head three commits behind, while commits under
`scripts/` had changed what a run would do, and the gate still read CLEAN. So a state is now refused when
its recorded head is not this tree, and when its run is older than the newest commit touching `scripts/`
or `_shared/harness-links.json`; the message names which of the two tripped it.

Exit: 0 clean, 1 red, 2 not measurable (no state file or no links file: never a pass).
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import subprocess
import sys


def load(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def git(repo, *args):
    return subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)


def when(iso):
    """An ISO timestamp as an aware datetime, or None when it cannot be read."""
    try:
        return datetime.datetime.fromisoformat((iso or "").strip().replace("Z", "+00:00"))
    except ValueError:
        return None


MEASURED = ("scripts/harness-*.py", "scripts/zt_harness.py", "_shared/HARNESS-MAP.md", "_shared/RESUME.md")


def digest_at(repo, rev):
    """(digest, {path: blob}) over the files a harness run's behaviour depends on, read at one commit."""
    out = git(repo, "ls-tree", "-r", rev, "--", *MEASURED)
    if out.returncode != 0:
        return None, None
    files = {}
    for line in out.stdout.splitlines():
        meta, _, path = line.partition("\t")
        parts = meta.split()
        if len(parts) == 3 and parts[1] == "blob":
            files[path] = parts[2]
    body = "\n".join("%s\t%s" % (p, sh) for p, sh in sorted(files.items()))
    return hashlib.sha256(body.encode("utf-8")).hexdigest(), files


def staleness(repo, state):
    """(kind, why) - kind is "", "head", "run" or "not-measurable".

    A run records the head it started from, and the commit that carries the state is that head's child, so
    a fresh state records HEAD or HEAD^. Anything else means the tree has moved since the run. Separately,
    a commit under scripts/ or to the links file changes what a run would do, so one landing after the run
    makes the recorded verdict a statement about code that is no longer here.
    """
    if git(repo, "rev-parse", "--git-dir").returncode != 0:
        return "not-measurable", "%s is not a git checkout, so no state can be dated against it" % repo
    if git(repo, "rev-parse", "--is-shallow-repository").stdout.strip() == "true":
        return "not-measurable", ("shallow clone: the history that would date the run against the commits "
                                   "touching scripts/ is not here, so freshness cannot be judged")
    head = git(repo, "rev-parse", "HEAD").stdout.strip()
    if not head:
        return "not-measurable", "HEAD does not resolve, so there is no tree to compare the state with"
    recorded = (state.get("head") or "").strip()
    if not recorded:
        return "content", "the state records no head, so it cannot say which content it describes"
    resolved = git(repo, "rev-parse", "--verify", recorded + "^{commit}")
    if resolved.returncode != 0:
        return "content", "recorded head %s is not a commit in this history" % recorded
    rec_digest, rec_files = digest_at(repo, resolved.stdout.strip())
    cur_digest, cur_files = digest_at(repo, head)
    if rec_digest is None or cur_digest is None:
        return "not-measurable", "the measured file set could not be read at one of the two commits"
    if rec_digest != cur_digest:
        changed = sorted(p for p in set(rec_files) | set(cur_files) if rec_files.get(p) != cur_files.get(p))
        return "content", ("the files this gate measures changed since the run: %s" % ", ".join(changed))
    run_at = when(state.get("finished") or state.get("started"))
    if run_at is None:
        return "run", "the state records no readable run time (finished=%r started=%r)" % (
            state.get("finished"), state.get("started"))
    return "", ""


def main(argv=None):
    ap = argparse.ArgumentParser(prog="harness-scope-gate")
    ap.add_argument("--repo", default=".")
    a = ap.parse_args(argv)
    repo = os.path.abspath(a.repo)
    try:
        state = load(os.path.join(repo, "_shared", "HARNESS-STATE.json"))
        links = load(os.path.join(repo, "_shared", "harness-links.json"))
    except (OSError, ValueError) as error:
        print("harness-scope  NOT MEASURABLE  %s" % error)
        return 2
    kind, why = staleness(repo, state)
    if kind == "not-measurable":
        print("harness-scope  NOT MEASURABLE  %s" % why)
        return 2
    if kind:
        print("harness-scope  RED  STALE STATE (%s): %s. A verdict about other content is not a pass, so "
              "this state has to be re-recorded against these files before anything here can read green."
              % ("the content it measures has changed" if kind == "content" else "the run cannot be dated", why))
        return 1
    third = {l["id"] for l in links.get("links") or [] if l.get("third_party")}
    if not third:
        print("harness-scope  CLEAN  no link in _shared/harness-links.json is marked third_party, so nothing "
              "here could leave the estate")
        return 0
    ran = [row for row in state.get("links") or []
           if row.get("id") in third and row.get("verdict") not in (None, "not-run")]
    if not ran:
        print("harness-scope  CLEAN  %d third-party link(s) declared (%s) and none was attempted"
              % (len(third), ", ".join(sorted(third))))
        return 0
    named = state.get("named_links")
    scope = state.get("scope")
    if named and scope:
        print("harness-scope  CLEAN  %s ran under the scope it named (%s) in a run that named its links"
              % (", ".join(sorted(r["id"] for r in ran)), scope))
        return 0
    print("harness-scope  RED  %s ran in a run that %s - a link that contacts third-party hosts needs the "
          "run to name its links and the scope it is working under"
          % (", ".join(sorted(r["id"] for r in ran)),
             "named no links" if not named else "named no scope"))
    return 1


if __name__ == "__main__":
    sys.exit(main())

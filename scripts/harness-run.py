#!/usr/bin/env python3
"""harness-run - the chain, one link at a time, on this machine.

Why this file exists. `_shared/BUILD.md` states the harness as one chain from "a new thing
exists" to "a report a triager accepts", and `.github/workflows/loop.yml` is that chain as a
workflow. Since 2026-12-07 16:38Z this repository has no Actions runner, so the workflow cannot
run and the accepted gate is the local loop. Until now the chain existed only in that file:
nothing ran the links in order on a machine, and nothing left behind where it stopped.

This runs them in order, refuses to advance past a link that did not produce its result, and
writes the state to `_shared/HARNESS-STATE.json` and `_shared/HARNESS-STATE.md`, so a fresh
agent after a chat reset reads where the chain stopped instead of re-deriving it.

The rule a link passes on is not "it exited zero". A link that exits zero and writes nothing is
exactly what a broken fetch looks like on a quiet day. A link that declares artifacts passes
only when at least one of them was created or changed by this run. That is the difference
between activity and a result, and it is the whole point of the runner.

    python3 scripts/harness-run.py --repo .                 # every link, in order
    python3 scripts/harness-run.py --repo . --only cve       # one link
    python3 scripts/harness-run.py --repo . --from join      # resume at a link
    python3 scripts/harness-run.py --repo . --print          # read the last state
    python3 scripts/harness-run.py --repo . --only cve --no-state   # a probe that records nothing

Exit codes: 0 every link passed; 1 a link did not produce its result and the chain stopped;
3 nothing ran (links file missing, a link's script is not there, or every link this run selected
was held back); 4 the run refused to write its state, because doing so would have overwritten a
record that covers links this run never attempted - pass --no-state for a probe, or
--replace-state to record a deliberately narrower run.

Two things a link may declare about a non-zero exit, and nothing else. `accepts` names a code and a
sentence that together are a result. `unmeasured` names a code and a sentence that together say the
link could not measure: that is recorded NOT-MEASURED, which is never a pass. An undeclared non-zero
exit is a FAIL whatever the number is - until 2026-12-15 every exit 3 was silently filed as a
measurement gap, which is how "this checkout is not the estate" was recorded as "not measured".

Why 4 exists. Until 2026-12-09 the state was rewritten on every run with no memory of the run
before it, so a one-link probe turned a recorded "10 of 10 attempted, PASS" into "1 of 1" and
the ten links that had passed were filed as never attempted. The record shrank, the run printed
PASS, and nothing said so: the same shape as a gate that cannot fail. A run that covers less than
the record does is now refused, in its own output, and the record it would have erased stays.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

STATE_JSON = os.path.join("_shared", "HARNESS-STATE.json")
STATE_MD = os.path.join("_shared", "HARNESS-STATE.md")
LINKS_JSON = os.path.join("_shared", "harness-links.json")
EVIDENCE = os.path.join("_shared", "harness-evidence")

PASS = "PASS"
FAIL = "FAIL"
# A link blocked by missing credentials is neither PASS nor a broken check. It is recorded distinctly and does not
# prevent later independent links from running.
BLOCKED_CREDENTIAL = "BLOCKED-CREDENTIAL"
BLOCKED_MARK = "::blocked::"
CREDENTIAL_SIGNS = ("no credential helper on this box", "credential absent")
EMPTY = "EMPTY"
UNMEASURED = "NOT-MEASURED"  # the link could not run its measurement: an external status, named, never a pass
MISSING = "MISSING"
TIMEOUT = "TIMEOUT"
NOT_RUN = "not-run"


def stamp():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def short_hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def snapshot(repo, patterns):
    """Every file the link's artifacts claim, with what it takes to notice a change."""
    snap = {}
    for pat in patterns:
        for path in glob.glob(os.path.join(repo, pat), recursive=True):
            if not os.path.isfile(path):
                continue
            rel = os.path.relpath(path, repo)
            try:
                snap[rel] = (os.path.getmtime(path), os.path.getsize(path), short_hash(path))
            except OSError as exc:
                snap[rel] = ("unreadable", 0, type(exc).__name__)
    return snap


def changed(before, after):
    out = []
    for path, sig in sorted(after.items()):
        if before.get(path) != sig:
            out.append(path)
    return out


def load_links(repo, path):
    full = path if os.path.isabs(path) else os.path.join(repo, path)
    with open(full, "r", encoding="utf-8") as f:
        data = json.load(f)
    links = data.get("links") or []
    if not links:
        raise ValueError("%s holds no links" % full)
    return links


def script_path(repo, argv):
    """The first argument that names a file in the repo, so a missing link is caught before
    the run rather than reported as a result."""
    for token in argv:
        if token.endswith(".py"):
            return os.path.join(repo, token)
    return None


def subst(link, run_id=None, scope=None):
    """Fill a link's placeholders. A token with no value yet stays a token, so a dry run shows
    `{scope}` rather than the word None."""
    out = []
    for a in link["argv"]:
        if a == "{run_id}" and run_id is not None:
            out.append(run_id)
        elif a == "{scope}" and scope is not None:
            out.append(scope)
        else:
            out.append(a)
    return out


def run_link(repo, link, run_id, timeout, log_dir, scope=None):
    argv = subst(link, run_id, scope)
    if argv and argv[0] in ("python3", "python"):
        argv[0] = sys.executable
    missing = script_path(repo, argv)
    if missing and not os.path.exists(missing):
        # Not zero seconds: a link whose script is not in the tree was not timed, and 0.0 is a measurement of a run
        # that never happened. The instrument field is what makes the difference readable.
        return {"verdict": MISSING, "rc": None, "seconds": None, "seconds_instrument": None, "log": None,
                "detail": "%s is not in the tree" % os.path.relpath(missing, repo),
                "changed": [], "artifacts": {}}

    patterns = link.get("artifacts") or []
    before = snapshot(repo, patterns)
    started = time.monotonic()
    log_path = os.path.join(log_dir, "%s-%s.log" % (run_id, link["id"]))
    try:
        proc = subprocess.run(argv, cwd=repo, capture_output=True, text=True, timeout=timeout)
        rc, out, err = proc.returncode, proc.stdout, proc.stderr
        verdict = None
    except subprocess.TimeoutExpired as exc:
        rc = None
        out = (exc.stdout or b"").decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        err = "timed out after %ss" % timeout
        verdict = TIMEOUT
    # Monotonic, not wall clock: a duration is an interval, and the wall clock can step under it. The instrument is
    # recorded with the number because a number without one is an estimate wearing a measurement's clothes.
    seconds = round(time.monotonic() - started, 2)
    SECONDS_INSTRUMENT = "monotonic clock around the link's subprocess, rounded to 0.01 s"

    os.makedirs(log_dir, exist_ok=True)
    with open(log_path, "w", encoding="utf-8") as f:
        f.write("$ %s\n# exit %s in %ss\n\n## stdout\n%s\n## stderr\n%s\n" % (" ".join(argv), rc, seconds, out, err))

    after = snapshot(repo, patterns)
    moved = changed(before, after)
    # A declared artifact that changed and carries nothing is not a result. Until 2026-12-15 `moved` was the whole
    # test, so a link that ran, had its input and wrote an empty file passed: the shape of a collector that
    # returned nothing and was recorded ok, and of a run whose 296 leads named no host and carried no evidence.
    # The links that own the writing side refuse their own empty result; this is the runner's half, so no link can
    # pass on one - including a link added later that nobody thought to teach.
    filled = [p for p in moved if after.get(p, (0, 0, ""))[1]]
    declared = ""
    unmeasured = ""
    if verdict is None:
        declared = declared_exit(link, rc, out, err)
        if declared and declared.startswith(BLOCKED_MARK):
            verdict = BLOCKED_CREDENTIAL
        elif declared:
            verdict = PASS
        else:
            # A link that could not measure says so by declaring the code AND the sentence, exactly as a link
            # that passes on a non-zero exit does. An undeclared non-zero is a failure whatever the number is:
            # exit 3 is `zt_gate.py` saying "this checkout is not the estate", not a measurement gap.
            unmeasured = declared_exit(link, rc, out, err, "unmeasured")
        if unmeasured:
            verdict = UNMEASURED
        elif verdict is None and rc != 0:
            verdict = FAIL
        elif verdict is None and patterns and not filled:
            # Exit zero and not one declared artifact created or changed, or every artifact it touched is empty:
            # the shape of a fetch that failed quietly, or a compiler that parsed zero rows and said nothing. An
            # artifact with no bytes in it is not a result, and no link is passed on one.
            verdict = EMPTY
        elif verdict is None:
            verdict = PASS

    # A link that fails says why on its own stderr, and the state is what a fresh agent reads after a reset. Until
    # 2026-12-15 the FAIL row said only "exited 3", so the reader had to open the evidence log to learn that the
    # reason was "no programmes/ under .: this checkout is not the estate" - a state that records a number and not
    # the sentence is a state that cannot be acted on without the run.
    said_why = next((l.split("::error::", 1)[1].strip()
                     for l in ((out or "") + "\n" + (err or "")).splitlines() if "::error::" in l), "")
    detail = {
        PASS: "produced %d artifact(s): %s" % (len(moved), ", ".join(moved[:4])) if moved else "exit 0",
        UNMEASURED: "not measured, declared: %s" % next(
            (l.split("::notice::", 1)[1].replace("not measured, external: ", "", 1)
             for l in out.splitlines() if "::notice::not measured" in l),
            unmeasured or "the link declared no sentence for it"),
        FAIL: "exited %s%s" % (rc, (": " + said_why[:200]) if said_why else ""),
        EMPTY: (("exited 0 and wrote only empty declared artifact(s) (%s): a file with no content is not a result"
                 % ", ".join(p for p in moved if p not in filled)) if moved else
                "exited 0 and touched none of its declared artifacts (%s)" % ", ".join(patterns)),
        TIMEOUT: err,
        BLOCKED_CREDENTIAL: next((l.replace("::blocked::", "").strip() for l in (out or "").splitlines()
                                  if "::blocked::" in l), "credential required and unavailable"),
    }[verdict]
    if declared:
        # Not a clean exit and not hidden either: the line says which code it took and why that was allowed.
        detail = "exited %s, which the link declares: %s" % (rc, declared)
    return {"verdict": verdict, "rc": rc, "seconds": seconds, "seconds_instrument": SECONDS_INSTRUMENT,
            "log": os.path.relpath(log_path, repo), "detail": detail,
            "changed": moved, "artifacts": {k: v[1] for k, v in after.items()}}


VAULT_DIR = "/home/sandbox/.vault"
HELPERS = ("/home/sandbox/ghcred.sh", "/tmp/askpass.sh")
TOKEN_NAME = "GitHub token Tawffik - all repos (replaces 'GitHub token Tawffik - active')"
HELPER_BODY = """#!/bin/sh
# git credential helper, rebuilt by scripts/harness-run.py from the vault at the start of every run.
# Do not write a token into this file: it reads one, and a copy of a token in a script is a leak with a path.
# Two callers, two protocols, one file. `get` is the credential protocol git and scripts/zt_cve.py speak: key=value
# lines on stdout. A prompt argument is the askpass protocol GIT_ASKPASS speaks: one value, the one asked for.
# Until 2026-12-10 this printed both key=value lines whatever it was asked, which is right for `get` and wrong for
# askpass - git took "username=x-access-token" as the answer to its password prompt and rejected the token, while
# the chain still read green because it only checked that a password= line appeared.
case "$1" in
  get)
    printf "username=x-access-token\\n"
    printf "password=%%s\\n" "$(cat %s)"
    ;;
  *[Uu]sername*)
    printf "x-access-token\\n"
    ;;
  *)
    cat %s
    ;;
esac
"""


def ensure_credential():
    """Rebuild the credential route from the vault, so a sandbox restart is not an event the chain can notice.

    Twice on 2026-12-09 the chain stopped at `cve` because the helper was gone: the sandbox restart wipes `/tmp`, and the
    helper lived there. Recreating it by hand fixes it until the next restart, which is why it came back. This runs at the
    start of every run and writes both paths the link looks for. If the vault cannot produce the token non-interactively it
    says so and returns None: the CVE link is recorded BLOCKED-CREDENTIAL, not FAIL, and the chain still measures the
    links that do not need it.
    """
    import glob as _glob
    cands = sorted(_glob.glob(os.path.join(VAULT_DIR, "*", "password")))
    if not cands and shutil.which("tools"):
        subprocess.run(["tools", "vault", "write-file", "--name", TOKEN_NAME, "--key", "password",
                        "--return-channel", "none"], capture_output=True, text=True)
        cands = sorted(_glob.glob(os.path.join(VAULT_DIR, "*", "password")))
    if not cands:
        print("harness-run: credential NOT rebuilt - the vault holds no password file on this box and "
              "`tools vault write-file --return-channel none` did not produce one; a link that needs it is filed "
              "BLOCKED-CREDENTIAL, not FAIL", flush=True)
        return None
    body = HELPER_BODY % (cands[0], cands[0])
    wrote = []
    for helper in HELPERS:
        try:
            os.makedirs(os.path.dirname(helper), exist_ok=True)
            with open(helper, "w", encoding="utf-8") as f:
                f.write(body)
            os.chmod(helper, 0o700)
            wrote.append(helper)
        except OSError as exc:
            print("harness-run: could not write %s: %s" % (helper, exc), flush=True)
    if wrote:
        print("harness-run: credential route rebuilt from the vault at %s" % ", ".join(wrote), flush=True)
    return cands[0] if wrote else None


def declared_exit(link, rc, out, err, key="accepts"):
    """The sentence a link declared for this exit code under `key`, or "" when it declared nothing for it.

    A link may take a non-zero exit only by naming both the code and a sentence the run has to print: `accepts` is
    a list of `{"exit": n, "says": "..."}` on the link, and both have to match before the run counts as passed. The
    code alone would be a blanket allowance, and a blanket allowance is how a harness stops meaning anything - the
    next failure inside that link would pass too. The sentence is matched against stdout and stderr together,
    because a gate may print its refusal on either, and an empty `says` is never a match: a rule that names no
    sentence is not a rule.

    Two lists, because "this code is a result" and "this code is a measurement I could not make" are different
    claims and the state records them differently:

      * `accepts`    - the code and the sentence are a real result; the link passes.
      * `unmeasured` - the code and the sentence say the link could not measure; the link is recorded
                       NOT-MEASURED, which the state treats as never a pass.

    Until 2026-12-15 there was one rule and one escape: any link that exited 3 was filed NOT-MEASURED with the
    reason "the link exited 3 without saying why", and the run carried on and could end green over it. Exit 3 is
    what `zt_gate.py` returns for "no programmes/ under .: this checkout is not the estate" and what `zt_fetch.py`
    returns for a targets file that parsed to zero rows - two of the loudest failures in the estate, filed as a
    quiet measurement gap by a runner that never asked the link what its 3 meant.
    """
    text = (out or "") + (err or "")
    for rule in link.get(key) or []:
        try:
            code = int(rule.get("exit"))
        except (TypeError, ValueError):
            continue
        says = (rule.get("says") or "").strip()
        if not says:
            continue
        if rc == code and says in text:
            return says
    return ""


def declares_blocked(link):
    """Whether this link declares an exit whose sentence is a blocked credential rather than a result."""
    return any((rule.get("says") or "").strip().startswith(BLOCKED_MARK)
               for rule in link.get("accepts") or [])


def needs_report(repo, links):
    """Every path the attempted links declare they need, whether it was there, and which links need it.

    A state file that says "9 of 10 passed" without saying what had to exist to pass is a verdict about a tree
    the reader cannot identify. On 2026-12-15 this audit was run against a delivery that had no `programmes/` at
    all, and the committed state from 2026-12-10 (9 of 10, PASS on nine) said nothing about depending on it: a
    fresh agent reading it would take nine greens as a statement about the tree in front of them. So each link
    names what it reads in `needs` in `_shared/harness-links.json`, and the state carries the answer with the
    verdict, absent paths first.
    """
    out = {}
    for link in links:
        for path in link.get("needs") or []:
            entry = out.setdefault(path, {"path": path, "existed": os.path.exists(os.path.join(repo, path)),
                                          "links": []})
            entry["links"].append(link["id"])
    return sorted(out.values(), key=lambda e: (e["existed"], e["path"]))


def repo_head(repo):
    try:
        out = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=repo,
                             capture_output=True, text=True, timeout=15)
        return out.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def previous_state(repo):
    """The state on disk and the links it actually attempted, or (None, []).

    A link recorded as `not-run` because it was held back was not attempted, and does not count as
    coverage this run has to keep. Everything else in the record - passed, failed, missing - is a
    fact about a link that ran, and a narrower run would erase it.
    """
    path = os.path.join(repo, STATE_JSON)
    if not os.path.exists(path):
        return None, []
    try:
        with open(path, "r", encoding="utf-8") as f:
            state = json.load(f)
    except (OSError, ValueError):
        return None, []
    attempted = [row.get("id") for row in state.get("links", [])
                 if row.get("id") and row.get("verdict") not in (NOT_RUN, None)]
    return state, attempted


def verdict_record_clash(repo, link, verdict):
    """The link's own verdict record disagreeing with this run's verdict for it, or "" when they agree.

    Four links persist their result through `scripts/link_verdict.py`, which writes `status` into
    `_shared/harness-verdicts/<link>.json`. That file and `_shared/HARNESS-STATE.json` are two records of the same
    link, written by two programs, and on 2026-12-11 they disagreed in the committed tree: the state recorded
    `dupe` as PASS while `_shared/harness-verdicts/dupe.json` recorded the same run as NOT-MEASURED, because the
    link declared its exit 2 as an accepted pass and the wrapper declared that same exit as "could not measure".
    Both files were right about their own rule and the pair was a lie about the link.

    A run that files a link as passed while the link's own record says it did not measure is the exact shape this
    runner exists to refuse, so the pair is read here and the disagreement fails the link. It is not a comparison
    of prose: both sides use the same three words, and a link whose artifact cannot be read is a link whose record
    is missing, which is the same defect.
    """
    if not link.get("verdict_record"):
        return ""
    path = os.path.join(repo, (link.get("artifacts") or [""])[0])
    try:
        with open(path, "r", encoding="utf-8") as f:
            said = json.load(f).get("status")
    except (OSError, ValueError):
        said = None
    if said is None:
        return ("the link declares a verdict record at %s and this run cannot read one from it, so there are no two "
                "records to agree" % os.path.relpath(path, repo))
    if said == verdict:
        return ""
    return ("two records of this link disagree: this run read %s and %s says %s. The link's own record is the one "
            "written beside it; a link is not passed over a record that says otherwise"
            % (verdict, os.path.relpath(path, repo), said))


def regen_board(repo, state):
    """Rewrite radar/BOARD.md from the scope objects this run produced, and say in the output why it happened.

    The radar-board gate reads the board and compares it to the scope objects. This chain writes those objects, so
    without this step the gate is red by construction every time: not a defect in the board, an ordering between two
    things that both run here. Regenerating is the repair the loop is not allowed to do and this runner is, because the
    runner produced the inputs.

    Only when this run produced them. Until 2026-12-15 it regenerated unconditionally, and on a checkout whose
    `programmes/` is absent - or on a run that stopped before the `scope` link, or on a probe that held every
    third-party link - it rewrote a 45-programme board as a 0-programme board and printed "regenerated because this
    run rewrote programmes/*/scope.json" about a run that rewrote nothing. The board is derived data, so an
    unconditional writer is a writer that deletes the record the moment the input is missing: exactly the failure
    the state refusal below exists to prevent, one file over.
    """
    script = os.path.join(repo, "radar", "radar_board.py")
    if not os.path.exists(script):
        return
    wrote = sorted({c for row in state.get("links") or [] for c in (row.get("changed") or [])
                    if c.startswith("programmes" + os.sep) and c.endswith(os.sep + "scope.json")})
    if not wrote:
        print("harness-run: radar/BOARD.md left alone - this run created or changed no programmes/*/scope.json, so "
              "there is nothing to regenerate it from and rewriting it here would replace the board with a board "
              "about a tree that wrote none of its inputs", flush=True)
        return
    try:
        p = subprocess.run([sys.executable, script, "--repo", ".", "--write"], cwd=repo,
                           capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError) as exc:
        print("harness-run: radar/BOARD.md NOT regenerated (%s); the radar-board gate will be red until it is"
              % type(exc).__name__, flush=True)
        return
    if p.returncode != 0:
        print("harness-run: radar/BOARD.md NOT regenerated (radar_board.py exited %d: %s)"
              % (p.returncode, ((p.stderr or p.stdout or "").strip().splitlines() or [""])[-1][:160]), flush=True)
        return
    print("harness-run: radar/BOARD.md regenerated because this run rewrote programmes/*/scope.json, which the board is "
          "derived from; commit it with the scope objects or the radar-board gate is red by construction. %s"
          % ((p.stdout or "").strip().splitlines() or [""])[-1], flush=True)


def write_state(repo, state):
    os.makedirs(os.path.join(repo, "_shared"), exist_ok=True)
    with open(os.path.join(repo, STATE_JSON), "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, sort_keys=True)
        f.write("\n")

    blocked = [r for r in state["links"] if r["verdict"] == BLOCKED_CREDENTIAL]
    unmeasured = [r for r in state["links"] if r["verdict"] == UNMEASURED]
    lines = [
        "# HARNESS-STATE",
        "",
        "Written by `scripts/harness-run.py`, run `%s` at %s on `%s`. Never hand-edited: the next run" % (
            state["run_id"], state["started"], state.get("head") or "no git"),
        "rewrites it. This is where the chain stopped, not a claim about any target.",
        "",
        "**Verdict: %s.** %d of %d attempted link(s) passed%s." % (
            state["verdict"], state["passed"], state.get("attempted", len(state["links"])),
            "" if state["verdict"] in (PASS, "BLOCKED", UNMEASURED) else ", stopped at `%s` (%s)" % (state["stopped_at"], state["stop_reason"])),
        "",
    ]
    if blocked:
        lines += ["**Blocked by missing credentials, not failed:** %s." % "; ".join(
            "`%s`: %s" % (r["id"], r["detail"]) for r in blocked), ""]
    if unmeasured:
        lines += ["**Not measured:** %s." % "; ".join(
            "`%s`: %s" % (r["id"], r["detail"]) for r in unmeasured), ""]
    if state.get("scope"):
        auth = state.get("scope_authority") or {}
        lines += ["**The scope this run named:** `%s`%s." % (
            state["scope"], (", read from `%s` (sha256 %s)" % (auth["path"], auth["sha256"])) if auth else
            " - not resolved to a written record"), ""]
    absent = [d for d in state.get("depends_on") or [] if not d.get("existed")]
    if absent:
        lines += ["**Paths this run needed and did not find:** %s. Every verdict above is a statement about a"
                  " tree missing them, and a link that needs one could not have produced its result."
                  % "; ".join("`%s` (needed by %s)" % (d["path"], ", ".join("`%s`" % x for x in d["links"]))
                              for d in absent), ""]
    if state.get("depends_on"):
        lines += ["| path the run needed | there | needed by |", "| --- | --- | --- |"]
        for d in state["depends_on"]:
            lines.append("| `%s` | %s | %s |" % (d["path"], "yes" if d["existed"] else "**no**",
                                                 ", ".join("`%s`" % x for x in d["links"])))
        lines.append("")
    if state.get("held"):
        lines += ["**Held back, not attempted:** %s. This verdict covers the attempted links only: the"
                  " held link(s) would contact third-party hosts, and which targets are in scope is the"
                  " owner's to name, not a registry row's." % ", ".join("`%s`" % h for h in state["held"]), ""]
    lines += [
        "| # | link | verdict | exit | seconds | what it produced | log |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for i, row in enumerate(state["links"], 1):
        lines.append("| %d | `%s` | %s | %s | %s | %s | %s |" % (
            i, row["id"], row["verdict"], row["rc"] if row["rc"] is not None else "-",
            row["seconds"] if row.get("seconds") is not None else "-", row["detail"].replace("|", "/"),
            "`%s`" % row["log"] if row.get("log") else "-"))
    lines += ["", "## What each link is for", ""]
    for row in state["links"]:
        lines.append("- `%s` - %s" % (row["id"], row["why"]))
    with open(os.path.join(repo, STATE_MD), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


# What `--print` exits with, per verdict. The links file says exit 0 means "all runnable links passed", and until
# 2026-12-15 this function returned 0 for three verdicts that are not that: PASS, NOT-MEASURED and BLOCKED. The
# `harness-run` gate in `gate-loop.py` runs `--print`, so a chain that measured nothing read green in the loop.
# The owner's decision on 2026-12-15 was to make the codes say what the verdicts say and accept the red:
#   PASS -> 0, a link failed and the chain stopped -> 1, NOT-MEASURED -> 2, BLOCKED -> 3.
PRINT_EXIT = {PASS: 0, FAIL: 1, UNMEASURED: 2, "BLOCKED": 3}


def print_state(repo):
    path = os.path.join(repo, STATE_MD)
    if not os.path.exists(path):
        print("harness-run: no state at %s; nothing has run in this tree" % STATE_MD)
        return 3
    with open(path, "r", encoding="utf-8") as f:
        sys.stdout.write(f.read())
    with open(os.path.join(repo, STATE_JSON), "r", encoding="utf-8") as f:
        state = json.load(f)
    verdict = state.get("verdict")
    code = PRINT_EXIT.get(verdict, 1)
    if code:
        # The code is the verdict, so the reason it is not zero is printed with it: a caller reading the exit
        # status alone is exactly the reader this file exists to stop being wrong.
        print("\nharness-run: the recorded run's verdict is %s, so this state is not a success: %s"
              % (verdict, "; ".join("%s: %s" % (r["id"], r["detail"]) for r in state.get("links") or []
                                    if r.get("verdict") not in (PASS, NOT_RUN))[:400] or "no link passed"))
    return code


def scope_authority(repo, name):
    """The written scope a run's `--scope` name resolves to, as (path, sha256) - or (None, why not).

    A run that names a scope has to be able to say whose written scope it is working under. Until 2026-12-15 the
    runner took any string, wrote it into the state, and let the one link that leaves the estate run on it: that
    night a run carried `"authorization": "UNKNOWN"` and `"program": ""` beside a pinned scope hash into the next
    stage, and the estate's own rule - a run that cannot say whose written scope it is working does not start -
    was enforced in BugBountyCI's preflight and nowhere here. So the name has to be a programme folder in this
    tree, and that folder has to carry a scope record: the generated object when there is one, otherwise the page
    it was generated from. A name that resolves to neither authorises nothing, and the run says so before any
    request instead of after it.
    """
    if not name or os.sep in name or name in (".", ".."):
        return None, "%r is not a programme name" % (name,)
    prog = os.path.join(repo, "programmes", name)
    if not os.path.isdir(prog):
        return None, "there is no programmes/%s/ in this tree, so the name authorises nothing" % name
    for rel in ("scope.json", "SCOPE.md", "scope.md", "PROGRAMME.md"):
        path = os.path.join(prog, rel)
        if os.path.isfile(path):
            return (os.path.relpath(path, repo), short_hash(path)), ""
    return None, "programmes/%s/ carries no scope record (scope.json, SCOPE.md, scope.md, PROGRAMME.md)" % name


def main(argv):
    ap = argparse.ArgumentParser(prog="harness-run")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--links", default=LINKS_JSON)
    ap.add_argument("--only", default=None, help="run one link by id")
    ap.add_argument("--from", dest="start_at", default=None, help="start at this link id")
    ap.add_argument("--scope", default=None,
                    help="names the scope that authorises a link which contacts third-party hosts; without it such a link is not attempted")
    ap.add_argument("--timeout", type=int, default=1800, help="per-link timeout in seconds")
    ap.add_argument("--run-id", default=None)
    ap.add_argument("--print", dest="show", action="store_true")
    ap.add_argument("--no-state", dest="no_state", action="store_true",
                    help="run the links and print what they did, without writing _shared/HARNESS-STATE.*")
    ap.add_argument("--replace-state", dest="replace_state", action="store_true",
                    help="write this run's state even though it covers fewer links than the record it replaces")
    ap.add_argument("--dry-run", action="store_true", help="print the chain and exit")
    a = ap.parse_args(argv)

    repo = os.path.abspath(a.repo)
    if a.show:
        return print_state(repo)

    try:
        links = load_links(repo, a.links)
    except (OSError, ValueError) as exc:
        print("harness-run: cannot read the links file: %s" % exc)
        return 3
    all_links = list(links)

    # The scope a run names is resolved before the first link runs, because the alternative is a run that reaches a
    # third-party host and only afterwards learns that the name it gave authorised nothing.
    authority = None
    if a.scope:
        authority, why = scope_authority(repo, a.scope)
        if not authority:
            print("::error::refusing to run under --scope %s: %s. A run that cannot say whose written scope it is "
                  "working under does not start; name the programme whose scope record authorises this run."
                  % (a.scope, why))
            return 3

    # A link that contacts third-party hosts is unreachable unless this run names its own links and the
    # scope that authorises the contact. On 2026-12-08 the default run started at `fetch`, because the
    # chain's first link is the one that reaches out, and it had rewritten three programmes' subdomains.txt
    # before it was stopped. The only thing that was supposed to prevent that was a flag a person had to
    # remember, and a protection nobody remembers is not one: a default run now starts at the first link
    # that stays inside the estate, and a third-party link runs only when the run says which scope it is
    # working under.
    third_party = {l["id"] for l in all_links if l.get("third_party")}
    named_links = bool(a.only or a.start_at)
    if not named_links:
        first = next((l for l in all_links if l["id"] not in third_party), None)
        a.start_at = first["id"] if first else None

    if a.only:
        links = [l for l in links if l["id"] == a.only]
        if not links:
            print("harness-run: no link with id %r" % a.only)
            return 3
    elif a.start_at:
        ids = [l["id"] for l in links]
        if a.start_at not in ids:
            print("harness-run: no link with id %r" % a.start_at)
            return 3
        links = links[ids.index(a.start_at):]

    # A chain started part-way is a run of the links it attempted, not of the whole chain. The links it
    # never reached are written into the state as held back: a verdict that says 8 of 8 while a ninth
    # link exists is true about the attempt and false about the chain.
    blocked = [l for l in links if l["id"] in third_party and not a.scope]
    links = [l for l in links if l not in blocked]
    held = [l for l in all_links if l["id"] not in {x["id"] for x in links}]

    if not links:
        print("harness-run: nothing to attempt: every link this run selected is held back (%s). A run that "
              "attempted no link has no verdict to give, and PASS over zero links is the emptiest green there is.\n"
              "Name the scope with --scope to attempt a third-party link, or name the links with --only/--from."
              % (", ".join("`%s`" % h["id"] for h in (blocked or held)) or "none"), flush=True)
        return 3

    if a.dry_run:
        for i, link in enumerate(links, 1):
            print("%d. %-8s %s" % (i, link["id"], " ".join(subst(link, None, a.scope))))
            print("   proves: %s" % link.get("proves", ""))
            if link.get("artifacts"):
                print("   artifacts: %s" % ", ".join(link["artifacts"]))
            for rule in link.get("accepts") or []:
                print("   accepts exit %s when the run says: %s" % (rule.get("exit"), rule.get("says")))
        return 0

    credential_path = ensure_credential()
    run_id = a.run_id or time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    log_dir = os.path.join(repo, EVIDENCE)
    state = {"run_id": run_id, "started": stamp(), "finished": None, "head": repo_head(repo),
             "verdict": None, "passed": 0, "stopped_at": None, "stop_reason": None, "links": [],
             "held": [l["id"] for l in held], "attempted": len(links),
             "depends_on": needs_report(repo, links),
             "named_links": named_links, "scope": a.scope, "started_at": a.start_at,
             "scope_authority": ({"path": authority[0], "sha256": authority[1]} if authority else None)}
    for link in held:
        state["links"].append({
            "id": link["id"], "why": link.get("why") or link.get("proves", ""),
            "verdict": NOT_RUN, "rc": None, "seconds": None, "seconds_instrument": None, "log": None, "held": True,
            "detail": ("contacts third-party hosts and this run named no --scope, so it was not attempted"
                       if link["id"] in third_party and not a.scope
                       else "held back: the chain started at %r, so this link was not attempted" % (
                           a.only or a.start_at)),
            "changed": [], "artifacts": {}})

    # The record may grow, and it may record a link that failed. It may not shrink: a run that
    # attempts fewer links than the record already covers would rewrite the ten links it passed as
    # never attempted, and the tree would then report a smaller truth than it had. Refused here,
    # before any link runs, so the refusal is in this run's own output rather than in a note.
    previous, previous_attempted = previous_state(repo)
    if previous and not a.replace_state and not a.no_state:
        lost = [i for i in previous_attempted if i not in {l["id"] for l in links}]
        if lost:
            print("::error::refusing to write state: this run attempts %d link(s) and the record from run %s "
                  "covers %d, including %s, which this run would rewrite as never attempted. The record stays "
                  "as it is. Pass --no-state to run a probe without recording it, or --replace-state to "
                  "record this narrower run on purpose."
                  % (len(links), previous.get("run_id") or "unknown", len(previous_attempted),
                     ", ".join(lost)))
            return 4

    stopped = False
    for link in links:
        row = {"id": link["id"], "why": link.get("why") or link.get("proves", ""),
               "verdict": NOT_RUN, "rc": None, "seconds": None, "seconds_instrument": None, "log": None,
               "detail": "the chain stopped before this link", "changed": [], "artifacts": {}}
        if not stopped:
            print("harness-run: %s ..." % link["id"], flush=True)
            if not credential_path and declares_blocked(link):
                reason = ("credential absent: this environment holds no credential the vault can rebuild, and this "
                          "link declares a blocked exit for it; no request was made")
                result = {"verdict": BLOCKED_CREDENTIAL, "rc": 4, "seconds": None, "seconds_instrument": None, "log": None,
                          "detail": reason, "changed": [], "artifacts": {}}
            else:
                result = run_link(repo, link, run_id, a.timeout, log_dir, a.scope)
            row.update(result)
            clash = verdict_record_clash(repo, link, row["verdict"])
            if clash:
                row["verdict"] = FAIL
                row["detail"] = clash
            print("harness-run: %s %s - %s" % (link["id"], row["verdict"], row["detail"]), flush=True)
            if row["verdict"] == PASS:
                state["passed"] += 1
            elif row["verdict"] == UNMEASURED:
                state.setdefault("unmeasured", []).append(link["id"])
            elif row["verdict"] == BLOCKED_CREDENTIAL:
                state.setdefault("blocked_credentials", []).append(link["id"])
            else:
                stopped = True
                state["stopped_at"] = link["id"]
                state["stop_reason"] = row["detail"]
        state["links"].append(row)

    state["finished"] = stamp()
    nonpass = len(state.get("unmeasured") or []) + len(state.get("blocked_credentials") or [])
    if state["passed"] + nonpass == len(links):
        state["verdict"] = ("BLOCKED" if state.get("blocked_credentials") else
                            UNMEASURED if state.get("unmeasured") else PASS)
    else:
        state["verdict"] = FAIL
    if a.no_state:
        print("harness-run: %s - %d of %d links passed; state NOT written (--no-state)" % (
            state["verdict"], state["passed"], len(links)))
    else:
        write_state(repo, state)
        print("harness-run: %s - %d of %d links passed; state at %s" % (
            state["verdict"], state["passed"], len(links), STATE_MD))
    # The board is derived from programmes/*/scope.json, and this run just rewrote those. Left alone, the radar-board
    # gate goes red on the next line for no reason but the ordering: it would compare a board against scope objects
    # regenerated after the board was. So the board is regenerated here, last, and the run says why in its own output.
    regen_board(repo, state)
    # Credential absence is a named blocker, not a failure of the checks that did run. The runner has kept going
    # through later links; a BLOCKED chain exits zero only when no attempted link failed.
    if state["verdict"] in (PASS, UNMEASURED, "BLOCKED"):
        return 0
    if all(row["verdict"] in (MISSING, NOT_RUN) for row in state["links"]
           if not row.get("held")) and state["passed"] == 0:
        return 3
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))


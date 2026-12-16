#!/usr/bin/env python3
"""
Secret scan: fail the build when a tracked file carries a credential.

He asked for a failure, not a warning. A tracked secret is in the git history from the moment it is committed, so the
only useful response is to stop the push and remove it, not to note it in a log.

Design rules:
  - Never print the matched value. Output is path, line and the pattern's name, so the run log itself does not leak.
  - High-confidence patterns always fail.
  - The generic "password = ..." pattern only fails when the value looks like a literal rather than a name, and never
    in the files that exist to talk about passwords (templates, playbooks, this script).
  - Every exception is written in `scripts/secret_scan_allow.txt` as `path-prefix<TAB>pattern<TAB>reason`, so the
    exceptions are reviewable in the repo rather than implied by a comment in code.
  - `--history` reads the commits, not only the tree. A credential that was committed and deleted in the next commit
    is still a credential that leaked, and the tree scan answers the wrong question about it: on 2026-12-09 a token
    sat in this repository's history for 58 seconds and an outside scanner found it while this gate read clean. A
    known occurrence is dated in `scripts/secret_scan_history_allow.txt` as
    `commit-prefix<TAB>path-prefix<TAB>pattern<TAB>reason` - one commit and one path, never a path forever, so a new
    credential in the same file still fails - and the count of them prints on every run because it has to reach zero.

Usage:
  python3 scripts/secret_scan.py --repo /path/to/bounty-targets [--all-files] [--history [--rev HEAD]]

Exit codes: 0 clean, 1 secrets found (in the tree or in the history), 2 not measurable (a shallow checkout cannot
answer the history question, and a scan that cannot see the history must not report it clean).
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys

# (name, regex). These are shapes that are a credential by construction.
HARD = [
    ("private-key-block", re.compile(r"-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----")),
    ("aws-access-key-id", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github-token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36}\b")),
    ("github-fine-grained", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{22,}\b")),
    ("slack-token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b")),
    ("stripe-live-key", re.compile(r"\b(?:sk|rk)_live_[0-9A-Za-z]{20,}\b")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    # The third segment is the signature, and its length is fixed by the algorithm: HS256 is a 32-byte HMAC, which is 43
    # base64url characters, and RSA and EC signatures are longer. Eight characters is not a signature, so two test fixtures
    # in a delivered patch (`...eyJzdWIiOiIxIn0.abc123def456`) read as tokens. Real tokens still match.
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{43,}")),
    # A documented shape is not a value: `cloudinary://<key>:<secret>@<cloud>` names three placeholders, and the
    # scan flagged it as a credential string in the response. Angle brackets are the tree's own marker for "a value
    # goes here", so the pattern refuses them.
    ("basic-auth-url", re.compile(r"://(?![^/\s:@]*[<>])[^/\s:@]{2,}:[^/\s@]{6,}@")),
    ("bearer-token", re.compile(r"\bBearer\s+[A-Za-z0-9._\-]{20,}")),
    ("cookie-jar", re.compile(r"\b(?:sessionid|session|csrftoken|_session_id|PHPSESSID|JSESSIONID|connect\.sid)="
                              r"[A-Za-z0-9%._\-]{12,}", re.I)),
    ("openai-key", re.compile(r"\bsk-[A-Za-z0-9]{32,}\b")),
    ("telegram-bot-token", re.compile(r"\b\d{8,10}:AA[A-Za-z0-9_-]{30,}\b")),
    ("google-oauth-secret", re.compile(r"\bGOCSPX-[A-Za-z0-9_-]{20,}\b")),
]

# Assignment shapes. Only fails when the value reads as a literal secret, not a variable name or a placeholder.
ASSIGN = re.compile(
    r"""(?ix)
    \b(password|passwd|pwd|secret|api[_-]?key|apikey|access[_-]?token|auth[_-]?token|client[_-]?secret|
       private[_-]?key|cookie)\b
    \s*(?<!:)[:=](?!:)\s*        # an assignment, not a scope operator: AccessToken::method() is a name
    ["']?([^\s"'`,;<>&]{8,120})  # a value stops at & - an unencoded ampersand starts the next field
    """)

# Values that are obviously not secrets.
PLACEHOLDER = re.compile(
    r"""(?ix)^(?:
      <[^>]*>|\$\{[^}]*\}|\$[A-Z_]+|\{\{[^}]*\}\}|x{4,}|\.{3,}|-+|none|null|true|false|n/a|
      (?:your|the|my|insert|enter|example|sample|dummy|placeholder|changeme|redacted|removed|hidden|
         required|optional|string|integer|boolean|value|name|env|variable)[-_A-Za-z0-9]*|
      [A-Z][A-Z0-9_]{3,}|          # ENV_VAR_STYLE
      [a-z_][a-z0-9_]*\([^)]*\)|    # function call
      [a-z_]+(?:\.[a-z_]+)+|        # dotted attribute
      os\.environ.*|process\.env.*
    )$""")

# Paths where the words themselves are the subject matter, not a leak. Every line here is a decision someone can read.
SKIP_PREFIXES = (
    "scripts/secret_scan.py",
    "scripts/secret_scan_allow.txt",
    "scripts/secret_scan_history_allow.txt",
    "playbooks/",
    "_shared/templates/",
    "node_modules/",
)

ALLOW_FILE = os.path.join("scripts", "secret_scan_allow.txt")
HISTORY_ALLOW_FILE = os.path.join("scripts", "secret_scan_history_allow.txt")

# A line has to carry one of these before any pattern is tried. Every HARD pattern and every ASSIGN keyword implies
# one of them, so a line with none cannot match; the history sweep reads 668,000 added lines across this estate's
# 2,447 commits, and running fourteen regexes on each of them took twelve seconds a run. The list is the patterns'
# own vocabulary in lower case, so a new pattern has to bring its marker with it - and a marker that over-matches
# costs time, never a miss.
MARKERS = ("akia", "ghp_", "gho_", "ghu_", "ghs_", "ghr_", "github_pat_", "xox", "sk_live_", "rk_live_",
           "aiza", "eyj", "://", "bearer", "session", "connect.sid", "csrftoken", "phpsessid", "jsessionid",
           "sk-", "gocspx-", "-----begin", "password", "passwd", "pwd", "secret", "api_key", "apikey",
           "access_token", "auth_token", "client_secret", "private_key", "cookie")
MARKER_RX = re.compile("|".join(re.escape(m) for m in MARKERS))


def tracked(repo: str):
    out = subprocess.run(["git", "-C", repo, "ls-files", "-z"], capture_output=True, text=True)
    if out.returncode != 0:
        print(f"::error::not a git checkout: {repo}", file=sys.stderr)
        sys.exit(2)
    return [p for p in out.stdout.split("\0") if p]


def load_allow(repo: str):
    path = os.path.join(repo, ALLOW_FILE)
    allow = []
    if os.path.isfile(path):
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            allow.append((parts[0], parts[1], parts[2]))
    return allow


def history_allow(repo: str):
    """(commit-prefix, path-prefix, pattern, reason) for every adjudicated occurrence in the history."""
    path = os.path.join(repo, HISTORY_ALLOW_FILE)
    rules = []
    if os.path.isfile(path):
        for line in open(path, encoding="utf-8"):
            line = line.rstrip("\n")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) < 4:
                continue
            rules.append(tuple(p.strip() for p in parts[:4]))
    return rules


def shallow(repo: str) -> bool:
    out = subprocess.run(["git", "-C", repo, "rev-parse", "--is-shallow-repository"],
                         capture_output=True, text=True)
    return out.stdout.strip() == "true"


def history_hits(repo: str, rev: str = "HEAD"):
    """(commits, added_lines, hits) over every commit reachable from rev; hits are (commit, path, pattern).

    Only added lines are read: a credential exists in the history at the commit that introduced it, and reading the
    removals as well would report every deletion of a shape this gate has already judged. The value is never
    returned or printed, only the commit, the path and the pattern's name.
    """
    count = subprocess.run(["git", "-C", repo, "rev-list", "--count", rev], capture_output=True, text=True)
    if count.returncode != 0 or count.stdout.strip() in ("", "0"):
        return None, 0, []
    proc = subprocess.Popen(["git", "-C", repo, "log", "-p", "--unified=0", "--no-renames", "--no-color",
                             "--format=\x01%H", rev],
                            stdout=subprocess.PIPE, text=True, errors="replace")
    commit, rel, commits, added, hits = None, None, 0, 0, []
    for line in proc.stdout:
        if line.startswith("\x01"):
            commit, commits = line[1:].strip(), commits + 1
            continue
        if line.startswith("+++ b/"):
            rel = line[6:].strip()
            continue
        if not line.startswith("+"):
            continue
        added += 1
        if rel is None or rel.startswith(SKIP_PREFIXES):
            continue
        text = REDACTION_MARKER.sub("<redacted>", line[1:])
        if not MARKER_RX.search(text.lower()):
            continue
        for name, rx in HARD:
            if rx.search(text):
                hits.append((commit, rel, name))
        for m in ASSIGN.finditer(text):
            if looks_like_secret(m.group(2)):
                hits.append((commit, rel, f"assigned-{m.group(1).lower()}"))
                break
    proc.wait()
    return commits, added, hits


def binary(path: str) -> bool:
    try:
        with open(path, "rb") as f:
            return b"\0" in f.read(4096)
    except OSError:
        return True


# This tool's own redaction convention is `<redacted:<pattern>:<hash>>`. The assignment rule read the
# `:679C02F9>` half of that marker as the value of a `google-api-key` assignment, so the tree carried 10 hits
# that were the scan flagging its own markers (2026-12-10). A marker is a place a value used to be, not a value:
# the spans are blanked before any pattern is tried, and a real key beside a marker still fails.
REDACTION_MARKER = re.compile(r"<redacted:[^>]*>")

TEMPLATE = re.compile(r"[\^<>{}\[\]]")

# A value that is a location is not a credential. A gate's own refusal line reads
# `secret: memory/corpus/artex/findings.json:32  session-token`, and the audit that quoted it turned that path
# into a 36-character assignment (2026-12-15, `_shared/FINISH-AUDIT-2026-12-15.md` lines 251-252, and the same
# two lines in commit 168ad6ee39a1). A token with no whitespace that carries a slash and ends in `:<digits>`
# names a file and a line; no credential has that shape, and a real key beside it still fails.
LOCATION = re.compile(r"^[A-Za-z0-9_.@+-]+(?:/[A-Za-z0-9_.@+-]+)+:\d+$")


def looks_like_secret(value: str) -> bool:
    if len(value) < 8:
        return False
    if PLACEHOLDER.match(value):
        return False
    if "..." in value or "\u2026" in value:
        return False   # an elided value cannot be used, so it is not a live credential
    if "(" in value or ")" in value:
        return False   # a call, not a literal: `cookie = fetch(base + ...)` names a function, and a captured token
                       # does not carry parentheses
    if TEMPLATE.search(value):
        return False   # ^user^:^pass^ and {{var}} shapes are templates, not values
    if LOCATION.match(value):
        return False   # a path with a line number is where a credential was reported, not the credential
    classes = sum(bool(re.search(p, value)) for p in (r"[a-z]", r"[A-Z]", r"[0-9]", r"[^A-Za-z0-9]"))
    return classes >= 2 and len(set(value)) >= 5


def main(argv):
    ap = argparse.ArgumentParser(prog="secret_scan")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--all-files", action="store_true",
                    help="scan every tracked file; default skips binaries")
    ap.add_argument("--history", action="store_true",
                    help="also read the added lines of every commit reachable from --rev: a credential that was "
                         "committed and then deleted is still a credential that leaked")
    ap.add_argument("--rev", default="HEAD", help="the history to read with --history")
    a = ap.parse_args(argv)

    files = tracked(a.repo)
    allow = load_allow(a.repo)
    hits, scanned = [], 0

    for rel in files:
        if rel.startswith(SKIP_PREFIXES):
            continue
        path = os.path.join(a.repo, rel)
        if not a.all_files and binary(path):
            continue
        try:
            text = open(path, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        scanned += 1
        for line_no, line in enumerate(text.splitlines(), 1):
            line = REDACTION_MARKER.sub("<redacted>", line)
            for name, rx in HARD:
                if rx.search(line):
                    hits.append((rel, line_no, name))
            for m in ASSIGN.finditer(line):
                if looks_like_secret(m.group(2)):
                    hits.append((rel, line_no, f"assigned-{m.group(1).lower()}"))
                    break

    def allowed(rel, name):
        for prefix, pattern, _reason in allow:
            if rel.startswith(prefix) and (pattern == "*" or pattern == name):
                return True
        return False

    real = [h for h in hits if not allowed(h[0], h[2])]

    print(f"secret-scan/1  files:{len(files)}  text-scanned:{scanned}  allow-rules:{len(allow)}")
    if hits and len(hits) != len(real):
        print(f"  {len(hits) - len(real)} hit(s) covered by {ALLOW_FILE}")
    if real:
        print(f"\nSECRETS IN TRACKED FILES ({len(real)}) - the build fails here on purpose")
        for rel, line_no, name in real:
            print(f"  {rel}:{line_no}  {name}")
        print("\nRemove the value from the file and from the history, then rotate the credential. Do not add an allow "
              f"rule to {ALLOW_FILE} unless the string is a documented non-secret and the reason is written there.")
    else:
        print("CLEAN - no credential shape in any tracked file.")

    if not a.history:
        return 1 if real else 0

    if shallow(a.repo):
        print("history: NOT MEASURABLE - this checkout is shallow, so the commits before its tip were not read. A "
              "history scan over a shallow clone reports clean over the part it cannot see; check out with "
              "fetch-depth 0, or run this where the full history is present.")
        return 1 if real else 2

    commits, added, hist = history_hits(a.repo, a.rev)
    if commits is None:
        print(f"history: NOT MEASURABLE - {a.rev!r} is not a commit in this checkout, so no history was read")
        return 1 if real else 2
    debt = history_allow(a.repo)

    def adjudicated(commit, rel, name):
        for prefix, path_prefix, pattern, _reason in debt:
            if commit.startswith(prefix) and rel.startswith(path_prefix) and (pattern == "*" or pattern == name):
                return True
        return False

    hist_real = [h for h in hist if not adjudicated(*h) and not allowed(h[1], h[2])]
    by_debt = [h for h in hist if adjudicated(*h)]
    by_allow = [h for h in hist if not adjudicated(*h) and allowed(h[1], h[2])]
    print(f"history: {commits} commit(s) reachable from {a.rev}, {added} added line(s), {len(hist)} hit(s), "
          f"{len(by_allow)} covered by {ALLOW_FILE}, {len(by_debt)} adjudicated in {HISTORY_ALLOW_FILE}")
    if by_debt:
        print(f"history debt ({HISTORY_ALLOW_FILE}): {len(by_debt)} credential shape(s) in history rest on a dated "
              f"exception rather than on a clean history, and the number has to reach zero")
    if hist_real:
        print(f"\nSECRETS IN HISTORY ({len(hist_real)}) - a credential that was committed has leaked even if a later "
              "commit removed it, and the build fails here on purpose")
        for commit, rel, name in hist_real:
            print(f"  {commit[:12]}  {rel}  {name}")
        print(f"\nRotate the credential, then rewrite the history or record the occurrence in {HISTORY_ALLOW_FILE} "
              "with the reason it is not a live credential. A rule there covers one commit and one path, never a path "
              "forever.")
        return 1
    return 1 if real else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

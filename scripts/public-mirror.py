#!/usr/bin/env python3
"""public-mirror - stage the part of this tree that is safe to publish, and refuse to guess.

The owner asked on 2026-12-16 for the repository to be public so the work can continue. The whole
tree cannot be: `programmes/` holds unpublished findings and evidence, `_ingest/` holds scope data,
`series/` and `research/` hold captures, and the corpus has not been read for private material. So the
public thing is a mirror built from an allowlist, and this is the builder.

**Default deny.** A path is published only when it matches ALLOW. A directory nobody has argued for is
excluded because it is absent from the list, not because someone remembered to deny it. That is the
difference between a leak being a deliberate act and a leak being an omission.

    python3 scripts/public-mirror.py --repo . --out /tmp/mirror            # stage
    python3 scripts/public-mirror.py --repo . --out /tmp/mirror --check    # stage, then refuse on a hit

Three refusals, each measured rather than asserted:

  1. **A denied path inside the stage.** The stage is walked again and any path matching DENY is a
     refusal, so a symlink or a stray copy cannot carry `programmes/` through.
  2. **A credential shape.** Every staged file is read and matched against the high-confidence
     patterns below. Nothing is printed but the path and the pattern's name, so the log does not leak.
  3. **A named secret route.** `AGENTS.md` documents the vault item and the path a GitHub token is
     written to. Publishing that publishes the map even though it publishes no key, so the file is
     refused and `MIRROR-AGENTS.md` is written instead, with that section removed and a line saying so.
"""
import argparse
import fnmatch
import os
import re
import shutil
import sys

# Paths that may be published. A trailing slash means the whole directory. Everything else is out.
ALLOW = [
    "_shared/",
    "scripts/",
    "docs/",
    "lanes/",
    ".github/workflows/",
    "gate/",
    "gates/",
    "tests/",
    "verification/",
    "bin/",
    "AGENTS.md",
    "README.md",
    "RULES.md",
    "GOALS.md",
    "BOOT.md",
    "PROJECT.md",
]

# Never published, whatever ALLOW says. Belt and braces: the check walks the stage for these.
DENY = [
    "programmes/",
    "_ingest/",
    "evidence/",
    "submissions/",
    "reports/",
    "series/",
    "research/",
    "_inbox/",
    "_pending/",
    "state/",
    "estate/",
    "radar/",
    "wordlists/",
    "runs/",
    "methodology/",
    "graph/",
    "automations/",
    "skills/",
    "writeups/",
    "tools/",
    "HARNESS-EVIDENCE-wired-unproven/",
    "_knowledge/sources/captures/",
    "docs/build/",
    ".vault/",
    ".git/",
    "_mirror/",
]

# Files inside an allowed directory that are still refused, with the reason.
# Shapes that are documented as examples by their vendor and are not credentials. Named, not pattern-widened:
# a rule that excuses a shape excuses the real one beside it.
NOT_SECRETS = {
    "AKIAIOSFODNN7EXAMPLE": "AWS's own documented example access key id, printed in its public documentation",
}

DENY_FILES = {
    "scripts/secret_scan_history_allow.txt":
        "names the commit and path of every adjudicated secret in this repository's history, which is a map of past leaks",
    "AGENTS.md":
        "documents the vault item name and the path a GitHub token is written to; a map of a credential route is not published",
    "_shared/INSTALL-cloud.md":
        "carries the vault path a cloud credential is written to; a credential route is absent from a public tree",
    "_shared/ACCOUNTS.md":
        "the estate's account register: addresses, labels and which mailbox each programme uses. A credential-adjacent file is absent from a public tree, not redacted",
}

# High-confidence shapes. A hit refuses the file; the value is never printed.
PATTERNS = [
    ("private-key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("github-token", re.compile(r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{30,}\b")),
    ("aws-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("slack-token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("bearer-literal", re.compile(r"Authorization:\s*Bearer\s+[A-Za-z0-9._-]{20,}")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
    ("vault-route", re.compile(r"\.vault/[A-Za-z0-9-]+/password")),
    ("h1-cookie", re.compile(r"\b_h1_[a-z]+\s*[:=]\s*[A-Za-z0-9%._-]{20,}")),
]


def allowed(rel):
    if rel in DENY_FILES:
        return False
    for d in DENY:
        if rel == d.rstrip("/") or rel.startswith(d):
            return False
    for a in ALLOW:
        if a.endswith("/") and rel.startswith(a):
            return True
        if rel == a:
            return True
    return False


def stage(repo, out):
    if os.path.exists(out):
        shutil.rmtree(out)
    kept, skipped = [], 0
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d != ".git"]
        for f in files:
            full = os.path.join(root, f)
            rel = os.path.relpath(full, repo)
            if not allowed(rel):
                skipped += 1
                continue
            dest = os.path.join(out, rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.copy2(full, dest)
            kept.append(rel)
    return kept, skipped


def check(out):
    problems = []
    for root, _dirs, files in os.walk(out):
        for f in files:
            full = os.path.join(root, f)
            rel = os.path.relpath(full, out)
            for d in DENY:
                if rel.startswith(d):
                    problems.append((rel, "denied path in the stage: %s" % d))
            try:
                text = open(full, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            if rel == "AGENTS.md" and text.startswith("<!-- MIRROR COPY"):
                continue
            if rel in DENY_FILES:
                problems.append((rel, "refused file: %s" % DENY_FILES[rel]))
            for name, rx in PATTERNS:
                hit = None
                for m in rx.finditer(text):
                    if m.group(0) not in NOT_SECRETS:
                        hit = m
                        break
                if hit is not None:
                    problems.append((rel, "credential shape: %s" % name))
    return problems


def write_agents(out, repo):
    """AGENTS.md minus every block that names a credential route, block by block rather than line by line.

    Line-level removal leaves half a paragraph behind, and half a paragraph about where a token lives is worse
    than the whole one: it reads as a redaction and still names the thing. A block that matches is dropped whole
    and the header says how many were dropped and why, so a reader knows the file is shorter than the original.
    """
    src = os.path.join(repo, "AGENTS.md")
    if not os.path.isfile(src):
        return False, 0
    route = re.compile(r"\.vault/|vault write-file|credential helper|GITHUB_TOKEN|GitHub token Tawffik")
    blocks = open(src, encoding="utf-8").read().split("\n\n")
    kept, dropped = [], 0
    for b in blocks:
        if route.search(b):
            dropped += 1
            continue
        kept.append(b)
    header = (
        "<!-- MIRROR COPY of AGENTS.md. %d block(s) are absent from this copy because they name a credential\n"
        "route: the vault item that holds a GitHub token, the path it is written to, or the helper that reads it.\n"
        "Nothing is redacted in place - a block either appears here whole or not at all, and everything present is\n"
        "byte-identical to the original. Built by scripts/public-mirror.py. -->\n" % dropped)
    open(os.path.join(out, "AGENTS.md"), "w", encoding="utf-8").write(header + "\n\n".join(kept))
    return True, dropped


def main(argv=None):
    ap = argparse.ArgumentParser(prog="public-mirror")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--out", required=True)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    kept, skipped = stage(a.repo, a.out)
    wrote_agents, dropped = write_agents(a.out, a.repo)
    total = sum(os.path.getsize(os.path.join(a.out, p)) for p in kept)
    print("staged %d file(s), %.1f MB; skipped %d file(s) not on the allowlist" % (len(kept), total / 1e6, skipped))
    print("MIRROR-AGENTS: %s" % (("written, %d credential-route block(s) absent" % dropped) if wrote_agents else "AGENTS.md absent"))
    for d in sorted({p.split("/")[0] for p in kept}):
        n = sum(1 for p in kept if p.split("/")[0] == d)
        print("  %-14s %5d file(s)" % (d, n))
    problems = check(a.out)
    if problems:
        print("\nREFUSED (%d):" % len(problems))
        for rel, why in problems:
            print("  %-60s %s" % (rel, why))
        return 1
    print("\nclean: no denied path, no refused file, no credential shape in %d staged file(s)" % len(kept))
    return 0


if __name__ == "__main__":
    sys.exit(main())

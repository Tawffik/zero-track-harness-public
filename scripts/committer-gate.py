#!/usr/bin/env python3
"""committer-gate - a commit written through the GitHub web editor must say so in its message.

Why this exists: on 2026-12-11 four commits landed on `main` authored as his GitHub account and committed by GitHub
itself, because the write path was the signed-in web session. The work was done for him and the name on it was his, but
nothing in the commit said an agent wrote it, and a web-editor commit skips the whole push path - no branch, no review,
no pre-push hook, no message-claim. The rule is not "never use the browser": a lane without a credential may. The rule
is that it has to say so, in the commit, where the next reader sees it.

The marker is a line in the message:

    Agent-written: true

What it refuses: a commit whose committer is the GitHub web editor, whose message carries no marker, and which is not
named in the baseline. The baseline exists because four commits are already on the refs and a commit cannot gain a
marker without a history rewrite, which is a larger risk than the string it would remove. It is a dated list, and the
gate refuses a baseline entry that no longer resolves, so the list cannot rot into a permanent exemption.

Usage:
    python3 scripts/committer-gate.py --repo .
    python3 scripts/committer-gate.py --log-file _shared/committer-log-fixture.txt   # the seeded case

Exit 1 on any unmarked web-editor commit, 0 when every one is marked or in the baseline, 3 when the log cannot be read.
"""
import argparse
import os
import re
import subprocess
import sys

MARKER = 'Agent-written: true'
# The rule starts here: before it, web-editor commits were the ordinary way this tree was written and there are
# hundreds of them. A gate that reds the whole history for a rule made today is a gate that gets switched off.
RULE_FROM = '2026-12-11T00:00:00+02:00'
WEB_COMMITTERS = ('noreply@github.com', 'web-flow')
BASELINE = os.path.join('_shared', 'COMMITTER-BASELINE.txt')
ATTESTED = os.path.join('_shared', 'AGENT-WRITTEN-ATTESTED.md')
SEP, REC = '\x1f', '\x1e'


def git_log(repo):
    p = subprocess.run(['git', '-C', repo, 'log', '--all', '--since=' + RULE_FROM,
                        '--format=%H%x1f%ce%x1f%B%x1e'], capture_output=True, text=True)
    if p.returncode != 0:
        return None
    return p.stdout


def parse(text):
    out = []
    for rec in text.split(REC):
        rec = rec.strip('\n')
        if not rec.strip():
            continue
        parts = rec.split(SEP)
        if len(parts) < 3:
            continue
        out.append({'sha': parts[0].strip(), 'committer': parts[1].strip(), 'message': parts[2]})
    return out


def baseline(repo):
    path = os.path.join(repo, BASELINE)
    if not os.path.isfile(path):
        return set()
    names = set()
    for line in open(path, encoding='utf-8'):
        line = line.split('#', 1)[0].strip()
        if not line:
            continue
        short = line.split()[0]
        full = subprocess.run(['git', '-C', repo, 'rev-parse', '--verify', '--quiet', short + '^{commit}'],
                              capture_output=True, text=True)
        names.add(full.stdout.strip() if full.returncode == 0 and full.stdout.strip() else short)
    return names


def attested(repo):
    """SHAs an attestation row names, resolved to full hashes.

    An attestation is not an exemption: a row answers the marker question for one commit, with who wrote it and why the
    marker is absent, and it does nothing for any other commit. The baseline answers a different question - a commit
    made before the rule existed - and the two are kept apart on purpose.
    """
    path = os.path.join(repo, ATTESTED)
    if not os.path.isfile(path):
        return set()
    names = set()
    for line in open(path, encoding="utf-8"):
        if not line.startswith("|"):
            continue
        cell = line.split("|")[1].strip().strip("`")
        if not re.match(r"^[0-9a-f]{7,40}$", cell):
            continue
        full = subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", cell + "^{commit}"],
                              capture_output=True, text=True)
        names.add(full.stdout.strip() if full.returncode == 0 and full.stdout.strip() else cell)
    return names


def main(argv=None):
    ap = argparse.ArgumentParser(prog='committer-gate')
    ap.add_argument('--repo', default='.')
    ap.add_argument('--log-file', default='', help='read a prepared log instead of asking git (the seeded case)')
    a = ap.parse_args(argv)
    root = os.path.abspath(a.repo)
    text = open(a.log_file, encoding='utf-8').read() if a.log_file else git_log(root)
    if text is None:
        print('committer-gate: CANNOT CHECK - git log could not be read, so no commit was judged')
        return 3
    commits = parse(text)
    if not commits:
        print('committer-gate: CANNOT CHECK - the log holds no commit, so nothing was judged')
        return 3
    known = baseline(root)
    vouched = attested(root)
    web = [c for c in commits if any(w in c['committer'].lower() for w in WEB_COMMITTERS)]
    unmarked = [c for c in web if MARKER not in c['message'] and c['sha'] not in known and c['sha'] not in vouched]
    stale = sorted(s for s in known if not any(c['sha'] == s for c in commits))
    for c in unmarked[:20]:
        print('::error::%s is committed by the GitHub web editor and says no `%s`, so a reader cannot tell it was '
              'written by an agent rather than by him' % (c['sha'][:9], MARKER))
    for s in stale:
        print('::error::%s is in %s and is not in the log, so the baseline is carrying an exemption that no longer '
              'refers to anything' % (s[:9], BASELINE))
    if unmarked or stale:
        print('committer-gate: %d unmarked web-editor commit(s), %d stale baseline row(s)' % (len(unmarked), len(stale)))
        return 1
    print('committer-gate: %d web-editor commit(s), every one marked or baselined; %d commit(s) read'
          % (len(web), len(commits)))
    return 0


if __name__ == '__main__':
    sys.exit(main())

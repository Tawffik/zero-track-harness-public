#!/usr/bin/env python3
"""Prove zt_scope.py refuses what it should and covers what it should.

Ten cases, each one a way a scope object turns into decoration if the script is wrong:
a shape it cannot read, a field it fills in silently, a wildcard that swallows the apex, an
out-of-scope host that reads as in scope, and a scope that names no hosts still passing a check.

  python3 scripts/zt_scope_selftest.py        # exit 0 when every case behaves
"""
from __future__ import annotations
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCOPE = os.path.join(HERE, "zt_scope.py")

CHAT = """# Scope - Example Chat Public

- Platform: Bugcrowd
- Programme: https://bugcrowd.com/engagements/example-chat
- **Scope read: 2026-11-30** (programme page fetched live).

## In scope

- Example server (Go)
- Example webapp (React)

## Out of scope

- `example-chat.com` and its subdomains

## Asset grid (the shape the ledger compiles)

| Tier | Covers | Band |
| --- | --- | --- |
| Core components | Example server, Example webapp | P1 $2,000 |
"""

CLOUD = """# Example Cloud - scope

Read live 2026-12-06 from https://bugcrowd.com/engagements/example-cloud (targets, "Program Rules").

| Asset class | Covers | Band |
| --- | --- | --- |
| Database services (Tier 1) | Example for OpenSearch, Example for Grafana | P1 16500-23100 |
| Website console (Tier 1) | console.example.io, example.io | P1 4100-4500 |

Out of scope, from the same page: `video.example.io`, `uptime.example.io`, and any service we did
not create.

## Account rules, verbatim

> Only use your @bugcrowdninja email addresses for testing accounts.
"""

WILD = """# Scope - Wildcard Co, Bugcrowd

- Platform: Bugcrowd
- Programme: https://bugcrowd.com/engagements/wildcard
- **Scope read: 2026-12-01**

## In scope

- `*.example.com`
- `www.example.org`

## Out of scope

- `video.example.com`
"""

NOAUTH = """# Scope - Nameless, nowhere
- **Scope read: 2026-12-02**

## In scope

- `app.example.dev`
"""

NODATE = """# Scope - Dateless, Bugcrowd

- Platform: Bugcrowd
- Programme: https://bugcrowd.com/engagements/dateless

## In scope

- `app.example.dev`
"""

MINT = """# Scope - Mint Co (own programme, by email)

- Platform: none - Mint Co runs its own programme and takes reports by email.
- Policy page: https://mint.example/bug-bounty
- **Scope read: 2026-12-09**

## In scope, in the programme's own words

> Focus on mint.example and app.mint.example.

## Asset grid (the shape the ledger compiles)

| Tier | Covers | Band |
| --- | --- | --- |
| Named products | mint.example, app.mint.example | $100 |

## Not named on the page

`account.mint.example` is the identity provider both products redirect to. It is **not** on the
page's list and it is **not** excluded either. Compare https://bugcrowd.com/engagements/mint-co,
the stub the other platform carries for this company.

## Fixtures

Both accounts created through the app.mint.example signup. `account.mint.example` sessions come
from the normal password login.
"""

GHSA = """# Scope - Ghsa Co

- Route: GitHub Security Advisories (GHSA) private reporting.

**Scope read: 2026-12-03.** Not re-read since.

- `ghsa.example` is in scope.
"""

CHANNEL = """# Scope - Channel Co

- Route: Example intake at (example.com/intake).

**Scope read: 2026-12-03.** Not re-read since.

- `channel.example` is in scope.
"""

PROSE = """# Scope - Prose Co, Intigriti

Programme: Intigriti, public and open. Scope read 2026-12-03.

## In scope

- `app.example.dev`
"""


def run(args, cwd):
    p = subprocess.run([sys.executable, SCOPE, "--repo", cwd] + args,
                       capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def prog(root, slug, files):
    d = os.path.join(root, "programmes", slug)
    os.makedirs(d, exist_ok=True)
    for name, body in files.items():
        with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
            fh.write(body)
    return d


def case(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + (("  <- " + detail) if detail and not cond else ""))
    return 0 if cond else 1


def main():
    root = tempfile.mkdtemp(prefix="ztscope-")
    bad = 0
    try:
        # A. the bullet shape, lowercase scope.md, product assets and no in-scope host
        d = prog(root, "chat", {"scope.md": CHAT})
        rc, out = run(["--slug", "chat"], root)
        obj = json.load(open(os.path.join(d, "scope.json"))) if rc == 0 else {}
        bad += case("A bullet shape is read and written", rc == 0, out)
        bad += case("A platform comes from the programme URL", obj.get("platform") == "Bugcrowd")
        bad += case("A the read date is the one next to the cue", obj.get("read_on") == "2026-11-30")
        bad += case("A assets come from the grid", len(obj.get("assets", [])) == 1)
        bad += case("A no host is in scope, and the object says so",
                    obj.get("in_scope_hosts") == [] and obj.get("host_coverage") == "none")

        # B. the table shape, uppercase SCOPE.md, an inline out-of-scope paragraph
        d = prog(root, "cloud", {"SCOPE.md": CLOUD})
        rc, out = run(["--slug", "cloud"], root)
        obj = json.load(open(os.path.join(d, "scope.json"))) if rc == 0 else {}
        bad += case("B uppercase SCOPE.md is the same file", rc == 0, out)
        bad += case("B asset rows are read from a table with an Asset class column",
                    len(obj.get("assets", [])) == 2)
        bad += case("B the inline out-of-scope paragraph is not in scope",
                    set(obj.get("out_of_scope_hosts", [])) == {"video.example.io", "uptime.example.io"})
        bad += case("B in-scope hosts are the console and the apex",
                    set(obj.get("in_scope_hosts", [])) == {"console.example.io", "example.io"})
        bad += case("B an @-address in the programme rules is not an asset",
                    "bugcrowdninja.com" not in obj.get("in_scope_hosts", []))
        bad += case("B the source hash is recorded",
                    isinstance(obj.get("source_sha256"), str) and len(obj.get("source_sha256", "")) == 64)

        # C. no scope file at all
        prog(root, "bare", {"README.md": "nothing here\n"})
        rc, out = run(["--slug", "bare"], root)
        bad += case("C a programme with no scope file is refused, not defaulted",
                    rc == 3 and "no scope.md" in out, out)

        # D. no platform and no authorisation reference
        prog(root, "noauth", {"scope.md": NOAUTH})
        rc, out = run(["--slug", "noauth"], root)
        # The rule changed on 2026-12-09 by the owner's decision: a page that names neither a platform page nor
        # an email channel is not refused for it. It is recorded as "not published", carried as that value, and
        # counted separately by scope-gate so it stays visible. A refusal here would now be the defect.
        bad += case("D a missing authorisation reference is recorded as not published, not refused",
                    "authorisation_reference" not in out, out)
        bad += case("D a missing platform is named", "platform" in out)

        # E. no date the policy was read
        prog(root, "nodate", {"scope.md": NODATE})
        rc, out = run(["--slug", "nodate"], root)
        bad += case("E a scope with no read date is refused", rc == 2 and "read_on" in out, out)

        # F. two scope files, in both directions: one that has drifted and one that still agrees. The pair that
        # agrees is the one this case exists for - the old rule resolved it silently by sort order, so a programme
        # could carry two scope pages and read green for as long as nobody edited one of them.
        prog(root, "twice", {"scope.md": WILD, "SCOPE.md": WILD + "\n- `extra.example.com`\n"})
        rc, out = run(["--slug", "twice"], root)
        bad += case("F two scope files that disagree are refused",
                    rc == 3 and "two scope files" in out, out)
        prog(root, "twin", {"scope.md": WILD, "SCOPE.md": WILD})
        rc, out = run(["--slug", "twin"], root)
        bad += case("F2 two scope files that agree are refused too, and both are named",
                    rc == 3 and "two scope files" in out and "SCOPE.md" in out and "scope.md" in out, out)
        prog(root, "single", {"SCOPE.md": WILD})
        rc, out = run(["--slug", "single"], root)
        bad += case("F3 one scope file is read, whatever its spelling", rc == 0, out)

        # G/H/I/K. the wildcard, and a check against an artifact
        d = prog(root, "wild", {"SCOPE.md": WILD})
        rc, _ = run(["--slug", "wild"], root)
        art = os.path.join(d, "sheet.md")
        def check(body):
            open(art, "w").write(body)
            return run(["--slug", "wild", "--check", art], root)
        rc, out = check("- `ccs.example.com`\n- `www.example.org`\n")
        bad += case("G a wildcard covers a host it does not name", rc == 0, out)
        rc, out = check("- `video.example.com`\n")
        bad += case("H an out-of-scope host fails the check", rc == 4 and "video.example.com" in out, out)
        rc, out = check("- `example.com`\n")
        bad += case("K a wildcard does not reach the apex", rc == 4, out)
        rc, out = check("- `elsewhere.test`\n")
        bad += case("H a host on no row fails the check", rc == 4, out)

        # I. a scope that names no hosts cannot judge a host
        d = os.path.join(root, "programmes", "chat")
        art2 = os.path.join(d, "sheet.md")
        open(art2, "w").write("- `chat.example.com`\n")
        rc, out = run(["--slug", "chat", "--check", art2], root)
        bad += case("I a hostless scope fails a host check instead of passing it",
                    rc == 4 and "cannot judge" in out, out)

        # L. a platform named in prose is a platform, and only the authorisation reference is missing
        prog(root, "prose", {"scope.md": PROSE})
        rc, out = run(["--slug", "prose"], root)
        obj = json.load(open(os.path.join(root, "programmes", "prose", "scope.json"))) if rc == 0 else {}
        bad += case("L a platform named in prose is read as the platform",
                    rc == 0 and "platform:" not in out, out)
        bad += case("L a page with no reference on it carries the literal not published",
                    obj.get("authorisation_reference") == "not published"
                    and obj.get("authorisation_reference_kind") == "not published",
                    str(obj.get("authorisation_reference"))[:60])

        # M. a platform URL cited in the file does not mint a platform or an authorisation
        d = prog(root, "mint", {"scope.md": MINT})
        rc, out = run(["--slug", "mint"], root)
        obj = json.load(open(os.path.join(d, "scope.json"))) if rc == 0 else {}
        bad += case("M a file that declares no platform is written with platform none", rc == 0, out)
        bad += case("M the platform line's sentence is not stored as the platform",
                    obj.get("platform") == "none", str(obj.get("platform"))[:60])
        bad += case("M a cited platform URL is not the authorisation reference",
                    obj.get("authorisation_reference") == "https://mint.example/bug-bounty"
                    or (obj.get("authorisation_reference") or "").startswith("https://mint.example"),
                    str(obj.get("authorisation_reference")))
        bad += case("M a section headed 'Not named on the page' does not put its host in scope",
                    "account.mint.example" not in (obj.get("in_scope_hosts") or []),
                    str(obj.get("in_scope_hosts")))

        # N. a dry run prints what it parsed instead of exiting 0 in silence
        rc, out = run(["--slug", "mint", "--no-write"], root)
        bad += case("N a dry run prints the platform it parsed", "platform 'none'" in out, out)
        bad += case("N a dry run prints the reference it parsed",
                    "https://mint.example" in out, out)
        bad += case("N a dry run says it wrote nothing", "wrote" not in out, out)

        # O/P. The four shapes, 2026-12-09. A page whose route is GitHub Security Advisories names GitHub's advisory
        # policy as the thing that binds it, so it is a platform even though the page links no advisory page; and a
        # page that names where to send and not who binds us is `not-stated`, not `none` and not refused.
        prog(root, "ghsa", {"scope.md": GHSA})
        d = os.path.join(root, "programmes", "ghsa")
        rc, out = run(["--slug", "ghsa"], root)
        obj = json.load(open(os.path.join(d, "scope.json"))) if rc == 0 else {}
        bad += case("O a GHSA route is the github-advisories platform",
                    obj.get("platform") == "github-advisories", str(obj.get("platform")))
        bad += case("O a page that links no advisory page carries the literal not published",
                    obj.get("authorisation_reference") == "not published"
                    and obj.get("authorisation_reference_kind") == "not published",
                    str(obj.get("authorisation_reference")))

        prog(root, "channel", {"scope.md": CHANNEL})
        d = os.path.join(root, "programmes", "channel")
        rc, out = run(["--slug", "channel"], root)
        obj = json.load(open(os.path.join(d, "scope.json"))) if rc == 0 else {}
        bad += case("P a submission channel with no platform stated is recorded as not-stated",
                    obj.get("platform") == "not-stated", str(obj.get("platform")))
        bad += case("P the channel is carried as written",
                    obj.get("authorisation_reference") == "example.com/intake",
                    str(obj.get("authorisation_reference")))

        # J. --all --strict refuses when one programme has no scope object. The wording is the summary line's
        # ("not covered by a scope object: ..."), not the per-programme refusal text, and the list must name
        # every programme that ended up without one: no scope prose (bare), a missing field (noauth, nodate)
        # and two scope files (twice, twin). This case asserted an older message ("no scope file") and so read
        # as a parser defect when the parser was right.
        # K. `--all` without `--strict` is the mode the chain's `scope` link runs, and until 2026-12-15 it exited 0
        # while refusing programmes: the 2026-12-10 log ends `not covered by a scope object: zoho` and the link was
        # recorded PASS. The refusal has to reach the exit code or the link is a green over objects it never wrote.
        rc_plain, out_plain = run(["--all"], root)
        bad += case("K --all without --strict refuses while a programme has no scope object",
                    rc_plain == 2 and "not covered by a scope object" in out_plain, out_plain)

        rc, out = run(["--all", "--strict"], root)
        bad += case("J --all --strict fails while a programme has no scope object",
                    rc == 2 and "not covered by a scope object" in out, out)
        bad += case("J the strict list names every programme without a scope object",
                    all(slug in out.split("not covered by a scope object:", 1)[-1]
                        for slug in ("bare", "noauth", "nodate", "twice", "twin")), out)
    finally:
        shutil.rmtree(root, ignore_errors=True)

    print("\n" + ("all cases behaved" if not bad else f"{bad} case(s) failed"))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

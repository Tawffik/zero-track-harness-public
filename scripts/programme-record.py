#!/usr/bin/env python3
"""programme-record - the two files a programme is missing when a finding cannot become a submission.

    python3 scripts/programme-record.py --repo . --write
    python3 scripts/programme-record.py --repo . --check

Why. Across the estate, SCOPE, attempts and LIFECYCLE exist for many programmes and TEST-ACCOUNTS.md
and REPORT.md existed for none at programme level. Those two are the stages where a finding becomes a
submission, so the absence is why nothing gets filed.

What each file is, and what it is not:

  TEST-ACCOUNTS.md  a record of what the programme's own text says about accounts, and which accounts
                    the estate holds. It never invents an account and never registers one. Where the
                    programme's text has not been read for account rules, the file says that and names
                    the page that would settle it.

  REPORT.md         the submission record: what was found, what was submitted and when, what came back,
                    and the next action. Where nothing was found, it says so and names what would be
                    needed to find it.

Only programmes with something to record get a file. A programme with no attempt, no submission, no
lifecycle row and no account text gets none, and the run says so by name: a page with a heading and
nothing under it is worse than no page.

Every line cites its source: `scope.json` fields, `LIFECYCLE.md` rows, `attempts/` files, or rows of
`submissions/LEDGER.md`. Nothing here is inferred from a silence.
Exit: 0 ok, 1 a file is out of date with its sources, 2 cannot run.
"""

import argparse
import json
import os
import re
import sys

ACCOUNT_RE = re.compile(r"account|regist|sign.?up|credential|login|log in|invite", re.I)
LIFECYCLE_ROW = re.compile(r"^\|\s*\d+\s*\|")
SUBMISSION_ROW = re.compile(r"^\|\s*L-\d+\s*\|")


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def programmes(repo):
    root = os.path.join(repo, "programmes")
    if not os.path.isdir(root):
        return []
    # Underscore-prefixed directories are not programmes (2026-12-12). programmes/_mcp/ holds an ecosystem
    # lane, not a programme: its own scope.md says "This directory is not a bug bounty programme" and that no
    # platform publishes a scope for it, so counting it made the estate report a programme with no object and
    # no STATE.md that could never have either. The lane stays where it is; the counter skips the underscore.
    return sorted(d for d in os.listdir(root)
                  if os.path.isdir(os.path.join(root, d)) and not d.startswith("_"))


def scope_of(repo, slug):
    path = os.path.join(repo, "programmes", slug, "scope.json")
    if not os.path.isfile(path):
        return None
    try:
        return json.loads(read(path))
    except Exception:
        return None


def account_lines(scope):
    """The programme's own lines about accounts, quoted with where they sit in the scope record."""
    out = []
    for line in (scope or {}).get("in_scope_text") or []:
        if ACCOUNT_RE.search(line):
            out.append(line.strip())
    return out[:6]


def lifecycle_rows(repo, slug):
    path = os.path.join(repo, "programmes", slug, "LIFECYCLE.md")
    if not os.path.isfile(path):
        return []
    rows = []
    for line in read(path).split("\n"):
        if not LIFECYCLE_ROW.match(line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4:
            continue
        raw = cells[1]
        m = re.search(r"\*\*(.+?)\*\*", raw)
        title = (m.group(1) if m else raw).strip().rstrip(":").strip()
        rows.append({"n": cells[0], "title": title, "status": cells[2],
                     "evidence": cells[3] if len(cells) > 3 else "",
                     "next": cells[4] if len(cells) > 4 else ""})
    return rows


def attempts(repo, slug):
    path = os.path.join(repo, "programmes", slug, "attempts")
    if not os.path.isdir(path):
        return []
    return sorted(f for f in os.listdir(path) if f.endswith(".md"))


def submission_rows(repo, slug, scope):
    path = os.path.join(repo, "submissions", "LEDGER.md")
    if not os.path.isfile(path):
        return []
    names = {slug.lower(), slug.replace("-", " ").lower()}
    if scope and scope.get("programme"):
        names.add(str(scope["programme"]).lower())
    out = []
    header = None
    for line in read(path).split("\n"):
        if not line.startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if SUBMISSION_ROW.match(line) and header:
            row = dict(zip(header, cells))
            haystack = " ".join(row.values()).lower()
            if not any(n and n in haystack for n in names):
                continue
            out.append({"id": row.get("#") or cells[0],
                        "platform": row.get("Platform", ""),
                        "title": row.get("Title as filed", "") or row.get("Title", ""),
                        "submitted": row.get("Submitted", ""),
                        "status": row.get("Current status", "")})
        elif cells and cells[0] in ("#", "id") and "Submitted" in cells:
            header = cells                      # the ten-column submission table starts here
    return out


GENERIC = {"www", "api", "api2", "app", "apps", "cdn", "com", "net", "org", "co", "io", "mail", "status",
           "docs", "test", "prod", "dev", "mcp", "us", "uk", "de", "fr", "it", "ru", "ch", "in", "shop", "blog"}


def account_tokens(scope, slug):
    """The names a row of _shared/ACCOUNTS.md would carry for this programme.

    A wildcard host used to contribute its first label, which for `*.classdojo.com` is `*` - and `*` sits in every
    bold line of that file. That is how a programme the estate holds no account for came back with six prose hits and
    a page saying authenticated testing was possible. The token is the registrable label, a pattern with a `*` left
    in it contributes nothing, a label that says nothing about the programme (`www`, `api`, `com`) is skipped, and a
    label that is neither the slug nor in the programme's own name is skipped too: `swisscom` owns 120 hosts and one
    of them is `digital.deals`, and `digital` matched DigitalOcean's row. A row in that file is only this
    programme's if it names this programme.
    """
    name = str((scope or {}).get("programme") or "").lower()
    tokens = []
    for host in (scope or {}).get("in_scope_hosts") or []:
        h = str(host).strip().lower()
        if h.startswith("*."):
            h = h[2:]
        if "*" in h:
            continue                                    # api-*.soundcloud.com names no single host
        parts = [p for p in h.split(".") if p]
        token = parts[-2] if len(parts) >= 2 else (parts[0] if parts else "")
        if len(token) < 3 or token in GENERIC or token in tokens:
            continue
        if slug.lower() in token or token in slug.lower() or (name and token in name):
            tokens.append(token)
    return tokens[:3]


def held_accounts(repo, slug, scope):
    """Rows of _shared/ACCOUNTS.md and a 00-brief/TEST-ACCOUNTS.md that name this programme."""
    out = []
    brief = os.path.join(repo, "programmes", slug, "00-brief", "TEST-ACCOUNTS.md")
    if os.path.isfile(brief):
        out.append("`programmes/%s/00-brief/TEST-ACCOUNTS.md` records this programme's accounts; it is the "
                   "source of truth for them and this file does not copy it." % slug)
    shared = os.path.join(repo, "_shared", "ACCOUNTS.md")
    hosts = account_tokens(scope, slug)
    if os.path.isfile(shared):
        for line in read(shared).split("\n"):
            low = line.lower()
            if slug.lower() not in low and not any(h and h in low for h in hosts):
                continue
            if line.lstrip().startswith("|"):
                out.append(line.strip()[:300])          # a row: the account itself
            else:
                for sentence in re.split(r"(?<=[.;])\s+", line.strip()):
                    slow = sentence.lower()
                    if slug.lower() in slow or any(h and h in slow for h in hosts):
                        out.append("mentioned in prose, not as a row: " + sentence.strip()[:260])
                        break
    return out[:6]


def report_for(repo, slug):
    scope = scope_of(repo, slug)
    rows = lifecycle_rows(repo, slug)
    tries = attempts(repo, slug)
    subs = submission_rows(repo, slug, scope)
    found = [r for r in rows if r["status"] == "FINDING"]
    if not (rows or tries or subs):
        return None
    name = (scope or {}).get("programme") or slug
    platform = (scope or {}).get("platform") or "not recorded"
    out = ["# %s - the submission record" % name, "",
           "**What this file is.** What has been found here, what was submitted and when, what came back, and "
           "the next action. Generated by `scripts/programme-record.py` from `LIFECYCLE.md`, `attempts/` and "
           "`submissions/LEDGER.md`; a row that is not in one of those is not here.", "",
           "**Platform:** %s. **Scope read:** %s." % (platform, (scope or {}).get("read_on") or "not recorded"), ""]
    out += ["## What has been found", ""]
    if found:
        for r in found:
            out.append("- **%s** - %s. Evidence: %s" % (r["title"], r["status"], r["evidence"][:300]))
    else:
        if subs:
            out.append("Nothing recorded as a FINDING in `LIFECYCLE.md`: %d class%s recorded, none with status FINDING; %d attempt file%s."
                       % (len(rows), "" if len(rows) == 1 else "es", len(tries), "" if len(tries) == 1 else "s"))
            out.append("")
            out.append("%d report%s submitted from this programme and listed in `submissions/LEDGER.md` below. The class "
                       "list and the submission list disagree, and the submission list is the platform's own record."
                       % (len(subs), "" if len(subs) == 1 else "s"))
            out.append("")
            out.append("What is still missing here: %s"
                       % ("a class measured to FINDING - " + "; ".join(r["title"] for r in rows[:3])
                          if rows else "a first attempt, from the scope in `scope.json` and the method for the asset tier"))
        else:
            out.append("Nothing. %d class%s recorded in `LIFECYCLE.md`, none with status FINDING; %d attempt file%s."
                       % (len(rows), "" if len(rows) == 1 else "es", len(tries), "" if len(tries) == 1 else "s"))
            out.append("")
            out.append("What would be needed to find something here: %s"
                       % ("a class measured to FINDING - " + "; ".join(r["title"] for r in rows[:3])
                          if rows else "a first attempt, from the scope in `scope.json` and the method for the asset tier"))
    out += ["", "## What was submitted and when", ""]
    if subs:
        out += ["| row | platform | title as filed | submitted | what came back |", "| --- | --- | --- | --- | --- |"]
        for s in subs:
            out.append("| %s | %s | %s | %s | %s |" % (s["id"], s["platform"], s["title"][:90], s["submitted"], s["status"][:80]))
    else:
        out.append("Nothing submitted from this programme in `submissions/LEDGER.md`.")
    out += ["", "## The next action", ""]
    open_rows = [r for r in rows if r["status"] == "OPEN"]
    if open_rows:
        out.append("- **%s** - %s" % (open_rows[0]["title"], open_rows[0]["next"][:300]))
    elif tries:
        out.append("- The last attempt is `attempts/%s`; its verdict is the row above, and the next action is "
                   "the class it names as untested." % tries[-1])
    else:
        out.append("- No attempt recorded. The next action is the duplicate floor (S1) against this programme's "
                   "own scope record, then recon (S2) on the hosts in `scope.json`.")
    out += ["", "## Sources", "",
            "- `programmes/%s/scope.json`" % slug,
            "- `programmes/%s/LIFECYCLE.md` (%d row%s)" % (slug, len(rows), "" if len(rows) == 1 else "s"),
            "- `programmes/%s/attempts/` (%d file%s)" % (slug, len(tries), "" if len(tries) == 1 else "s"),
            "- `submissions/LEDGER.md` (%d row%s)" % (len(subs), "" if len(subs) == 1 else "s"), ""]
    return "\n".join(out)


def accounts_for(repo, slug):
    scope = scope_of(repo, slug)
    lines = account_lines(scope)
    held = held_accounts(repo, slug, scope)
    if not lines and not held:
        return None
    name = (scope or {}).get("programme") or slug
    out = ["# %s - test accounts" % name, "",
           "**What this file is.** What the programme's own text says about accounts, what that means for what "
           "can be tested, and which accounts the estate already holds. **No account is invented or registered "
           "by this file.** Passwords live in the vault, never here.", ""]
    out += ["## What the programme's own text says", ""]
    if lines:
        for line in lines:
            out.append("- %s" % line)
        out.append("")
        out.append("Quoted from `programmes/%s/scope.json` `in_scope_text`, read %s."
                   % (slug, (scope or {}).get("read_on") or "date not recorded"))
    else:
        out.append("The scope record carries no line about accounts, so the programme's rules on them have not "
                   "been read. What would settle it: the programme's own policy page, whose authorisation "
                   "reference the scope record gives as `%s`"
                   % ((scope or {}).get("authorisation_reference") or "not named"))
    out += ["", "## Accounts the estate holds", ""]
    out += ["- %s" % h for h in held] if held else [
        "- None recorded for this programme. `_shared/ACCOUNTS.md` is where they would be listed."]
    out += ["", "## What that means for what can be tested", ""]
    text = " ".join(lines).lower()
    rows = [h for h in held if not h.startswith("mentioned in prose")]
    if "not needed" in text or "own accounts only" in text or "your account" in text or "own account" in text:
        out.append("- Testing is on our own accounts or unauthenticated: no programme account is required, and an "
                   "authenticated-only class cannot be measured here until one exists.")
    elif rows:
        out.append("- Authenticated testing is possible with the accounts above; a class that needs a second "
                   "principal needs two of them, and the count above is what decides whether it can be measured.")
    elif held:
        out.append("- `_shared/ACCOUNTS.md` mentions this programme's hosts in prose and carries no account row for "
                   "it, so nothing above can be counted as an account the estate holds; an authenticated class "
                   "cannot be measured until one exists.")
    elif lines:
        out.append("- The programme's text speaks about accounts but the estate holds none for it: an "
                   "authenticated class cannot be measured until an account is registered by him, not by a lane.")
    else:
        out.append("- Unknown. The file records the absence rather than guessing, because a wrong answer here "
                   "sends a lane at a login it cannot pass.")
    out += ["", "## Sources", "", "- `programmes/%s/scope.json`" % slug, "- `_shared/ACCOUNTS.md`", ""]
    return "\n".join(out)


def generate(repo):
    """slug -> {path: text} for the files that should exist."""
    out = {}
    for slug in programmes(repo):
        r = report_for(repo, slug)
        a = accounts_for(repo, slug)
        files = {}
        if r:
            files[os.path.join("programmes", slug, "REPORT.md")] = r
        if a:
            files[os.path.join("programmes", slug, "TEST-ACCOUNTS.md")] = a
        if files:
            out[slug] = files
    return out


MARKS = ("Generated by `scripts/programme-record.py`", "**No account is invented or registered by this file.**")


def on_disk(repo):
    """Every REPORT.md and TEST-ACCOUNTS.md this script wrote, whether or not its sources still support it.

    A page whose source line was read once and is read as nothing today used to stay on disk: `check` only walked
    the files the sources produce, so an orphan was invisible and the tree read clean while a page still said the
    estate held accounts it does not. 2026-12-13, the six orphans left by the wildcard-host defect below.
    """
    out = []
    for slug in programmes(repo):
        for name in ("REPORT.md", "TEST-ACCOUNTS.md"):
            rel = os.path.join("programmes", slug, name)
            path = os.path.join(repo, rel)
            if os.path.isfile(path) and any(m in read(path) for m in MARKS):
                out.append(rel)
    return out


def write(repo):
    made = {"report": 0, "accounts": 0, "unchanged": 0, "removed": 0}
    produced = generate(repo)
    wanted = {rel for files in produced.values() for rel in files}
    for rel in on_disk(repo):
        if rel not in wanted:                       # nothing in its sources supports it any more
            os.remove(os.path.join(repo, rel))
            made["removed"] += 1
    for slug, files in produced.items():
        for rel, text in files.items():
            path = os.path.join(repo, rel)
            old = read(path) if os.path.isfile(path) else None
            if old == text:
                made["unchanged"] += 1
                continue
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
            made["report" if rel.endswith("REPORT.md") else "accounts"] += 1
    return made


def check(repo):
    defects = []
    produced = generate(repo)
    wanted = {rel for files in produced.values() for rel in files}
    for rel in on_disk(repo):
        if rel not in wanted:
            defects.append("%s is no longer supported by its sources" % rel)
    for slug, files in produced.items():
        for rel, text in files.items():
            path = os.path.join(repo, rel)
            if not os.path.isfile(path):
                defects.append("%s is missing" % rel)
            elif read(path) != text:
                defects.append("%s is out of date with its sources" % rel)
    return defects


def prove():
    """Planted cases: a programme with data gets both files, a bare one gets none, and a stale file fails."""
    import shutil
    import tempfile

    root = tempfile.mkdtemp(prefix="programme-record-")
    os.makedirs(os.path.join(root, "programmes", "alpha"))
    os.makedirs(os.path.join(root, "programmes", "beta"))
    os.makedirs(os.path.join(root, "submissions"))
    os.makedirs(os.path.join(root, "programmes", "alpha", "attempts"))
    with open(os.path.join(root, "programmes", "alpha", "scope.json"), "w") as fh:
        json.dump({"programme": "Alpha", "platform": "hackerone", "read_on": "2026-12-12",
                   "in_scope_hosts": ["app.alpha.example"],
                   "in_scope_text": ["Test accounts: register one on the relay address."]}, fh)
    with open(os.path.join(root, "programmes", "alpha", "LIFECYCLE.md"), "w") as fh:
        fh.write("| 1 | **Cross-tenant read** the object is read by another tenant | FINDING | measured 2026-12-12 | retest |\n")
    with open(os.path.join(root, "programmes", "alpha", "attempts", "2026-12-12-x.md"), "w") as fh:
        fh.write("attempt\n")
    with open(os.path.join(root, "submissions", "LEDGER.md"), "w") as fh:
        fh.write("| # | Platform | Programme | Title as filed | Submitted | Current status | Burned | Backed by | Severity | Next move |\n"
                 "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
                 "| L-01 | HackerOne | Alpha | cross-tenant read | 2026-12-12 | Open | no | x | high | wait |\n")
    with open(os.path.join(root, "programmes", "beta", "scope.json"), "w") as fh:
        json.dump({"programme": "Beta", "in_scope_hosts": ["api.beta.example"],
                   "in_scope_text": ["In-scope: api.beta.example. Rewards: none."]}, fh)

    cases = []
    generated = generate(root)
    cases.append(("a programme with attempts and a lifecycle row gets a REPORT", "alpha" in generated and
                  any(p.endswith("REPORT.md") for p in generated["alpha"]), True))
    cases.append(("its account line produces a TEST-ACCOUNTS", any(p.endswith("TEST-ACCOUNTS.md") for p in generated.get("alpha", {})), True))
    cases.append(("a bare programme gets no file at all", "beta" not in generated, True))
    write(root)
    cases.append(("after --write the tree is current", check(root), []))
    with open(os.path.join(root, "programmes", "alpha", "REPORT.md"), "a") as fh:
        fh.write("\nedited by hand\n")
    cases.append(("a hand-edited file is refused", len(check(root)), 1))

    # a wildcard host used to name `*`, which is in every bold line of _shared/ACCOUNTS.md
    cases.append(("a wildcard host names its registrable label, not `*`",
                  account_tokens({"in_scope_hosts": ["*.classdojo.com", "api.hookdeck.com", "*.volk.is"]},
                                 "classdojo"), ["classdojo"]))
    cases.append(("a host label that is not the programme is not its account",
                  account_tokens({"in_scope_hosts": ["*.digital.deals", "*.swisscom.ch"]}, "swisscom"),
                  ["swisscom"]))

    # a page whose source line stops supporting it must not stay on disk reading clean
    with open(os.path.join(root, "programmes", "alpha", "scope.json"), "w") as fh:
        json.dump({"programme": "Alpha", "platform": "hackerone", "read_on": "2026-12-12",
                   "in_scope_hosts": ["app.alpha.example"],
                   "in_scope_text": ["In-scope: app.alpha.example."]}, fh)
    cases.append(("a page whose sources no longer support it is refused",
                  any(d.endswith("is no longer supported by its sources") for d in check(root)), True))
    write(root)
    cases.append(("--write removes it rather than leaving it on disk",
                  os.path.isfile(os.path.join(root, "programmes", "alpha", "TEST-ACCOUNTS.md")), False))
    shutil.rmtree(root, ignore_errors=True)

    bad = 0
    for name, got, want in cases:
        ok = got == want
        bad += 0 if ok else 1
        print("%-60s %s" % (name, "ok" if ok else "FAIL got %r want %r" % (got, want)))
    return 0 if bad == 0 else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="the two files a programme needs to turn a finding into a submission")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--prove", action="store_true")
    args = ap.parse_args(argv)
    if not os.path.isdir(os.path.join(args.repo, "programmes")):
        print("no programmes/ under %s" % args.repo)
        return 2
    if args.prove:
        rc = prove()
        if rc or not (args.write or args.check):
            return rc
    if args.write:
        made = write(args.repo)
        print("written: %d REPORT.md, %d TEST-ACCOUNTS.md, %d already current, %d removed (no sources left)"
              % (made["report"], made["accounts"], made["unchanged"], made["removed"]))
    if args.check or not args.write:
        defects = check(args.repo)
        for d in defects:
            print("DEFECT %s" % d)
        if defects:
            print("%d file(s) out of date; run --write" % len(defects))
            return 1
        print("ok: every programme file matches its sources")
    return 0


if __name__ == "__main__":
    sys.exit(main())

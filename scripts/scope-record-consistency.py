#!/usr/bin/env python3
"""Does a programme's prose scope page name the hosts its record holds?

Each programme carries its scope twice: `scope.json` (structured, what the board and the pipeline
authority are built from) and `scope.md`/`SCOPE.md` (the page a lane reads). Nothing compared them,
so one could drift from the other without anyone seeing it.

On 2026-12-11, 519 hosts across 33 programmes were checked and every one of them was named in its
prose. This gate keeps that at zero: a prose page that stops naming a host its record holds is a lane
reading a page that disagrees with the authority.

It also refuses a record that holds the same host on both lists. Until 2026-12-16 it could not, and
aiven's record held six that its own prose calls out of scope: the prose named them, so the naming check
passed, and the naming check was the only check running. A mention is not an authorisation, and a host
on both lists is the field and the sentence disagreeing about the same host.

    python3 scripts/scope-record-consistency.py --repo .            # judge
    python3 scripts/scope-record-consistency.py --repo . --prove    # planted cases, then judge

Exit 0 clean, 1 a record host the prose never names, 2 could not measure (no programmes/ directory).
"""
import argparse
import json
import os
import re
import shutil
import sys
import tempfile

PROSE = ("scope.md", "SCOPE.md")


def hosts_of(record):
    data = json.load(open(record, encoding="utf-8"))
    out = set(h.lower() for h in (data.get("in_scope_hosts") or []) if isinstance(h, str))
    for c in data.get("in_scope_conditional") or []:
        if isinstance(c, dict) and isinstance(c.get("host"), str):
            out.add(c["host"].lower())
    for a in data.get("assets") or []:
        if not isinstance(a, dict):
            continue
        for field in ("covers", "tier", "entity", "host"):
            value = a.get(field)
            if not isinstance(value, str):
                continue
            for tok in value.replace(",", " ").split():
                tok = tok.strip().strip("()[]<>'\"").lower()
                if "://" in tok:
                    tok = tok.split("://", 1)[1].split("/")[0]
                if tok.count(".") >= 1 and " " not in tok and not tok.endswith("."):
                    out.add(tok)
    return sorted(out)


def listed_both(record):
    """Hosts the record holds as in scope and as out of scope at the same time.

    A host on both lists is a contradiction the record should not be able to hold: the field a machine reads says yes
    while the sentence a person reads says no, and a lane that reads the JSON touches what the prose forbids.
    `scripts/scope-gate.py` prints `scope-contradiction` for such a host and hands the decision to a person, which is
    right for a lane mid-run and is not enough for the record: the record itself should not carry one. Normalised so
    `*.example.com` and `example.com` collide, because rule 99 says a wildcard names its own apex and one spelling on
    each list is the same contradiction.
    """
    data = json.load(open(record, encoding="utf-8"))

    def norm(host):
        return str(host).strip().lower().lstrip("*.")

    inn = {norm(h) for h in (data.get("in_scope_hosts") or []) if isinstance(h, str)}
    out = {norm(h) for h in (data.get("out_of_scope_hosts") or []) if isinstance(h, str)}
    return sorted(inn & out)


HOST_IN_TEXT = re.compile(r"\b(?:\*\.)?[a-z0-9][a-z0-9.-]*\.[a-z]{2,}\b")
EXCLUDING = ("excluded", "out of scope", "out-of-scope", "no current in-scope", "omitted", "not in scope")


def resolved_but_listed(record):
    """Hosts a record's own `known_disagreements` says are excluded, and its in-scope field still lists.

    The worst of the three shapes found on 2026-12-16, because the record contains its own correction and a machine reads
    the half that was not corrected. shopify carried it: its entry recorded the matter resolved on 2026-12-12 and its
    `in_scope_hosts` had not followed, four days later, in the record a watcher had already fired from.
    """
    data = json.load(open(record, encoding="utf-8"))
    entries = data.get("known_disagreements") or []
    if not entries:
        return []
    listed = {h.lower().lstrip("*.") for h in (data.get("in_scope_hosts") or []) if isinstance(h, str)}
    out = set()
    for entry in entries:
        text = (" ".join(str(x) for x in entry) if isinstance(entry, (list, tuple)) else str(entry)).lower()
        if not any(word in text for word in EXCLUDING):
            continue
        for host in HOST_IN_TEXT.findall(text):
            if host.lstrip("*.") in listed:
                out.add(host)
    return sorted(out)


def disagreement_rows(repo):
    """(slug, hosts) for every record whose own disagreement note contradicts its in-scope field."""
    programmes = os.path.join(repo, "programmes")
    if not os.path.isdir(programmes):
        return None
    rows = []
    for slug in sorted(os.listdir(programmes)):
        record = os.path.join(programmes, slug, "scope.json")
        if not os.path.isfile(record):
            continue
        hosts = resolved_but_listed(record)
        if hosts:
            rows.append((slug, hosts))
    return rows


def contradiction_rows(repo):
    """(slug, hosts) for every record holding a host on both lists."""
    programmes = os.path.join(repo, "programmes")
    if not os.path.isdir(programmes):
        return None
    rows = []
    for slug in sorted(os.listdir(programmes)):
        record = os.path.join(programmes, slug, "scope.json")
        if not os.path.isfile(record):
            continue
        both = listed_both(record)
        if both:
            rows.append((slug, both))
    return rows


REPO_REQUIRED = ("owner", "repo", "ref", "resolved_commit", "resolved_on", "licence", "language")
COMMIT = re.compile(r"^[0-9a-f]{40}$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def repo_assets_of(record):
    data = json.load(open(record, encoding="utf-8"))
    return [a for a in (data.get("repo_assets") or []) if isinstance(a, dict)]


def repo_defects(repo):
    """(slug, defect) for every repository asset that is incomplete, or unnamed by its prose page.

    A repository asset is the non-host half of the same coverage rule the hosts are held to: the record says which
    code, and the prose page a lane reads has to name it. Nothing else in the estate checks a record whose asset is a
    branch rather than a host, so without this a code programme could be written in and never read.
    """
    programmes = os.path.join(repo, "programmes")
    if not os.path.isdir(programmes):
        return None
    defects = []
    for slug in sorted(os.listdir(programmes)):
        folder = os.path.join(programmes, slug)
        record = os.path.join(folder, "scope.json")
        if not os.path.isfile(record):
            continue
        assets = repo_assets_of(record)
        if not assets:
            continue
        prose = next((os.path.join(folder, n) for n in PROSE if os.path.isfile(os.path.join(folder, n))), None)
        text = open(prose, encoding="utf-8", errors="ignore").read().lower() if prose else ""
        for a in assets:
            missing = [f for f in REPO_REQUIRED if not str(a.get(f) or "").strip()]
            if missing:
                defects.append((slug, "repository asset is missing %s" % ", ".join(missing)))
            commit = str(a.get("resolved_commit") or "")
            if commit and not COMMIT.match(commit):
                defects.append((slug, "resolved_commit %r is not a 40-character commit" % commit))
            when = str(a.get("resolved_on") or "")
            if when and not DATE.match(when):
                defects.append((slug, "resolved_on %r is not a YYYY-MM-DD date" % when))
            if prose is None:
                defects.append((slug, "repository asset has no prose page to name it"))
                continue
            name = ("%s/%s" % (a.get("owner") or "", a.get("repo") or "")).strip("/").lower()
            if name and name not in text:
                defects.append((slug, "prose page never names %s" % name))
            ref = str(a.get("ref") or "").strip().lower()
            if ref and ref not in text:
                defects.append((slug, "prose page never names the ref %r" % ref))
    return defects


def scan(repo):
    """(rows, hosts_checked, unnamed_total). A row is (slug, hosts, prose_path_or_None, unnamed)."""
    programmes = os.path.join(repo, "programmes")
    if not os.path.isdir(programmes):
        return None
    rows, checked, unnamed_total = [], 0, 0
    for slug in sorted(os.listdir(programmes)):
        folder = os.path.join(programmes, slug)
        record = os.path.join(folder, "scope.json")
        if not os.path.isfile(record):
            continue
        hosts = hosts_of(record)
        prose = next((os.path.join(folder, n) for n in PROSE if os.path.isfile(os.path.join(folder, n))), None)
        if prose is None:
            rows.append((slug, hosts, None, []))
            continue
        text = open(prose, encoding="utf-8", errors="ignore").read().lower()
        unnamed = [h for h in hosts if h not in text]
        checked += len(hosts)
        unnamed_total += len(unnamed)
        rows.append((slug, hosts, prose, unnamed))
    return rows, checked, unnamed_total


def prove():
    ok = True
    tmp = tempfile.mkdtemp(prefix="scope-consistency-prove-")
    try:
        for case, prose_body, want in (("named", "hosts: api.demo.example", 0),
                                       ("dropped", "hosts: nothing here", 1)):
            folder = os.path.join(tmp, case, "programmes", "demo")
            os.makedirs(folder)
            with open(os.path.join(folder, "scope.json"), "w", encoding="utf-8") as fh:
                json.dump({"slug": "demo", "in_scope_hosts": ["api.demo.example"], "assets": []}, fh)
            with open(os.path.join(folder, "scope.md"), "w", encoding="utf-8") as fh:
                fh.write(prose_body + "\n")
            rows, _checked, unnamed = scan(os.path.join(tmp, case))
            got = 1 if unnamed else 0
            print("prove %-8s want exit %d, got %d" % (case, want, got))
            ok = ok and got == want
        for case, note, want in (("note-contradicted", ["x", "scope.md: cdn.demo.example is excluded", ""], 1),
                                 ("note-agrees", ["x", "scope.md: other.demo.example is excluded", ""], 0)):
            folder = os.path.join(tmp, case, "programmes", "demo")
            os.makedirs(folder)
            with open(os.path.join(folder, "scope.json"), "w", encoding="utf-8") as fh:
                json.dump({"slug": "demo", "in_scope_hosts": ["cdn.demo.example"],
                           "known_disagreements": [note]}, fh)
            got = 1 if disagreement_rows(os.path.join(tmp, case)) else 0
            print("prove %-16s want exit %d, got %d" % (case, want, got))
            ok = ok and got == want
        for case, hosts_in, hosts_out, want in (("both-lists", ["api.demo.example"], ["api.demo.example"], 1),
                                                ("split-lists", ["api.demo.example"], ["other.demo.example"], 0)):
            folder = os.path.join(tmp, case, "programmes", "demo")
            os.makedirs(folder)
            with open(os.path.join(folder, "scope.json"), "w", encoding="utf-8") as fh:
                json.dump({"slug": "demo", "in_scope_hosts": hosts_in, "out_of_scope_hosts": hosts_out,
                           "assets": []}, fh)
            got = 1 if contradiction_rows(os.path.join(tmp, case)) else 0
            print("prove %-12s want exit %d, got %d" % (case, want, got))
            ok = ok and got == want
        asset = {"kind": "source_repository", "owner": "demoorg", "repo": "demo", "ref": "master",
                 "resolved_commit": "0" * 40, "resolved_on": "2026-12-12", "licence": "MIT", "language": "C++"}
        for case, prose_body, mutate, want in (
                ("repo-named", "asset: demoorg/demo at master", None, 0),
                ("repo-unnamed", "asset: something else entirely", None, 1),
                ("repo-no-commit", "asset: demoorg/demo at master", "resolved_commit", 1)):
            folder = os.path.join(tmp, case, "programmes", "demo")
            os.makedirs(folder)
            a = dict(asset)
            if mutate:
                a.pop(mutate)
            with open(os.path.join(folder, "scope.json"), "w", encoding="utf-8") as fh:
                json.dump({"slug": "demo", "in_scope_hosts": [], "assets": [], "repo_assets": [a]}, fh)
            with open(os.path.join(folder, "scope.md"), "w", encoding="utf-8") as fh:
                fh.write(prose_body + "\n")
            defects = repo_defects(os.path.join(tmp, case)) or []
            got = 1 if defects else 0
            print("prove %-13s want exit %d, got %d %s" % (case, want, got, "; ".join(d for _, d in defects)))
            ok = ok and got == want
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return ok


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--prove", action="store_true")
    args = ap.parse_args(argv)

    if args.prove and not prove():
        print("FAIL: the gate's own planted cases did not behave")
        return 1

    result = scan(os.path.abspath(args.repo))
    if result is None:
        print("CANNOT CHECK: no programmes/ directory under %s" % os.path.abspath(args.repo))
        return 2
    rows, checked, unnamed_total = result

    print("%-24s %6s %8s  %s" % ("programme", "record", "unnamed", "prose"))
    for slug, hosts, prose, unnamed in rows:
        if prose is None:
            print("%-24s %6d %8s  no scope.md" % (slug, len(hosts), "-"))
            continue
        print("%-24s %6d %8d  %s" % (slug, len(hosts), len(unnamed), os.path.basename(prose)))
    print("\nhosts in records that carry a prose page: %d, not named in the prose: %d" % (checked, unnamed_total))

    defects = repo_defects(os.path.abspath(args.repo))
    if defects:
        print("\nrepository assets in records, and what is wrong with them: %d defect(s)" % len(defects))
        for slug, why in defects:
            print("  %s: %s" % (slug, why))
    elif defects is not None:
        print("\nrepository assets in records: every one complete and named by its prose page")

    disagree = disagreement_rows(os.path.abspath(args.repo)) or []
    if disagree:
        print("\nFAIL: a record's own known_disagreements says a host is excluded and its in-scope field lists it: "
              "%d programme(s)" % len(disagree))
        for slug, hosts in disagree:
            print("  %s: %s" % (slug, ", ".join(hosts)))
    else:
        print("\nrecords whose own disagreement note contradicts their in-scope field: 0")

    both = contradiction_rows(os.path.abspath(args.repo)) or []
    if both:
        print("\nFAIL: a record holds the same host in scope and out of scope: %d programme(s)" % len(both))
        for slug, hosts in both:
            print("  %s: %s" % (slug, ", ".join(hosts)))
    else:
        print("\nhosts held on both lists in one record: 0")

    if defects:
        print("\nFAIL: a repository asset is incomplete or unnamed by its prose page")
        return 1

    if both or disagree:
        print("\nFAIL: the field a machine reads and the sentence a person reads disagree about the same host")
        return 1

    if unnamed_total:
        print("\nFAIL: a record holds hosts its prose page never names:")
        for slug, _hosts, prose, unnamed in rows:
            if unnamed:
                print("  %s: %s" % (slug, ", ".join(unnamed[:8]) + (" ..." if len(unnamed) > 8 else "")))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

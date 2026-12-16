#!/usr/bin/env python3
"""Fail when a programme's ledger names an asset or a host its own scope does not cover.

SYNTHESIS.md change 1's second half: `zt_scope.py` builds the object; this is the gate that reads it
against the record. Decepticon's reason for one materialisation path applies here: if the guard is only
consulted where a lane happens to remember it, the guardrail depends on how the work started.

What it checks, per programme, and nothing else:

  host-out-of-scope   a host the ledger names is on the scope page's out-of-scope list
  host-not-in-scope   a host the ledger names is on no in-scope row and no wildcard covers it
  asset-not-in-scope  an asset the ledger compiles is not named by any in-scope row

A plugin programme covers plugins as a class: its scope page will never name each plugin, so our
ledger compiling one row per plugin is our modelling choice and not a scope gap. On such a programme
the notes collapse to one line carrying the count and it is information. The list is here rather
than inferred, because the same shape on a programme whose assets are hosts is a real gap and the
difference cannot be read off the folder.
  scope-cannot-judge  the scope names no hosts, so it cannot judge a ledger that names hosts

Platform hosts and the scope's own authorisation page are never assets, and are skipped.

Exit: 0 clean, 2 violations, 3 nothing to check, 4 a scope object that cannot judge.

A folder with a scope object and no ledger is named by why: `no-ledger` when it holds a STATE.md the
ledger generator can compile, `no programme record yet` when it holds none. Neither is a pass; both are
counted in the closing line so a reader sees an open gap rather than a programme that went quiet.

  python3 scripts/scope-gate.py --repo .
  python3 scripts/scope-gate.py --repo . --slug aiven --verbose
"""
from __future__ import annotations
import argparse
import contextlib
import io
import json
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zt_scope as S


def load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError):
        return None


def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def scope_text(obj) -> str:
    parts = [a.get("covers", "") for a in obj.get("assets", [])]
    parts += obj.get("in_scope_text", [])
    parts += obj.get("in_scope_hosts", [])
    return norm(" ".join(parts))


EXCLUDE_KEY = re.compile(r"(?i)exclud|out.of.scope|not.in.scope|\bdead\b|refus|reject|\bsource\b|citation|provenance|\bevidence\b")


def drop_echoed_tier(node):
    """A row whose name is a wildcard and whose `tier` is that same name with the `*` dropped is one statement, not
    two: the intake copied the name into tier and lost the wildcard character on the way. Keeping it would fail the
    programme for a host its own row never named (tiktok's `*.tiktokv.com` / `.tiktokv.com`, 2026-12-09)."""
    if isinstance(node, dict):
        nm, tier = node.get("name"), node.get("tier")
        if isinstance(nm, str) and nm.startswith("*.") and isinstance(tier, str) and tier.strip() == nm.replace("*", ""):
            node = {k: v for k, v in node.items() if k != "tier"}
        return {k: drop_echoed_tier(v) for k, v in node.items()}
    if isinstance(node, list):
        return [drop_echoed_tier(v) for v in node]
    return node


def hosts_of(node, acc=None, skipping=False):
    """Every host named anywhere in a JSON document, in keys or string values, except under a key
    that already says the row is an exclusion. A ledger that records `excluded_claims` is doing the
    right thing by naming the host it refused; failing it for that would teach lanes to stop
    recording the refusal."""
    acc = set() if acc is None else acc
    if isinstance(node, dict):
        for k, v in node.items():
            hosts_of(k, acc, skipping)
            hosts_of(v, acc, skipping or bool(EXCLUDE_KEY.search(str(k))))
    elif isinstance(node, list):
        for v in node:
            hosts_of(v, acc, skipping)
    elif isinstance(node, str) and not skipping:
        pats = re.findall(r"(?<![\w.-])\*\.[a-z0-9-]+(?:\.[a-z0-9-]+)+", node.lower())
        if pats and not S.hosts_in(node.replace("*", "x")):
            # The string is nothing but a wildcard: it states the wildcard, and reducing it to its apex would invent
            # a host the row never named (that is what failed `*.tiktokv.com` as `tiktokv.com`).
            acc |= set(pats)
            return acc
        acc |= S.hosts_in(node)
        # A row that states a wildcard states the wildcard, not a claim about its apex: `*.tiktokv.com` came
        # straight out of TikTok's own Tier 1 table, and reducing it to `tiktokv.com` made the gate report the
        # programme's own scope row as an uncovered host. The pattern is kept as written and matched as a
        # pattern, so a wildcard the scope does not list still fails (ruling by main, 2026-12-09).
        for pat in re.findall(r"(?<![\w.-])\*\.[a-z0-9-]+(?:\.[a-z0-9-]+)+", node.lower()):
            acc.add(pat)
    return acc


ASSET_FIELD = re.compile(r"^assets\[\d+\]\.name$")
# A row of the ledger is a record of work done: a host named in one of its fields is a claim that work happened on
# that host, not a sentence about what we could not do or what constrains us. Keyed on the field's position - a field
# of `rows[N]` - rather than on any one field name, so renaming `note` to `observation` cannot turn the refusal back
# into a warning (ruling by main, 2026-12-09).
WORK_RECORD_FIELD = re.compile(r"^rows\[\d+\]\..+")


def hosts_with_paths(node, prefix="", acc=None, skipping=False):
    """Every host in the ledger with the field it was read from, so the gate can tell an asset claim from a sentence.

    A programme must not go red because its own reproduction note names a host, and a host we intend to test must not
    escape the gate by sitting in prose: the first prints as a warning naming the field, the second still fails. What
    the gate must never do is infer an asset from a sentence (ruling by main, 2026-12-09).
    """
    acc = {} if acc is None else acc
    if isinstance(node, dict):
        for k, v in node.items():
            hosts_with_paths(k, f"{prefix}.<key>" if prefix else "<key>", acc, skipping)
            path = f"{prefix}.{k}" if prefix else str(k)
            hosts_with_paths(v, path, acc, skipping or bool(EXCLUDE_KEY.search(str(k))))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            hosts_with_paths(v, f"{prefix}[{i}]", acc, skipping)
    elif isinstance(node, str) and not skipping:
        found = set()
        pats = re.findall(r"(?<![\w.-])\*\.[a-z0-9-]+(?:\.[a-z0-9-]+)+", node.lower())
        if pats and not S.hosts_in(node.replace("*", "x")):
            found |= set(pats)
        else:
            found |= S.hosts_in(node)
            found |= set(re.findall(r"(?<![\w.-])\*\.[a-z0-9-]+(?:\.[a-z0-9-]+)+", node.lower()))
        for h in found:
            acc.setdefault(h, prefix or "<root>")
    return acc


READING_HEAD = re.compile(r"(?i)^#{1,6}\s*contradictory rows, read conservatively\s*\((\d{4}-\d{2}-\d{2})\)")
READING_SENTENCE = "Treated as out of scope until the programme resolves it"
READING_HOST = re.compile(r"`([a-z0-9*][a-z0-9.*-]*\.[a-z]{2,})`")


def recorded_readings(prog):
    """{host: date} for contradictions the programme's own scope record has already read conservatively.

    The gate prints a contradiction as a failure and asks for a reading. A reading that has been written cannot
    stay invisible to the gate, or the red can never close and a lane learns to scroll past it. So the reading is
    read from the file, in the dated section that holds it, and it is still printed and still counted - visible,
    not silent (ruling by main, 2026-12-09).
    """
    out = {}
    for name in ("SCOPE.md", "scope.md"):
        path = os.path.join(prog, name)
        if not os.path.isfile(path):
            continue
        date = None
        for line in open(path, encoding="utf-8", errors="ignore"):
            m = READING_HEAD.match(line)
            if m:
                date = m.group(1)
                continue
            if line.startswith("#"):
                date = None
                continue
            if date and READING_SENTENCE in line:
                for host in READING_HOST.findall(line):
                    out[host.lower()] = date
    return out


# A programme whose scope is a class of software rather than a set of hosts. Add a slug here only when
# its scope page covers plugins as a class; anything else keeps the per-asset failure.
PLUGIN_CLASS = {"wordpress-plugins"}


def scope_line(prog, pattern):
    """The scope file and line that lists a pattern, so the printed line says where it was read."""
    for name in ("SCOPE.md", "scope.md"):
        path = os.path.join(prog, name)
        if not os.path.isfile(path):
            continue
        for i, line in enumerate(open(path, encoding="utf-8", errors="ignore"), 1):
            if pattern.lower() in line.lower():
                return f"{name} line {i}"
    return ""


def check_programme(repo: str, slug: str, verbose=False):
    prog = os.path.join(repo, "programmes", slug)
    # Two scope files is two scopes, and it is a failure of the programme folder rather than a reason not to judge:
    # the object may be present and green while the page it was built from is one of two that can drift apart. The
    # refusal names both files, because the fix is to delete one and a reader cannot delete what is not named.
    _one, _note = S.find_scope_file(prog)
    if _one is None and _note.startswith("two scope files"):
        return 2, [("two-scope-files", _note + " - a programme has one scope page")]
    readings = recorded_readings(prog)
    scope = load(os.path.join(prog, "scope.json"))
    ledger = drop_echoed_tier(load(os.path.join(prog, "LEDGER.json")))
    if not scope:
        return 3, [("no-scope-object", "no scope.json; run scripts/zt_scope.py --slug " + slug)]
    if not ledger:
        return 3, [("no-ledger", "no LEDGER.json to judge")]
    records, malformed = S.structured_names(ledger)
    if scope.get("host_coverage") == "none":
        # The page states its assets as a class and names no host, so the host axis does not apply here and there
        # is nothing on this page to judge a host against. That is not a failure of the ledger and it is not a
        # pass: it is a measurement this gate cannot make, said out loud with the hosts it could not judge, and
        # it is exit 6 - the loop's third status - rather than a red that blocks every push in the estate.
        # Reading a host off the page's prose instead would be inventing a grant (owner's rule, 2026-12-09).
        named = sorted((hosts_of(ledger) - set(S.PLATFORMS)) - set(records))
        if named:
            return 6, [("host-axis-not-applicable",
                        "no host on the scope page (host_coverage none), so the host axis is not measured: "
                        + ", ".join(named))]
        return 0, []

    skip = set(S.PLATFORMS)
    auth = scope.get("authorisation_reference") or ""
    if auth:
        skip.add(re.sub(r"^https?://(www\.)?", "", auth).split("/")[0].lower())

    problems = []
    listed = {p.lower() for p in scope.get("in_scope_hosts", [])}
    refused = {}
    for e in (ledger.get("excluded_claims") or []):
        if isinstance(e, dict) and e.get("name"):
            refused[str(e["name"]).lower()] = e
    paths = hosts_with_paths(ledger)
    named = sorted(h for h in paths if h not in skip and h not in records)
    for h in named:
        if h.lower() in refused:
            # A verdict the ledger records: printed with its reason and its citation, and counted, so an exclusion list
            # cannot become a place for inconvenient rows to disappear (ruling by main, 2026-12-09).
            problems.append(("excluded", (h, refused[h.lower()])))
            continue
        if h.startswith("*.") and h.lower() in listed:
            # The row is the scope's own wildcard, character for character, not a claim about its apex. It is
            # printed rather than passed silently: a pass nobody can see is a red nobody can see (ruling by
            # main, 2026-12-09).
            problems.append(("wildcard-row", (h, scope_line(prog, h))))
            continue
        out = any(S.match(h, o) for o in scope.get("out_of_scope_hosts", []))
        cond = next((c for c in (scope.get("in_scope_conditional") or [])
                     if isinstance(c, dict) and c.get("host") and S.match(h, c["host"])), None)
        inn = any(S.match(h, i) for i in scope.get("in_scope_hosts", [])) or bool(cond)
        if cond and not out:
            # A host the record allows only under a condition it states - aiven's `aivencloud.com`, where the page
            # permits only a service we created and control. A static list cannot express that, and 2026-12-16 showed
            # both wrong answers: on both lists the field and the prose disagreed, and off the list entirely the record
            # refused work the published scope permits, which is the refusal rule 98 names as our defect. So the record
            # names the condition, and the gate prints it: an authorisation the lane has to satisfy, never a silent pass.
            problems.append(("scope-conditional", (h, cond.get("condition") or "", cond.get("source") or "")))
            continue
        prose_in = {e["host"].lower(): e for e in (scope.get("in_scope_by_prose") or []) if isinstance(e, dict)}
        implied = {e["host"].lower(): e for e in (scope.get("in_scope_by_implication") or []) if isinstance(e, dict)}
        if h.lower() in implied:
            # A sentence that presupposes a host is not a sentence that grants it. It prints so the question is visible,
            # and it never counts as an authorisation (ruling by main, 2026-12-09).
            problems.append(("prose-implied", (h, implied[h.lower()].get("source", ""))))
            continue
        if h.lower() in prose_in:
            # An authorisation that lives in a sentence is printed, never silent (ruling by main, 2026-12-09).
            problems.append(("prose-scope", (h, prose_in[h.lower()].get("source", ""))))
            continue
        if not ASSET_FIELD.match(paths.get(h, "")):
            # A host read from a sentence is not an asset claim. What the sentence is for decides: a field of a
            # ledger row records work we did, so naming a host there is a claim that work happened on it and it
            # fails; a constraint, an open question or a surface note records what we could not do or what we saw,
            # so it prints with the field it came from and does not fail the programme (ruling by main, 2026-12-09).
            if WORK_RECORD_FIELD.match(paths.get(h, "")):
                if out:
                    problems.append(("row-host", (h, paths.get(h, "?"), "the published scope excludes it")))
                elif not inn:
                    problems.append(("row-host", (h, paths.get(h, "?"), "not in the published scope; a row naming "
                                                                           "it is a claim that work happened there")))
                continue
            if out:
                problems.append(("prose-host", (h, paths.get(h, "?"), "the published scope excludes it")))
            elif not inn:
                problems.append(("prose-host", (h, paths.get(h, "?"), "not in the published scope; if this is an "
                                                                     "intended asset it needs a row")))
            continue
        if out and inn:
            # the page names it on both lists, or one list is conditional; a person decides, and
            # the gate says so instead of picking the answer the record would like.
            if h.lower() in readings:
                problems.append(("scope-contradiction-read", (h, readings[h.lower()])))
            else:
                problems.append(("scope-contradiction", h))
        elif out:
            problems.append(("host-out-of-scope", h))
        elif not inn:
            problems.append(("host-not-in-scope", h))

    text = scope_text(scope)
    for asset in ledger.get("assets", []) or []:
        name = asset.get("name") or asset.get("id") or ""
        if not name or name.lstrip().startswith("("):
            continue  # a placeholder row is not an asset claim
        if S.hosts_in(name):
            continue  # judged as a host above
        if norm(name) and norm(name) not in text:
            # a name is in scope when every distinctive word of it appears on an in-scope row
            words = [w for w in norm(name).split() if len(w) > 3]
            if words and not all(w in text for w in words):
                problems.append(("asset-not-in-scope", name))
    # Every record is printed, judged or not: an exclusion that disappears from the output is
    # indistinguishable from a name that was never there. The printed line is the whole record, so a
    # reader can see the date and the evidence behind it without opening the ledger.
    for r in records.values():
        problems.append(("name-not-judged", r))
    for host, missing in malformed:
        problems.append(("name-record-incomplete", (host, missing)))
    if verbose:
        print(f"  {slug}: {len(named)} host(s) and {len(ledger.get('assets', []))} asset(s) judged, "
              f"{len(records)} name record(s) not judged")
    if slug in PLUGIN_CLASS:
        assets = [w for k, w in problems if k == "asset-not-in-scope"]
        if assets:
            problems = [p for p in problems if p[0] != "asset-not-in-scope"]
            problems.append(("asset-class-note", (slug, len(assets))))
    failing = [p for p in problems if p[0] not in ("asset-class-note", "scope-contradiction-read", "wildcard-row", "excluded", "prose-host", "prose-scope", "prose-implied",
                                                   "scope-conditional",
                                                   "name-not-judged", "name-record-incomplete")]
    return (2 if failing else 0), problems


def report(slug, problems):
    for kind, what in problems:
        if kind == "name-not-judged":
            print(f"{slug}: not judged ({what['kind']}, {what['date']}): {what['host']} - {what['evidence']}")
        elif kind == "name-record-incomplete":
            print(f"{slug}: NOTE name-record for {what[0]} is missing {', '.join(what[1])}; the name is still judged")
        elif kind == "asset-class-note":
            print(f"{slug}: NOTE asset-not-in-scope: {what[1]} asset row(s) that no in-scope row names; "
                  f"this programme's scope covers the software as a class, so a per-plugin ledger row is our "
                  f"modelling choice and not a scope gap (information, not a failure)")
        elif kind == "asset-not-in-scope":
            print(f"{slug}: FAIL asset-not-in-scope: {what} - our ledger compiles an asset the scope page does "
                  f"not cover; close it by removing the row or citing the in-scope row that names it")
        elif kind == "scope-contradiction-read":
            print(f"{slug}: NOTE scope-contradiction-read: {what[0]} - reading recorded {what[1]}: treated as out "
                  f"of scope until the programme resolves it (information, not a failure)")
        elif kind == "prose-implied":
            print(f"{slug}: in scope by implication only: {what[0]} ({what[1]} is a prohibition, not a grant) - not a "
                  f"basis for testing without the programme's word")
        elif kind == "prose-scope":
            print(f"{slug}: in scope by prose: {what[0]} ({what[1]})")
        elif kind == "prose-host":
            print(f"{slug}: WARNING host-in-prose: {what[0]} ({what[1]}) - {what[2]}")
        elif kind == "row-host":
            print(f"{slug}: host-in-ledger-row: {what[0]} ({what[1]}) - {what[2]}")
        elif kind == "excluded":
            e = what[1]
            print(f"{slug}: EXCLUDED {what[0]} - {e.get('reason')} ({e.get('source')})")
        elif kind == "wildcard-row":
            where = f" ({what[1]})" if what[1] else ""
            print(f"{slug}: NOTE wildcard-row: {what[0]} - the scope's own wildcard row, listed character for "
                  f"character in the published scope{where} (information, not a failure)")
        elif kind == "scope-conditional":
            print(f"{slug}: in scope on a condition: {what[0]} - {what[1] or 'the record names no condition'}"
                  f" ({what[2] or 'no source recorded'})")
        elif kind == "scope-contradiction":
            print(f"{slug}: FAIL scope-contradiction: {what} - named on both an in-scope and an out-of-scope row; "
                  f"treat as out of scope until the programme resolves it, and record that reading with its date "
                  f"and source line")
        else:
            print(f"{slug}: {kind}: {what}")


def uncovered_reason(repo, slug):
    """Why a programme has no scope object to judge it with, named.

    "Not judged" used to cover four different records: a programme with no scope page at all, a
    page the builder refused because a required field is not on it, a page that parses but whose
    object was never written, and a programme with an object but no ledger. They need different
    work, so the gate names which one it saw. This changes no verdict: a programme is still judged
    only when its object exists.
    """
    prog = os.path.join(repo, "programmes", slug)
    scope = load(os.path.join(prog, "scope.json"))
    ledger = drop_echoed_tier(load(os.path.join(prog, "LEDGER.json")))
    if scope and not ledger:
        # A ledger is generated from STATE.md (`scripts/zt_gate.py`: it walks programmes/ and takes
        # only folders holding a STATE.md). A folder the generator refuses to treat as a programme
        # cannot be failed for having no ledger, so it gets its own name: "no programme record yet".
        # That is still not a pass - it is counted in the closing line as an open gap - and it is
        # not a green either: on 2026-12-09 the five folders it covered (iciparisxl, intigriti,
        # marionnaud, perlego, theperfumeshop) had recon and attempts material and no record.
        if not os.path.isfile(os.path.join(prog, "STATE.md")):
            return "no-record", []
        return "no-ledger", []
    if scope:
        return "object", []
    path, _note = S.find_scope_file(prog)
    if not path:
        return "no-page", []
    try:
        text = open(path, encoding="utf-8").read()
    except OSError:
        return "unreadable", []
    try:
        _obj, missing = S.parse(text, slug)
    except Exception:  # a page the parser cannot read is a refused page, not a silent pass
        return "unreadable", []
    if missing:
        return "refused", [field for field, _why in missing]
    return "parses", []


def dispositions(repo):
    """{slug: row} from `_shared/NOT-WORKABLE.md`: why a programme cannot be worked, and what lifts it.

    The gate used to name these programmes in a closing line and nothing else, so a reader saw a list of names
    and a red exit code and had no way to tell a target nobody had read yet from one that had been read and
    written off. Each row carries what is missing, why (with the file it was read from), what lifts it, who owns
    that, and the date it was recorded. A programme named by this gate and absent from the table is still a red,
    because the table is the record and an unrecorded gap is the thing this closes.
    """
    path = os.path.join(repo, "_shared", "NOT-WORKABLE.md")
    rows = {}
    if not os.path.isfile(path):
        return rows
    for line in open(path, encoding="utf-8", errors="replace"):
        if not line.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 6 or not cells[0].strip("` ") or set(cells[0]) <= set("-: "):
            continue
        slug = cells[0].strip("` ").lower()
        if slug in ("programme", "slug"):
            continue
        rows[slug] = {"missing": cells[1], "why": cells[2], "lifts": cells[3], "owner": cells[4],
                      "recorded": cells[5]}
    return rows


def _fixture(root, slug, scope=None, ledger=None, row=None):
    prog = os.path.join(root, "programmes", slug)
    os.makedirs(prog, exist_ok=True)
    os.makedirs(os.path.join(root, "_shared"), exist_ok=True)
    with open(os.path.join(prog, "README.md"), "w", encoding="utf-8") as fh:
        fh.write("# %s\n\nnothing here yet\n" % slug)
    if scope is not None:
        with open(os.path.join(prog, "scope.json"), "w", encoding="utf-8") as fh:
            json.dump(scope, fh)
    if ledger is not None:
        with open(os.path.join(prog, "LEDGER.json"), "w", encoding="utf-8") as fh:
            json.dump(ledger, fh)
    if row is not None:
        path = os.path.join(root, "_shared", "NOT-WORKABLE.md")
        head = ("# Not workable\n\n| programme | what is missing | why | what lifts it | owner | recorded |\n"
                "| --- | --- | --- | --- | --- | --- |\n")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(head + row + "\n")


def prove():
    """The cases this gate must refuse, and the ones it must not. Returns the exit code."""
    bad = []

    def run(root):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = main(["--repo", root])
        return rc, buf.getvalue()

    with tempfile.TemporaryDirectory() as d:
        _fixture(d, "demo")
        rc, out = run(d)
        if rc != 6:
            bad.append("a programme with no scope page and no row recording why did not stay red")
        elif "demo: cannot be worked" not in out or "no row in _shared/NOT-WORKABLE.md" not in out:
            bad.append("the refusal did not name the programme and the missing row")

    with tempfile.TemporaryDirectory() as d:
        _fixture(d, "demo", row="| demo | no scope object | the page was read on 2026-12-10 | write scope.json | scope lane | 2026-12-12 |")
        rc, out = run(d)
        if rc != 0:
            bad.append("a programme whose gap is recorded still exited red")
        elif "demo: cannot be worked - no scope object" not in out or "Lifts when write scope.json" not in out:
            bad.append("the recorded row was not printed with what is missing and what lifts it")

    with tempfile.TemporaryDirectory() as d:
        _fixture(d, "demo", row="| ghost | no scope object | nothing | write scope.json | scope lane | 2026-12-12 |")
        rc, out = run(d)
        if rc != 6 or "row names no programme folder" not in out:
            bad.append("a row naming a programme that has no folder was accepted")

    with tempfile.TemporaryDirectory() as d:
        _fixture(d, "demo", scope={"host_coverage": "none", "in_scope_hosts": []},
                 ledger={"assets": [{"name": "api.demo.io"}]})
        rc, out = run(d)
        if rc != 0:
            bad.append("a not-measured host axis (exit 6 from one programme) made the whole tree red")
        elif "not measured, named: demo" not in out:
            bad.append("the not-measured programme was not named on its own line")

    # A host allowed only on a stated condition, and the control that proves the case is real: the same host with no
    # conditional entry must fail. Both ways, because a case that passes with the rule removed proves nothing.
    with tempfile.TemporaryDirectory() as d:
        _fixture(d, "demo", scope={"host_coverage": "named list", "in_scope_hosts": [],
                                   "in_scope_conditional": [{"host": "svc.demo.io",
                                                              "condition": "only a service we created",
                                                              "source": "demo page, read 2026-12-16"}]},
                 ledger={"assets": [{"name": "svc.demo.io"}]})
        rc, out = run(d)
        if rc != 0:
            bad.append("a host the record allows on a stated condition was refused")
        elif "in scope on a condition: svc.demo.io - only a service we created" not in out:
            bad.append("the conditional authorisation was not printed with its condition")

    with tempfile.TemporaryDirectory() as d:
        _fixture(d, "demo", scope={"host_coverage": "named list", "in_scope_hosts": []},
                 ledger={"assets": [{"name": "svc.demo.io"}]})
        rc, out = run(d)
        if rc == 0:
            bad.append("the control failed: a host with no in-scope row and no condition was accepted")
    if bad:
        print("scope-gate/1  PROVE DEFECTS (%d)" % len(bad))
        for b in bad:
            print("  " + b)
        return 1
    print("scope-gate/1  PROVE CLEAN  six seeded cases: a gap with no recorded row stays red and names the "
          "missing row, a recorded gap exits 0 and prints what is missing and what lifts it, a row naming no "
          "folder is refused, a not-measured host axis does not red the tree, a host the record allows on a stated "
          "condition passes and prints the condition, and the same host with no condition and no in-scope row is "
          "refused")
    return 0


def main(argv):
    ap = argparse.ArgumentParser(prog="scope-gate")
    ap.add_argument("--repo", required=True)
    ap.add_argument("--slug")
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--prove", action="store_true", help="run the seeded cases before the tree")
    a = ap.parse_args(argv)

    if a.prove:
        return prove()

    root = os.path.join(a.repo, "programmes")
    if a.slug:
        rc, problems = check_programme(a.repo, a.slug, a.verbose)
        report(a.slug, problems)
        return rc

    slugs = sorted(d for d in os.listdir(root)
                   if os.path.isdir(os.path.join(root, d)) and not d.startswith("_"))
    # A programme can be excluded from the hunting set by its own folder: `EXCLUDED.md`, carrying the reason and the
    # date it was excluded (litellm, 2026-12-09). It is named on the line below on every run rather than dropped out of
    # the glob, because a bucket that can go quiet is a bucket that will be used to go quiet (owner's rule, 2026-12-09).
    excluded = [d for d in slugs if os.path.exists(os.path.join(root, d, "EXCLUDED.md"))]
    slugs = [d for d in slugs if d not in excluded]
    worst, judged, cannot, unmeasured, judged_slugs = 0, 0, [], [], []
    stops = []
    buckets = {"no-page": [], "refused": [], "parses": [], "no-ledger": [], "no-record": [],
               "unreadable": [], "object": []}
    for slug in slugs:
        rc, problems = check_programme(a.repo, slug, a.verbose)
        if rc in (0, 2):
            judged += 1
            judged_slugs.append(slug)
        elif rc == 4:
            cannot.append(slug)
        elif rc == 6:
            unmeasured.append(slug)
        else:
            kind, fields = uncovered_reason(a.repo, slug)
            buckets[kind].append((slug, fields))
        report(slug, problems)
        if any(k in ("asset-not-in-scope", "scope-contradiction") for k, _ in problems):
            stops.append(slug)
        # Exit 6 from a single programme is "not measured" - the page states its assets as a class and names no
        # host - and this gate's own words call it neither a pass nor a failure. Promoting it here made the whole
        # estate red on a line that says it is not a verdict (2026-12-12).
        worst = max(worst, rc if rc not in (3, 6) else 0)

    if excluded:
        print("excluded from the hunting set, named and not counted: " + ", ".join(excluded)
              + " (each carries EXCLUDED.md in its folder with the reason and the date it was excluded)")
    no_page = [s for s, _f in buckets["no-page"]]
    refused = buckets["refused"]
    parses = [s for s, _f in buckets["parses"]]
    no_ledger = [s for s, _f in buckets["no-ledger"]]
    no_record = [s for s, _f in buckets["no-record"]]
    unreadable = [s for s, _f in buckets["unreadable"]]
    unjudged = ([(s_, "no scope page at all") for s_ in no_page]
                + [(s_, "page refused for a named field: " + (", ".join(f or ["unnamed"]))) for s_, f in refused]
                + [(s_, "page parses but no object built") for s_ in parses]
                + [(s_, "scope object but no ledger") for s_ in no_ledger]
                + [(s_, "no programme record yet (no STATE.md, so no ledger is generated)") for s_ in no_record]
                + [(s_, "page unreadable") for s_ in unreadable])
    disp = dispositions(a.repo)
    recorded = [s_ for s_, _w in unjudged if s_.lower() in disp]
    unrecorded = [(s_, w) for s_, w in unjudged if s_.lower() not in disp]
    folders = {s_.lower() for s_ in slugs}
    no_folder = sorted(r for r in disp if r not in folders)
    stale = sorted(r for r in disp if r in {x.lower() for x in judged_slugs})
    for slug in recorded:
        row = disp[slug.lower()]
        print(f"{slug}: cannot be worked - {row['missing']}. {row['why']} Lifts when {row['lifts']} "
              f"({row['owner']}, recorded {row['recorded']})")
    for slug, what in unrecorded:
        print(f"{slug}: cannot be worked - {what}, and no row in _shared/NOT-WORKABLE.md records it")
    if no_folder:
        print("row names no programme folder, so the record cannot be true: " + ", ".join(no_folder))
    if stale:
        print("row is no longer true and can go, the programme is judged by this gate now: " + ", ".join(stale))
    if unrecorded or no_folder or stale:
        worst = max(worst, 6)
    counted = (judged + len(no_page) + len(refused) + len(parses) + len(no_ledger) + len(no_record)
               + len(unreadable) + len(cannot))
    if stops:
        # Advisory for a push and blocking for an attempt: a red a lane can scroll past is a red we learn to
        # ignore, so the stop is printed next to the failures rather than left to the reader (ruling by main,
        # 2026-12-09).
        print(f"scope-gate/1  STOP  hunting is blocked on {len(stops)} programme(s): {', '.join(stops)} - "
              f"this gate is advisory for a push and blocking for an attempt, so no attempt runs on an affected "
              f"programme until its red is closed by recording the reading, or by removing or citing the asset row")

    print(f"\n{len(slugs)} programme(s): {judged} judged + {len(no_page)} no scope page + "
          f"{len(refused)} page refused for a named field + {len(parses)} page parses but no object built + "
          f"{len(no_ledger)} object but no ledger + {len(no_record)} no programme record yet + "
          f"{len(unreadable)} page unreadable + {len(cannot)} cannot judge = {counted} of {len(slugs)}")
    print(f"cannot be worked: {len(recorded)} recorded in _shared/NOT-WORKABLE.md with what lifts it + "
          f"{len(unrecorded)} with no row recording why")
    # The three shapes an authorisation reference may take, counted separately, with the third group named. A page
    # whose binding rules are not published is recorded as exactly that, is not counted as verified, and stays
    # visible on this line every run until someone publishes it (owner's decision, 2026-12-09).
    # Four shapes, each counted apart and the two unpublished ones named. The owner's rule, 2026-12-09:
    # `not-stated` and `not published` never count as verified, always appear by name here, and never disappear
    # from this line until someone publishes the missing fact. A bucket that can go quiet is a bucket that will
    # be used to go quiet.
    kinds = {"published": [], "address": [], "not-stated": [], "not published": []}
    for slug in slugs:
        try:
            path, _note = S.find_scope_file(os.path.join(root, slug))
            if not path:
                continue
            obj, _missing = S.parse(open(path, encoding="utf-8", errors="replace").read(), slug)
        except Exception:
            continue
        if not isinstance(obj, dict):
            continue
        kind = obj.get("authorisation_reference_kind")
        if kind in kinds:
            kinds[kind].append(slug)
    print("authorisation_reference: %d published, %d address-only, %d not-stated%s, %d not published%s"
          % (len(kinds["published"]), len(kinds["address"]), len(kinds["not-stated"]),
             "" if not kinds["not-stated"] else " (" + ", ".join(kinds["not-stated"]) + ")",
             len(kinds["not published"]),
             "" if not kinds["not published"] else " (" + ", ".join(kinds["not published"]) + ")"))
    if no_page:
        print("no scope page: " + ", ".join(no_page))
    if refused:
        print("page refused for a named field: "
              + ", ".join(f"{s} ({', '.join(f) or 'unnamed'})" for s, f in refused))
    if parses:
        print("page parses but no object built: " + ", ".join(parses))
    if no_ledger:
        print("object but no ledger: " + ", ".join(no_ledger))
    if no_record:
        print("no programme record yet (no STATE.md, so no ledger is generated; an open gap, not a pass): "
              + ", ".join(no_record))
    if unreadable:
        print("page unreadable: " + ", ".join(unreadable))
    if cannot:
        print("cannot judge: " + ", ".join(cannot))
    if unmeasured:
        print("not measured, named: " + ", ".join(unmeasured)
              + " - the scope page states its assets as a class and names no host, so the host axis is not "
                "measured here; this is neither a pass nor a failure and it is printed on every run")
    return worst


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

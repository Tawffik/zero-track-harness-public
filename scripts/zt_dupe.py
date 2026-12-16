#!/usr/bin/env python3
"""
The duplicate guard, built to fail closed.

A candidate is a folder: programmes/<slug>/findings/<name>/ with a CANDIDATE.md row.
Before that candidate can become a report it is checked against three histories:

  1. this programme's own claims        programmes/<slug>/CLAIMS.md
  2. every other programme's record     programmes/*/CLAIMS.md and */findings/*/CANDIDATE.md
  3. what has already been submitted    submissions/_SUBMITTED.md

Verdicts:
  DUPLICATE        a matching row exists - blocked, no override opens it
  UNKNOWN-CLOSED   the check could not be made (no candidate row, no submitted
                   history) - blocked until a person overrides it in writing
  CLEAR            the check was made and found nothing

"Could not tell" is never "probably fine": a missing submissions file means
nobody can say what was submitted, so nothing new goes out until it is written down.

Usage:
  python3 zt_dupe.py --repo . --slug vercel
  python3 zt_dupe.py --repo . --slug vercel --write
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

STOP = set("""a an the and or of to in on for with by is are was were be been this that these those
from at as it its into over under not no only than then so such can may will would could should
user users api endpoint request response server data value object check checks access
they them their there here when which what who whom whose while where why how each every both
same other another such more most some any all also just even still yet then once again
created create returns return returned customer customers request requests sent send sends
takes take taken given gives give used using allows allow makes make made""".split())


def tokens(text):
    return {w for w in re.findall(r"[a-z0-9][a-z0-9._-]{2,}", (text or "").lower()) if w not in STOP}


SEP = re.compile(r"^:?-{2,}:?$")
HEADER = {"claim-id", "id", "candidate", "row", "#", "claim", "cell", "programme", "asset"}


def rows_from(path):
    """Pipe rows, bare or markdown-table. Header and separator rows are structure."""
    out = []
    if not os.path.isfile(path):
        return out
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or line.startswith(">"):
                continue
            if line.startswith("|"):
                cells = [c.strip() for c in line.strip("|").split("|")]
                if cells and all(SEP.match(c) or not c for c in cells):
                    continue
                if cells and cells[0].strip("*` ").lower() in HEADER:
                    continue
                if len(cells) >= 4:
                    out.append(cells)
                continue
            if "|" not in line:
                continue
            parts = [p.strip() for p in line.split("|")]
            if len(parts) >= 4:
                out.append(parts)
    return out


MULTI = {"co.uk", "org.uk", "ac.uk", "gov.uk", "com.au", "net.au", "org.au", "co.jp",
         "co.nz", "com.br", "co.in", "com.tr", "com.eg", "co.za", "com.cn"}


def host(asset):
    a = (asset or "").strip().lower()
    a = re.sub(r"^https?://", "", a)
    return a.split("/")[0]


def site(asset):
    """The registrable domain. registry.gitlab.com and gitlab.com are the same site;
    a guard that keys on the host string cannot see a candidate that names a subdomain
    of a host we already hold."""
    h = host(asset)
    parts = [p for p in h.split(".") if p]
    if len(parts) >= 3 and ".".join(parts[-2:]) in MULTI:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:]) if len(parts) >= 2 else h


def token_df(rows):
    """How many record rows on the same site carry each token, and how many rows that site has.

    A token carried by most of a host's rows is not evidence: on a programme with seven
    findings on one host, words like returns, customer and same appear in five of them, and a
    two-token overlap on words like that calls every new finding a duplicate of every old one.
    """
    df, n = {}, {}
    for h in rows:
        s = site(h.get("asset"))
        if not s:
            continue
        n[s] = n.get(s, 0) + 1
        for tok in tokens(h.get("what")):
            df[(s, tok)] = df.get((s, tok), 0) + 1
    return df, n


def discriminating(tok, s, df, n):
    if df is None:
        return True
    c = df.get((s, tok), 0)
    return c <= 2 or c <= 0.4 * n.get(s, 1)


def similar(cand, other, amap=None, df=None, n=None):
    ca, oa = site(cand.get("asset")), site(other.get("asset"))
    if not ca or not oa:
        return False, ""
    if ca != oa and not aliases_match(cand, other.get("asset"), amap):
        return False, ""
    shared = tokens(cand.get("what")) & tokens(other.get("what"))
    if df is not None:
        shared = {t for t in shared if discriminating(t, ca, df, n or {})}
    same_class = (cand.get("class") or "").strip().lower() == (other.get("class") or "").strip().lower()
    if len(shared) >= 2 or (same_class and shared):
        return True, f"same asset {ca}, same class {cand.get('class')}, shared: {', '.join(sorted(shared))[:120]}"
    return False, ""


GENERIC = {"marketplace", "plugin", "theme", "store", "shop", "app", "suite", "addon", "add-on"}


TERMINAL_DUPE = re.compile(r"verdict\W{0,40}\b(duplicate|dead|refuse|refused|closed|not a candidate)\b", re.I)


def dupecheck_verdict(folder):
    """The terminal verdict a candidate's own DUPECHECK.md records, or ''.

    A folder with no CANDIDATE.md used to read UNKNOWN-CLOSED - "nobody can say what this candidate
    claims" - even when its DUPECHECK.md recorded a duplicate verdict with its grounds. That is not an
    unknown; it is a candidate that is closed, and demanding a CANDIDATE.md row for it asks a lane to
    write a claim for something it has already killed.
    """
    p = os.path.join(folder, "DUPECHECK.md")
    try:
        text = open(p, encoding="utf-8").read()
    except OSError:
        return ""
    if not TERMINAL_DUPE.search(text):
        return ""
    line = next((l.strip() for l in text.splitlines() if TERMINAL_DUPE.search(l)), "")
    return line[:200]


def filed_state(folder, repo):
    """Is this candidate already filed? A filed candidate is not a report waiting to be written."""
    qpath = os.path.join(repo, "submissions", "_QUEUE.md")
    name = os.path.basename(os.path.normpath(folder))
    try:
        text = open(qpath, encoding="utf-8").read()
    except OSError:
        text = ""
    # The queue row is authoritative when there is one: a candidate that was filed and then re-opened
    # has a row again, and its state is what says whether it is pending. SUBMITTED.md is only the
    # fallback for a folder with no row at all, because it cannot be un-said when the work comes back.
    for line in text.splitlines():
        if not line.startswith("|") or name not in line:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        state = next((c for c in cells if re.match(r"^(submitted|filed|ready|queued|gated|draft|closed)\b",
                                                  c, re.I)), "")
        if state:
            word = state.split()[0].lower()
            if word in ("submitted", "filed"):
                return True, f"_QUEUE.md row {cells[0]} reads `{word}`"
            return False, ""
    if os.path.isfile(os.path.join(folder, "SUBMITTED.md")):
        return True, "SUBMITTED.md sits in the candidate folder and no queue row contradicts it"
    return False, ""


def parse_aliases(prog_folder):
    """ALIASES.md declares, by hand, the names a programme's assets answer to.

    Rows: alias | host|product | note
    A host alias must be a host the vendor owns; a product alias must be the vendor's
    own product name and longer than one generic word, or it aliases half a marketplace.
    """
    path = os.path.join(prog_folder, "ALIASES.md")
    out = {}
    if not os.path.isfile(path):
        return None, path
    with open(path, encoding="utf-8", errors="replace") as fh:
        raw = [ln.strip() for ln in fh]
    for line in raw:
        if not line or line.startswith("#") or line.startswith(">"):
            continue
        cells = [c.strip() for c in (line.strip("|").split("|") if line.startswith("|") else line.split("|"))]
        if len(cells) < 3 or SEP.match(cells[0] or "") or cells[0].strip("*` ").lower() in HEADER:
            continue
        r = cells
        alias = r[0].strip()
        kind = r[1].strip().lower()
        canonical = r[2].strip() if len(r) > 2 and r[2].strip() else None
        if kind not in ("host", "product") or not canonical:
            continue
        if kind == "product":
            if len(alias) < 6 or alias.strip().lower() in GENERIC or len(alias.split()) < 2:
                continue
        out.setdefault(canonical.lower(), []).append((kind, alias.lower()))
    return out, path


def aliases_match(cand, row_asset, amap):
    """True when the candidate names the same thing under the vendor's own name."""
    if not amap:
        return False
    for kind, alias in amap.get((row_asset or "").strip().lower(), []):
        if kind == "host" and site(alias) == site(cand.get("asset")):
            return True
        if kind == "product" and alias in (cand.get("what") or "").lower():
            return True
    return False


def candidate_row(folder):
    for name in ("CANDIDATE.md", "candidate.md"):
        p = os.path.join(folder, name)
        if os.path.isfile(p):
            rows = rows_from(p)
            if rows:
                r = rows[0]
                return {"id": r[0], "asset": r[1], "class": r[2], "what": r[3],
                        "evidence": r[4] if len(r) > 4 else "", "lane": r[5] if len(r) > 5 else ""}
    return None


CLOSED_WORDS = ("closed", "dead", "not-a-candidate", "not submittable", "out of scope",
                "informational", "withdrawn", "decided not to submit", "no demonstrated consequence",
                "hardening note", "folded into", "not a separate candidate")
NOT_CLOSED = ("not submitted", "not yet submitted", "unsubmitted", "submission-ready", "draft")


def closure_state(folder, cand):
    """The closure a lane already wrote down, in whatever file it wrote it in.

    A gate that only reads the presence of NOT-A-CANDIDATE.md fails a lane that recorded the
    same decision in its README ("State: CLOSED, not submittable") or in its own row ("not a
    separate candidate"). The lane did the work; the gate could not read it, and the build went
    red until somebody wrote a second file saying the same thing. The explicit file stays the
    strongest signal, and it is now one of three.

    Returns (state, source, line) or (None, None, None). "NOT SUBMITTED" is not a closure and
    must never be read as one: an unfiled report is live work, not a closed folder.
    """
    marker = os.path.join(folder, "NOT-A-CANDIDATE.md")
    if os.path.isfile(marker):
        body = [l.strip() for l in open(marker, encoding="utf-8", errors="replace") if l.strip() and not l.strip().startswith("#")]
        return "closed", "NOT-A-CANDIDATE.md", (body[0] if body else "no reason written in NOT-A-CANDIDATE.md")
    if cand:
        what = (cand.get("what") or "").lower()
        for w in ("not a separate candidate", "folded into"):
            if w in what:
                return "folded", "its own CANDIDATE.md row", (cand.get("what") or "")[:200]
    for name in ("README.md", "STATUS.md", "README", "STATE.md"):
        f = os.path.join(folder, name)
        if not os.path.isfile(f):
            continue
        for line in open(f, encoding="utf-8", errors="replace"):
            low = line.lower()
            if "status" not in low and "state" not in low:
                continue
            if any(n in low for n in NOT_CLOSED):
                continue
            if any(w in low for w in CLOSED_WORDS):
                return "closed", name, line.strip()[:200]
    return None, None, None


def override(folder):
    p = os.path.join(folder, "OVERRIDE.md")
    if not os.path.isfile(p):
        return None
    fields = {}
    with open(p, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = re.match(r"\s*[-*]?\s*(person|reason|date)\s*:\s*(.+)$", line, re.I)
            if m:
                fields[m.group(1).lower()] = m.group(2).strip()
    person, reason = fields.get("person", ""), fields.get("reason", "")
    if not person or not reason or person.lower() in {"agent", "lane", "harness", "instinct", "bot", "-"}:
        return None
    return {"person": person, "reason": reason, "date": fields.get("date", "")}


def collect_history(repo):
    hist = []
    for path in sorted(glob.glob(os.path.join(repo, "programmes", "**", "CLAIMS.md"), recursive=True)):
        prog = os.path.basename(os.path.dirname(path))
        for r in rows_from(path):
            # A claims row is a belief with a falsifier. A file called CLAIMS.md can also
            # hold a lane-ownership table (Lane | Agent | Owns | Claimed); those rows are
            # not claims and must not become duplicate history.
            if len(r) < 6 or not (r[4] or "").strip():
                continue
            cell = r[1] if len(r) > 1 else ""
            bits = cell.split("·")
            m = re.search(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+\.[a-z]{2,}", " ".join(r).lower())
            hist.append({"asset": (m.group(0) if m else (bits[0].strip() or prog)), "class": bits[-1].strip(),
                         "what": r[2] if len(r) > 2 else "", "source": f"{prog}/CLAIMS.md {r[0]}", "path": path})
    for path in sorted(glob.glob(os.path.join(repo, "programmes", "*", "findings", "*", "CANDIDATE.md"))):
        prog = os.path.basename(path.split(os.sep + "findings" + os.sep)[0])
        rows = rows_from(path)
        if rows:
            r = rows[0]
            hist.append({"asset": r[1] if len(r) > 1 else "", "class": r[2] if len(r) > 2 else "",
                         "what": r[3] if len(r) > 3 else "", "source": f"{prog}/findings {r[0]}", "path": path,
                         "is_candidate": True})
    return hist


def submitted(repo):
    for name in ("_SUBMITTED.md", "SUBMITTED.md"):
        p = os.path.join(repo, "submissions", name)
        if os.path.isfile(p):
            return True, [{"asset": r[1] if len(r) > 1 else "", "class": r[2] if len(r) > 2 else "",
                           "what": r[3] if len(r) > 3 else "", "source": f"submissions/{name} {r[0]}", "path": p,
                           "file": r[5] if len(r) > 5 else "", "row": r[0]}
                          for r in rows_from(p)]
    return False, []


def outcome_closures(repo):
    """The closure rows each programme already has: {slug: [(row_id, verdict)]}, read from the outcomes register.

    `submissions/OUTCOMES.md` is the register of what a platform answered and how it ended. Until 2026-12-09 the
    guard never read it: its history was `_SUBMITTED.md`, which records what was *sent* rather than how it closed,
    so a submission the programme had already answered was invisible to the check that exists to stop a repeat.
    That is how a finding closed as a duplicate came back as a new one: the record existed in one file and the
    check read another.
    """
    path = os.path.join(repo, "submissions", "OUTCOMES.md")
    out = {}
    if not os.path.isfile(path):
        return out
    for line in open(path, encoding="utf-8", errors="replace"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not cells or not re.match(r"^O-\d+$", cells[0]):
            continue
        prog = ""
        for cell in cells:
            if cell.startswith("programmes/"):
                prog = cell.split("/")[1]
                break
        if not prog:
            continue
        verdict = next((c for c in cells if re.search(
            r"duplicate|not applicable|rejected|out of scope|informative", c, re.I)), "")
        out.setdefault(prog, []).append((cells[0], verdict[:120]))
    return out


def closure_gap(folder, closures):
    """The closure rows this candidate's own DUPECHECK.md never names, or [] when it names one.

    A duplicate check that has no record of a closure is not a clear check: it is a check of the wrong file. The
    rule is one sentence per candidate - name the programme's closure row and say whether it bears - so a reader
    can see the record was read rather than trusting that it was.
    """
    if not closures:
        return []
    path = os.path.join(folder, "DUPECHECK.md")
    text = open(path, encoding="utf-8", errors="replace").read() if os.path.isfile(path) else ""
    named = [row for row, _ in closures if row in text]
    if named:
        return []
    return closures


def report_packs(repo, slug):
    """Report packs that carry a DUPECHECK.md: a candidate for this rule even though it is not under findings/.

    MM-5 lived at `programmes/mattermost/reports/finding-5-...` with a hand-written DUPECHECK.md and was never in
    the candidate set, so no duplicate step covered it at all.
    """
    base = os.path.join(repo, "programmes", slug, "reports")
    if not os.path.isdir(base):
        return []
    return [os.path.join(base, n) for n in sorted(os.listdir(base))
            if os.path.isfile(os.path.join(base, n, "DUPECHECK.md"))]


def check(repo, slug):
    findings = os.path.join(repo, "programmes", slug, "findings")
    results = []
    if not os.path.isdir(findings):
        return results
    have_sub, sub_hist = submitted(repo)
    hist = collect_history(repo)
    df, site_n = token_df(hist + sub_hist)
    amap, alias_path = parse_aliases(os.path.join(repo, "programmes", slug))
    if amap is None:
        if not QUIET:
            print(f"NO ALIASES       {slug}: no ALIASES.md, so a candidate written in the vendor's own "
                  f"words for one of this programme's assets cannot be matched - the folder is not "
                  f"declared as alias-free, it is undeclared")
        amap = {}
    closures = outcome_closures(repo).get(slug, [])
    if closures and not QUIET:
        print(f"CLOSURES         {slug}: {len(closures)} closure row(s) read from submissions/OUTCOMES.md "
              f"({', '.join(row for row, _ in closures)}); a candidate that names none of them reads UNKNOWN-CLOSED")
    for name in sorted(os.listdir(findings)):
        folder = os.path.join(findings, name)
        if not os.path.isdir(folder):
            continue
        cand = candidate_row(folder)
        cstate, csource, cline = closure_state(folder, cand)
        if cstate == "closed":
            results.append({"candidate": name, "verdict": "EXCLUDED (declared)", "why": f"closed in {csource}: {cline}",
                            "match": "", "override": None, "kind": "excluded", "blocked": False})
            continue
        # A candidate that has already been filed is not a report waiting to be written: the duplicate
        # question it raises was answered by filing it, and holding it BLOCKED tells a lane to stop work
        # that is over. The guard keeps its teeth for candidates that are still heading for a report.
        filed, filed_why = filed_state(folder, repo)
        if filed:
            results.append({"candidate": name, "verdict": "FILED", "why": filed_why,
                            "match": "", "override": None, "kind": "filed", "blocked": False})
            continue
        gap = closure_gap(folder, closures)
        if gap:
            results.append({"candidate": name, "verdict": "UNKNOWN-CLOSED",
                            "why": "the programme has closed submission(s) %s and this candidate's DUPECHECK.md "
                                   "never names them: a duplicate check with no record of a closure is not a "
                                   "clear check" % ", ".join(row for row, _ in gap),
                            "match": "", "override": None, "kind": "unknown", "blocked": True})
            continue
        verdict, why, match, kind = "UNKNOWN-CLOSED", "", "", "unknown"
        if cand is None:
            closed_why = dupecheck_verdict(folder)
            if closed_why:
                results.append({"candidate": name, "verdict": "CLOSED (dupecheck)", "why": closed_why,
                                "match": "", "override": None, "kind": "dupecheck", "blocked": False})
                continue
            why = "no CANDIDATE.md row: nobody can say what this candidate claims, so nobody can check it"
            kind = "no_candidate"
        else:
            mine = os.path.join(folder, "CANDIDATE.md")
            hits = []
            for h in hist + sub_hist:
                if h.get("path") and os.path.abspath(h["path"]) == os.path.abspath(mine):
                    continue
                ok, reason = similar(cand, h, amap, df, site_n)
                if ok:
                    hits.append((h["source"], reason))
            if hits and cstate == "folded":
                # The row says it is not a separate candidate and names what it folds into.
                # That is a closure written in the row itself, and the evidence for it stays in
                # the verdict rather than being thrown away with the block.
                verdict = "EXCLUDED (declared)"
                why = f"{csource} declares it folded, not separate: {cline}"
                kind = "excluded"
                match = "; ".join(f"{s} ({r})" for s, r in hits[:4])
            elif hits:
                # A row that points INTO this candidate's own folder is this finding's own
                # record, not a collision with somebody else's work. Blocking it would tell a
                # lane to stop working the finding we already wrote up, when the next step is
                # to file it. The test is the row's file path, not its wording, so a lane
                # cannot clear a real duplicate by naming its own folder in its evidence.
                mine_dir = os.path.dirname(os.path.abspath(mine))
                own = [s for s, _ in hits
                       if any(h.get("source") == s and h.get("file")
                              and os.path.dirname(os.path.abspath(os.path.join(repo, h["file"]))) == mine_dir
                              for h in sub_hist)]
                # Judged per hit, not across the set: one hit that points into this candidate's own
                # folder is this finding's own record and stops being a collision, and the remaining
                # hits decide. Judging the whole set meant a single own row plus any other match fell
                # through to DUPLICATE, so a submitted row stayed red on somebody else's wording.
                hits = [(s, r) for s, r in hits if s not in set(own)]
                if own and not hits:
                    verdict = "SELF-RECORDED"
                    why = (f"this candidate IS {', '.join(own)} - the row points at the report in this same "
                           f"folder, so there is nothing to re-write and nothing to block: the open work is filing")
                    kind = "self"
                else:
                    verdict, why = "DUPLICATE", "already in the record"
                    kind = "collision"
                    # A verdict no override can open must say what it matched, where that row
                    # lives and why it matched. The index lane lost real time to a failure that
                    # named nothing.
                    files = {h.get("source"): h.get("file") or "" for h in hist + sub_hist}
                    match = "; ".join(
                        f"{s} [{files.get(s) or 'no file cell'}] {r}" for s, r in hits[:4])
            elif any(site(h.get("asset")) == site(cand.get("asset")) and not h.get("is_candidate")
                     and ((h.get("class") or "").strip().lower() == (cand.get("class") or "").strip().lower()
                          or tokens(h.get("what")) & tokens(cand.get("what")))
                     for h in hist + sub_hist if h.get("asset")):
                verdict = "UNKNOWN-CLOSED"
                why = ("the same asset is already in the record but no row shares enough wording to call it a "
                       "duplicate or to clear it - a reworded restatement looks exactly like this, so the guard "
                       "will not clear it on its own")
                kind = "same_asset_no_overlap"
                match = "; ".join(f"{s} ({r})" for s, r in hits[:4])
            elif not have_sub:
                verdict = "UNKNOWN-CLOSED"
                why = ("blocked only because filing history is missing, not because of a collision: no "
                       "submissions/_SUBMITTED.md, so what has already been submitted is unknown and this cannot be cleared")
                kind = "no_history"
            else:
                verdict, why = "CLEAR", f"checked {len(hist)} record rows and {len(sub_hist)} submitted rows"
                kind = "clear"
        ov = override(folder)
        if verdict == "UNKNOWN-CLOSED" and ov:
            verdict = "CLEAR (overridden)"
            why += f" - overridden by {ov['person']} {ov['date']}: {ov['reason']}"
            kind = "overridden"
        results.append({"candidate": name, "verdict": verdict, "why": why, "match": match,
                        "override": ov, "kind": kind,
                        "blocked": verdict in ("DUPLICATE", "UNKNOWN-CLOSED")})
    # Report packs are in the candidate set for this one rule. A pack under `reports/` carries a DUPECHECK.md of
    # its own, and until 2026-12-09 nothing read it: the guard looked at `findings/` only, which is where a
    # candidate lives rather than where a finished pack does. The Mattermost PATCH finding sat there, hand-checked
    # against vendor commits, while the programme's own closure went unnamed.
    for folder in report_packs(repo, slug):
        name = os.path.join("reports", os.path.basename(folder))
        gap = closure_gap(folder, closures)
        if gap:
            results.append({"candidate": name, "verdict": "UNKNOWN-CLOSED",
                            "why": "the programme has closed submission(s) %s and this pack's DUPECHECK.md never "
                                   "names them: a duplicate check with no record of a closure is not a clear check"
                                   % ", ".join(row for row, _ in gap),
                            "match": "", "override": None, "kind": "unknown", "blocked": True})
    return results


BEGIN = "<!-- zt_dupe:begin - generated, this block is rewritten on every run -->"
END = "<!-- zt_dupe:end -->"
QUIET = False


def render(slug, results):
    """The guard's own block. It never writes outside BEGIN..END."""
    lines = [BEGIN, "",
             f"## Duplicate guard verdict - {slug}", "",
             "Generated by `zt_dupe.py`. A report cannot be written from a candidate that is not CLEAR.", "",
             "| Candidate | Verdict | Why | Matched |", "| --- | --- | --- | --- |"]
    for r in results:
        lines.append(f"| `{r['candidate']}` | **{r['verdict']}** | {r['why']} | {r['match'] or '-'} |")
    lines += ["", "CLEAR may be reported. UNKNOWN-CLOSED may not, unless a person has written an OVERRIDE.md",
              "with person, reason and date. DUPLICATE may never be reported.", "", END]
    return "\n".join(lines)


def write_check(path, slug, results):
    """Append the guard's block, replacing only its own previous block.

    A hand-written DUPECHECK is somebody's record of work the guard cannot redo.
    The guard adds its verdict; it does not overwrite theirs.
    """
    block = render(slug, results)
    if not os.path.isfile(path):
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("# DUPECHECK - " + slug + "\n\n" + block + "\n")
        return "created"
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if BEGIN in text and END in text:
        head = text[:text.index(BEGIN)]
        tail = text[text.index(END) + len(END):]
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(head.rstrip("\n") + "\n\n" + block + ("\n" + tail.lstrip("\n") if tail.strip() else "\n"))
        return "replaced own block"
    with open(path, "a", encoding="utf-8") as fh:
        fh.write("\n" + block + "\n")
    return "appended"


def main(argv):
    ap = argparse.ArgumentParser(prog="zt_dupe")
    ap.add_argument("--repo", required=True)
    ap.add_argument("--slug", required=True)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    global QUIET
    QUIET = bool(a.json)
    results = check(a.repo, a.slug)
    if a.write:
        folder = os.path.join(a.repo, "programmes", a.slug, "findings")
        for r in results:
            if r.get("kind") == "excluded":
                continue
            how = write_check(os.path.join(folder, r["candidate"], "DUPECHECK.md"), a.slug, [r])
            print(f"DUPECHECK.md {how}: {r['candidate']}")
    if a.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            print(f"{r['verdict']:<20} {r['candidate']}: {r['why']}" + (f" [{r['match']}]" if r["match"] else ""))
        if not results:
            print("no candidates under findings/: nothing to guard")
    return 1 if any(r["blocked"] for r in results) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))


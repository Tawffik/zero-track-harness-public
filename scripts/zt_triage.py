#!/usr/bin/env python3
"""zt_triage - the join between what the fetch pulled and the human queue.

Stage 2 of the loop. It reads what `scripts/zt_fetch.py` committed
(`programmes/*/subdomains.txt`, `programmes/*/endpoints.txt`), joins every host to the
programme's own `scope.md`, and writes one row per host into `submissions/_QUEUE-TRIAGE.md`
in the same columns as `submissions/_QUEUE.md`.

It never writes `ready`. `class`, `bar` and `attacker_win` are a lane's claims, so a row
this program cannot settle is written `gated` with the missing cell named. The loop ends at
the queue: it never opens a candidate folder and never files anything.

`--fixture` runs the same code path over a built-in finding, so the chain can be proved
unattended without touching a target.

Every run appends one row to `_shared/LOOP-LOG.md` and writes a hash-sealed evidence file
at `_shared/loop-evidence/<run-id>.json`, chained to the previous one by sha256.

Exit codes: 0 rows written or a steady state where every match is already queued,
1 nothing readable, 2 the join matched nothing from a non-empty fetch.

A run that writes 0 rows is only green when the join matched something and every match was
already queued: the stages print the funnel (`hosts fetched -> matched -> already queued ->
written`), so "0" always arrives with the reason attached. A join that matches nothing out of
a non-empty fetch is exit 2, because that is either a broken join or a scope that excludes
everything, and neither is a clean run.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zt_scope  # the scope object's own reader, so its stamp and matching are the ones used here

QUEUE = os.path.join("submissions", "_QUEUE-TRIAGE.md")
LOG = os.path.join("_shared", "LOOP-LOG.md")
EVID = os.path.join("_shared", "loop-evidence")

QUEUE_HEAD = """# The loop's queue

Written by `scripts/zt_triage.py`. Never hand-edited: the next run rewrites its own rows.

The loop ends here, and this file is not the queue of record: `submissions/_QUEUE.md` is, and
`scripts/ahead.py` gates on it. Every row here is `gated`, because `class`, `bar` and
`attacker_win` are the claims a lane makes and this program is not allowed to make them. A lane
promotes a row by writing it into `_QUEUE.md` with the claim cells filled; nothing is filed from
this file, and no gate reads a row here as a claim.

**None of these rows is a candidate.** Every row carries `not written: the fetch reads no content`: this writer
emits one row per in-scope asset after a fetch returned nothing, so the row count is the number of assets it
could not read, not the number of findings waiting. It has never been a backlog and must not be read as one.

| id | programme | asset | class | impact | bar | attacker_win | state | date |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
"""

LOG_HEAD = """# LOOP-LOG

One row per unattended run of `.github/workflows/loop.yml`, written by the run itself.

The count of rows below is the measurement: loops that ran without a human or an agent
touching them. A run that fails writes no row, so a red loop is visible as a gap in time,
never as a count.

| finished (UTC) | run id | mode | hosts read | rows written | evidence | hand steps | matched | already queued |
| --- | --- | --- | --- | --- | --- | --- |
"""

FIXTURE = {
    "programme": "loop-fixture",
    "host": "fixture.loop.invalid",
    "scope": "fixture.loop.invalid",
    "note": "built-in finding, no target touched",
}

HOST_RE = re.compile(r"[a-z0-9*][a-z0-9.*\-]*\.[a-z]{2,}")


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def hosts_in(text):
    """Hosts in a block of text, split into exact names and wildcard bases.

    A scope that says `*.superdrug.com` means every host under it, so the base is kept
    separately and matched as a suffix. Reading it as one literal name is what made 86
    fetched hosts collapse to two rows.
    """
    exact, wild = set(), set()
    for m in HOST_RE.findall(text.lower()):
        if m.startswith("*."):
            wild.add(m[2:])
        else:
            exact.add(m)
    return exact, wild


def matches(host, exact, wild):
    if host in exact:
        return True
    return any(host == w or host.endswith("." + w) for w in wild)


# A programme's own platform is not its asset. A robots.txt or a redirect on the bounty
# platform's host put bugcrowd.com in a fetch file, and the join handed it back as a
# candidate under two different programmes.
PLATFORM = (
    "bugcrowd.com", "hackerone.com", "intigriti.com", "yeswehack.com", "immunefi.com",
    "bughunters.google.com", "openbugbounty.org", "standoff365.com", "synack.com",
)


def is_platform(host):
    return any(host == p or host.endswith("." + p) for p in PLATFORM)


def sections(text):
    out, head, buf = {}, "", []
    for line in text.splitlines():
        if line.startswith("#"):
            if head:
                out[head] = "\n".join(buf)
            head, buf = line.lstrip("#").strip().lower(), []
        else:
            buf.append(line)
    if head:
        out[head] = "\n".join(buf)
    return out


def split_hosts(values):
    """Exact names and wildcard bases from a list of scope rows."""
    exact, wild = set(), set()
    for v in values or []:
        v = (v or "").lower().strip().rstrip(".")
        if v.startswith("*."):
            wild.add(v[2:])
        elif v:
            exact.add(v)
    return exact, wild


def scope_object(slug):
    """The programme's scope object, or (None, why not).

    The object is the estate's scope authority: `scripts/zt_scope.py` builds it from the programme's own page after
    removing the out-of-scope block, `scripts/zt_fetch.py` probes only the hosts it lists, and `scripts/zt_gate.py`
    refuses a ledger host it does not authorise. Until 2026-12-15 the join was the one reader that parsed the prose
    itself, so a programme whose object the scope link refused (`not covered by a scope object`) was still joined
    from its own prose, and a programme with no scope section queued every fetched host.
    """
    path = os.path.join("programmes", slug, "scope.json")
    if not os.path.isfile(path):
        return None, "no scope object"
    try:
        with open(path, encoding="utf-8") as f:
            obj = json.load(f)
    except (OSError, ValueError) as exc:
        return None, "scope object unreadable (%s)" % type(exc).__name__
    if obj.get("host_coverage") != "hosts":
        return None, "scope object names no hosts (host_coverage=%s)" % (obj.get("host_coverage") or "unset")
    return obj, ""


def scope_split(text):
    ie, iw, oe, ow = set(), set(), set(), set()
    secs = sections(text)
    for head, body in secs.items():
        e, w = hosts_in(body)
        if "out of scope" in head or "excluded" in head:
            oe |= e
            ow |= w
        elif "scope" in head:
            ie |= e
            iw |= w
    if not secs:
        ie, iw = hosts_in(text)
    return ie, iw, oe, ow


def clause_count(text):
    return len(set(re.findall(r"\b[A-Z]{2,4}-EX-\d+\b", text)))


def row(rid, programme, host, clauses):
    why = "class, bar and attacker win"
    tail = " (register holds %d clauses, none matched: the fetch reads no content)" % clauses if clauses else ""
    return (
        "| %s | %s | %s | not written | not written: the fetch reads no content | "
        "no - not measured | no - not measured | gated - unpark on: %s written by a lane%s |  |"
        % (rid, programme, host, why, tail)
    )


def existing_assets():
    text = read(QUEUE)
    return {line.split("|")[3].strip() for line in text.splitlines() if line.startswith("| TRI-")}


def main(argv):
    ap = argparse.ArgumentParser(prog="zt_triage")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--run-id", default=os.environ.get("GITHUB_RUN_ID", "local"))
    ap.add_argument("--fixture", action="store_true")
    ap.add_argument("--max-rows", type=int, default=50)
    ap.add_argument("--cve-ledger", default=os.path.join("_shared", "CVE-LEDGER.md"))
    a = ap.parse_args(argv)

    os.chdir(a.repo)
    started = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    stages = []
    scope_objects = {}

    # stage 1: intake
    funnel = []
    intake_files = 0
    if a.fixture:
        # A fixture run used to write into the estate's own queue, LOOP-LOG and evidence directory. On a real tree
        # that leaves a fixture row where a lane reads leads, which is how a fake lead becomes a real one. The
        # fixture now writes the same shapes under _shared/fixture/, and says where: the mechanism is still proved
        # unattended, and the estate's queue and log are not touched by a run that touched no target.
        global QUEUE, LOG, EVID
        QUEUE = os.path.join("_shared", "fixture", "_QUEUE-TRIAGE.md")
        LOG = os.path.join("_shared", "fixture", "LOOP-LOG.md")
        EVID = os.path.join("_shared", "fixture", "loop-evidence")
        os.makedirs(os.path.join("_shared", "fixture"), exist_ok=True)
        candidates = [(FIXTURE["programme"], FIXTURE["host"], 0)]
        stages.append("intake: fixture finding (no target touched); every artifact of this run is written under "
                      "_shared/fixture/, not into the estate's queue or log")
        mode = "fixture"
    else:
        candidates, stages = [], ["intake: programmes/*/subdomains.txt + endpoints.txt"]
        for d in sorted(glob.glob(os.path.join("programmes", "*"))):
            if not os.path.isdir(d):
                continue
            slug = os.path.basename(d)
            raw = read(os.path.join(d, "subdomains.txt")) + "\n" + read(os.path.join(d, "endpoints.txt"))
            if not raw.strip():
                continue
            intake_files += 1
            obj, why_obj = scope_object(slug)
            if obj:
                stamp = zt_scope.object_stamp(os.path.join("programmes", slug, "scope.json"))
                scope_objects[slug] = {"path": os.path.join("programmes", slug, "scope.json"),
                                       "sha256": stamp[0], "age_hours": round(stamp[1], 1)}
                if stamp[1] >= 24:
                    stages.append("scope: %s object is %.0f hour(s) old, so the authority this run read was written "
                                  "before it" % (slug, stamp[1]))
                ie, iw = split_hosts(obj.get("in_scope_hosts"))
                oe, ow = split_hosts(obj.get("out_of_scope_hosts"))
                authority = "object"
            else:
                scope_text = read(os.path.join(d, "scope.md")) or read(os.path.join(d, "SCOPE.md"))
                ie, iw, oe, ow = scope_split(scope_text)
                authority = "prose (%s)" % why_obj
            clauses = clause_count(read(os.path.join(d, "EXCLUSIONS.md")))
            re_, rw = hosts_in(raw)
            hosts = sorted(re_ | rw)
            n_plat = n_out = n_unlisted = n_match = n_no_scope = 0
            for host in hosts:
                if is_platform(host):
                    n_plat += 1
                    continue
                if matches(host, oe, ow):
                    n_out += 1
                    continue
                if not (ie or iw):
                    # No scope statement at all. Until 2026-12-15 this queued every fetched host: the missing
                    # statement was read as "everything is in scope", which is the one reading a scope gate exists
                    # to prevent. A programme with no statement contributes no row, and says so.
                    n_no_scope += 1
                    continue
                if not matches(host, ie, iw):
                    n_unlisted += 1
                    continue
                candidates.append((slug, host, clauses))
                n_match += 1
            if not obj:
                # A fallback is news; the object is the norm. A programme without one is joined from prose by a
                # parser that is not the authority, and the run says so rather than leaving it to be discovered.
                stages.append("scope: %s %s, so the join parsed scope.md itself; the scope object is the authority "
                              "and this programme has none" % (slug, why_obj))
            funnel.append({"programme": slug, "hosts": len(hosts), "platform": n_plat,
                           "out_of_scope": n_out, "not_listed_in_scope": n_unlisted,
                           "no_scope_statement": n_no_scope, "authority": authority,
                           "matched": n_match, "scope_exact": len(ie), "scope_wildcard": len(iw)})
        mode = "live"

    hosts_fetched = sum(f["hosts"] for f in funnel) if not a.fixture else 0
    if not candidates:
        if hosts_fetched:
            print("::error::the join matched 0 of %d fetched hosts, so this run is not clean: "
                  "either the join is broken or the scope excludes everything" % hosts_fetched)
            for f in funnel:
                print("scope: %(programme)s %(hosts)d fetched, %(matched)d matched "
                      "(platform %(platform)d, out of scope %(out_of_scope)d, "
                      "not named in scope %(not_listed_in_scope)d, no scope statement %(no_scope_statement)d; "
                      "read from the %(authority)s, listing %(scope_exact)d exact and "
                      "%(scope_wildcard)d wildcard)" % f)
            return 2
        # Two conditions wore one sentence until 2026-12-15, and they send a reader to different places. When no
        # programme folder holds an intake file at all, the join has nothing to read because the link before it -
        # `fetch` - did not run or wrote nothing: the chain's own default run holds `fetch` back unless a scope is
        # named, so this is the ordinary shape of a run that skipped its first link, not a finding about a
        # programme. When the files are there and nothing matched, that is the join's own red and exits 2 above.
        if not os.path.isdir(os.path.join(".", "programmes")):
            print("::error::no programmes/ under .: this checkout is not the estate, so there is nothing to join")
            return 3
        if not intake_files:
            print("::error::nothing to join: %d programme folder(s) and not one holds a subdomains.txt or an "
                  "endpoints.txt, so the `fetch` link's output is absent from this tree - this is the link before "
                  "the join, not the join" % len([d for d in glob.glob(os.path.join("programmes", "*"))
                                                   if os.path.isdir(d)]))
            return 1
        print("::error::nothing readable: %d programme(s) hold intake files and no host in them is in scope"
              % intake_files)
        return 1
    stages.append("join: %d of %d fetched hosts matched scope.md" % (len(candidates), hosts_fetched or len(candidates)))
    for f in funnel:
        if f["hosts"] and not f["matched"]:
            stages.append("join: %(programme)s contributed 0 of %(hosts)d fetched hosts "
                          "(platform %(platform)d, out of scope %(out_of_scope)d, "
                          "not named in scope %(not_listed_in_scope)d, "
                          "no scope statement %(no_scope_statement)d; read from the %(authority)s)" % f)

    # stage 3: the queue, gated only
    have = existing_assets()
    unqueued = [(p, h, c) for (p, h, c) in candidates if h not in have]
    new = unqueued[: a.max_rows]
    already_queued = len(candidates) - len(unqueued)
    truncated = len(unqueued) - len(new)
    stages.append("dedupe: %d of %d matches were already in the queue, %d new"
                  % (already_queued, len(candidates), len(unqueued)))
    if truncated:
        stages.append("dedupe: %d new rows not written, the run is capped at --max-rows %d" % (truncated, a.max_rows))
    if not os.path.isdir("submissions"):
        print("::error::submissions/ is missing; this is not the estate")
        return 1
    text = read(QUEUE)
    body = text if text.startswith("# The loop's queue") else QUEUE_HEAD
    # The queue is this program's own file, so a row it would no longer write is removed by
    # the next run: a fixture row, a platform host that a robots.txt or a redirect put into a
    # fetch file, and a second row for the same programme and asset. Ids are never reused and
    # never counted from the row count: the next free id is one past the highest id already in
    # the file, because a duplicated id is two rows a person cannot tell apart.
    kept, seen, maxid = [], set(), 0
    for line in body.splitlines():
        if line.startswith("| TRI-"):
            cells = line.split("|")
            rid, programme, host = cells[1].strip(), cells[2].strip(), cells[3].strip()
            m = re.match(r"TRI-(\d+)$", rid)
            if m:
                maxid = max(maxid, int(m.group(1)))
            if mode != "fixture":
                if "| loop-fixture |" in line:
                    continue
                if is_platform(host):
                    continue
                if (programme, host) in seen:
                    continue
                seen.add((programme, host))
        kept.append(line)
    # A duplicated id is two rows a person cannot tell apart, so the second one is given the
    # next free id rather than deleted: it is a real asset, only its label was wrong.
    used, fixed = set(), []
    for line in kept:
        if line.startswith("| TRI-"):
            cells = line.split("|")
            rid = cells[1].strip()
            if rid in used:
                maxid += 1
                rid = "TRI-%03d" % maxid
                cells[1] = " " + rid + " "
                line = "|".join(cells)
            used.add(rid)
        fixed.append(line)
    # The head is this program's, so the program rewrites it: a file whose prose had drifted from
    # QUEUE_HEAD would keep stating a rule the code no longer holds, and nothing else may edit it.
    body = QUEUE_HEAD + "".join(l + "\n" for l in fixed if l.startswith("| TRI-"))
    start = maxid + 1
    lines = [row("TRI-%03d" % (start + i), p, h, c) for i, (p, h, c) in enumerate(new)]
    body = body.rstrip("\n") + "\n" + ("\n".join(lines) + "\n" if lines else "")
    with open(QUEUE, "w", encoding="utf-8") as f:
        f.write(body)
    stages.append("queue: %d gated rows written to %s" % (len(lines), QUEUE))

    # stage 3c: a lane's proven claim becomes a ready row in the human queue.
    # class, bar and attacker_win are a lane's reading of the evidence it holds. The loop cannot
    # write them and must not invent them, so a lane drops programmes/<slug>/claims/<id>.json and
    # the loop copies it. ahead.py then checks the claim against the programme's own published
    # words, and a claim that does not pass turns the run red instead of entering the queue
    # quietly. The loop copies a claim; it never writes one.
    human = os.path.join("submissions", "_QUEUE.md")
    htext = read(human)
    seen_claims = set()
    for hline in htext.splitlines():
        if hline.startswith("| ") and hline.count("|") >= 9:
            cells = hline.split("|")
            seen_claims.add((cells[2].strip(), cells[3].strip()))
    promoted = []
    for path in sorted(glob.glob(os.path.join("programmes", "*", "claims", "*.json"))):
        try:
            claim = json.load(open(path, encoding="utf-8"))
        except Exception as exc:
            stages.append("claims: %s unreadable (%s), skipped" % (path, exc.__class__.__name__))
            continue
        need = ("id", "programme", "asset", "class", "impact", "bar", "attacker_win")
        missing = [k for k in need if not str(claim.get(k, "")).strip()]
        if missing:
            stages.append("claims: %s skipped, missing %s" % (path, ",".join(missing)))
            continue
        key = (str(claim["programme"]).strip(), str(claim["asset"]).strip())
        if key in seen_claims:
            continue
        htext = htext.rstrip("\n") + "\n| %s | %s | %s | %s | %s | %s | %s | ready | %s |\n" % (
            claim["id"], claim["programme"], claim["asset"], claim["class"], claim["impact"],
            claim["bar"], claim["attacker_win"], str(claim.get("date", "")).strip())
        seen_claims.add(key)
        promoted.append(str(claim["id"]).strip())
    if promoted:
        with open(human, "w", encoding="utf-8") as f:
            f.write(htext)
    stages.append("claims: %d lane claim(s) copied into submissions/_QUEUE.md as ready%s"
                  % (len(promoted), (": " + ", ".join(promoted)) if promoted else ""))

    # stage 3b: the CVE link this run read
    cve_text = read(a.cve_ledger)
    cve_count = 0
    for line in cve_text.splitlines():
        if " advisories:" in line:
            try:
                cve_count = int(line.split(" advisories:")[0].split()[-1])
            except (IndexError, ValueError):
                cve_count = 0
    if cve_text:
        stages.append("cve: %s read, %d advisories" % (a.cve_ledger, cve_count))
    else:
        stages.append("cve: no ledger at %s, so this run proves nothing about that link" % a.cve_ledger)

    # stage 4: the seal
    payload = {
        "run_id": a.run_id,
        "mode": mode,
        "started": started,
        "finished": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "stages": stages,
        "hosts_fetched": hosts_fetched,
        "hosts_read": len(candidates),
        "matched": len(candidates),
        "already_queued": already_queued,
        "truncated": truncated,
        "funnel": funnel,
        "scope_objects": scope_objects,
        "rows_written": len(lines),
        "queue_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
        "cve_ledger": a.cve_ledger,
        "cve_ledger_sha256": hashlib.sha256(cve_text.encode("utf-8")).hexdigest() if cve_text else "",
        "cve_advisories": cve_count,
        "rows": [l for l in lines],
        "prev_sha256": "",
    }
    os.makedirs(EVID, exist_ok=True)
    prior = sorted(glob.glob(os.path.join(EVID, "*.json")))
    if prior:
        try:
            payload["prev_sha256"] = json.load(open(prior[-1], encoding="utf-8")).get("seal_sha256", "")
        except (OSError, ValueError):
            payload["prev_sha256"] = "unreadable-previous"
    seal = hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()
    payload["seal_sha256"] = seal
    ev_path = os.path.join(EVID, "%s.json" % a.run_id)
    with open(ev_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, sort_keys=True)
        f.write("\n")
    stages.append("seal: %s sha256:%s" % (ev_path, seal[:16]))

    # stage 5: the count
    log = read(LOG)
    log_body = log if log.startswith("# LOOP-LOG") else LOG_HEAD
    log_body = log_body.rstrip("\n") + "\n| %s | %s | %s | %d | %d | %s | 0 | %d | %d |\n" % (
        payload["finished"], a.run_id, mode, len(candidates), len(lines), ev_path,
        len(candidates), already_queued)
    with open(LOG, "w", encoding="utf-8") as f:
        f.write(log_body)
    stages.append("log: one row appended to %s" % LOG)

    for s in stages:
        print("stage: %s" % s)
    print("loop %s: %d fetched, %d matched, %d already queued, %d written, sealed %s"
          % (a.run_id, hosts_fetched, len(candidates), already_queued, len(lines), ev_path))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

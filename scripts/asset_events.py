#!/usr/bin/env python3
"""asset_events.py - the only door a name walks through to become an asset.

Why this file exists. `scripts/zt_fetch.py` already collects names and already diffs them: its
files are append-only and sorted, so the git diff of a run is exactly what the run found, and
`_shared/FETCH-LOG.md` carries the count added per source per run. What it did not have is a
record that says which of those names became an asset, when it was first seen, and which stage it
entered. That is this file. It is not a second collector: the collector calls it, once per run.

The one rule, and it is the estate's own (`programmes/zoho/recon/HOSTS-2026-12-11.md`): a name is
not an asset. A name enters the asset record only when the programme's own scope object authorises
it. Everything else stays a name in a dated list, is never resolved against the target and never
enters a stage.

Two records, both beside the programme they describe:

  graph/<target>/admitted.jsonl  one row per event, admitted or suppressed, with the reason. This
                                 is what makes a re-run auditable rather than silent: a run that
                                 admits nothing still leaves the row that says why.
  graph/<target>/nodes.jsonl     one row per admitted asset. Current state, rewritten in sorted
                                 order, so a second sighting changes one line and nothing else.

The dedupe key is `sha256(direction|kind|subject|asset)`. It carries the programme and the root in
`subject`. It does not carry the vulnerability type, and it does not carry the scope row that
happened to authorise the name. Both omissions are deliberate, and each one is drawn from a way
this goes wrong:

  - Two programmes that both name the same host are two assets, not one. A key without the
    programme collapses them and silently deletes one programme's submission.
  - A scope row that moves from a wildcard to an exact row, or a vuln type that is re-classified,
    is not a new asset. A key carrying either manufactures a new asset on every edit.

`event_id` is derived from the same key, so the same finding twice is the same id twice.

Scope matching is `zt_scope.covered()`, the estate's single implementation of it, not a second one
written here. Resolution goes through a public resolver and never against the target
(`_shared/INSTALL-monitoring.md` section 1), and an out-of-scope name is not resolved at all: the
scope verdict comes first, so a name the programme does not cover costs nothing.

Usage:
  python3 scripts/asset_events.py --repo . --target mattermost --root mattermost.com \
      --names-file programmes/mattermost/subdomains.txt --run-id manual-2026-12-12 --write
  python3 scripts/asset_events.py ... --no-resolve --json     # record, admit nothing unverified

Exit codes: 0 ran; 2 usage or unreadable input; 3 nothing to do (no names file).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zt_scope as S  # noqa: E402  the one implementation of "does a scope row cover this host"

DOH = ("https://dns.google/resolve", "https://cloudflare-dns.com/dns-query")
UA = "bounty-recon/1.0 (researcher 0xtefasoliman; scope-read, passive CT and robots only)"

# The stage an asset of each kind enters. No new stage machine: the stage is derived from the kind
# (_knowledge/METHOD.md S2/S3/S4, and PLAN.md 5.5).
STAGE = {"host_new": "S2", "service_new": "S3", "endpoint_new": "S3",
         "tech_changed": "S3", "programme_new": None, "scope_changed": None, "programme_closed": None}
ASSET_TYPE = {"host_new": "host", "service_new": "port", "endpoint_new": "endpoint",
              "tech_changed": "tech", "programme_new": "wildcard", "scope_changed": "wildcard",
              "programme_closed": "wildcard"}


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def canon(value):
    """The normalisation used by the key and by the record, so they cannot disagree.

    A host is lowercased with the trailing dot stripped. An endpoint keeps its method, scheme,
    host and path with the query sorted, because `?a=1&b=2` and `?b=2&a=1` are one endpoint.
    """
    v = (value or "").strip().lower().rstrip(".")
    if "://" in v:
        u = urllib.parse.urlsplit(v)
        q = urllib.parse.urlencode(sorted(urllib.parse.parse_qsl(u.query)))
        v = "%s://%s%s%s" % (u.scheme, u.netloc.lower(), u.path or "/", ("?" + q) if q else "")
    return v


def dedupe_key(direction, kind, subject, asset):
    sub = "|".join("%s=%s" % (k, canon(subject[k])) for k in sorted(subject))
    return hashlib.sha256(("%s|%s|%s|%s" % (direction, kind, sub, canon(asset))).encode()).hexdigest()


def event_id(key):
    return "evt-" + key[:16]


def build_event(direction, kind, subject, asset, first_seen, observed_at, source, proof,
                scope, confidence, suppressed=None):
    """One event, in the shape PLAN.md 5.2 defines. Nothing is added to it: the dedupe key lives on
    the admitted row, not in the event."""
    return {
        "event_id": event_id(dedupe_key(direction, kind, subject, asset)),
        "direction": direction,
        "kind": kind,
        "subject": dict(subject),
        "asset": {"type": ASSET_TYPE.get(kind, "host"), "value": canon(asset)},
        "first_seen": first_seen,
        "observed_at": observed_at,
        "source": dict(source),
        "proof": dict(proof),
        "scope": dict(scope),
        "confidence": confidence,
        "stage_entered": None if suppressed else STAGE.get(kind),
        "suppressed": suppressed,
    }


def load_scope(repo, target):
    path = os.path.join(repo, "programmes", target, "scope.json")
    if not os.path.isfile(path):
        return None, "no scope object (run scripts/zt_scope.py --slug %s)" % target
    try:
        with open(path, encoding="utf-8") as fh:
            obj = json.load(fh)
    except (OSError, ValueError) as exc:
        return None, "scope object unreadable (%s)" % type(exc).__name__
    if obj.get("host_coverage") != "hosts":
        return None, "scope object names no hosts (host_coverage=%s)" % (obj.get("host_coverage") or "unset")
    return obj, ""


def scope_verdict(obj, host):
    """in | out | unknown, with the rule and the row that decided it."""
    if obj is None:
        return {"verdict": "unknown", "rule": "no usable scope object"}
    if not S.covered(host, obj):
        excluded = [o for o in obj.get("out_of_scope_hosts", []) if S.match(host, o)]
        if excluded:
            return {"verdict": "out", "rule": "out_of_scope row wins", "row": excluded[0]}
        return {"verdict": "out", "rule": "no in-scope row matches"}
    exact = [i for i in obj.get("in_scope_hosts", []) if S.match(host, i) and "*" not in i]
    if exact:
        return {"verdict": "in", "rule": "asset_identifier exact", "row": exact[0]}
    wild = [i for i in obj.get("in_scope_hosts", []) if S.match(host, i)]
    return {"verdict": "in", "rule": "wildcard root", "row": wild[0] if wild else ""}


def resolve_doh(host, timeout=8):
    """(True|False|None, addresses, cname) through a public resolver, never against the target."""
    for base in DOH:
        url = "%s?%s" % (base, urllib.parse.urlencode({"name": host, "type": "A"}))
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/dns-json"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                doc = json.loads(r.read().decode("utf-8", "replace"))
        except Exception:
            continue
        if doc.get("Status") not in (0, 3):
            continue
        answers = doc.get("Answer") or []
        addrs = [a.get("data") for a in answers if a.get("type") == 1]
        cname = next((a.get("data", "").rstrip(".") for a in answers if a.get("type") == 5), "")
        return (bool(addrs), addrs, cname)
    return (None, [], "")


def read_jsonl(path):
    out = []
    if not os.path.isfile(path):
        return out
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except ValueError:
                continue
    return out


def append_jsonl(path, row):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, sort_keys=True) + "\n")


def write_nodes(path, nodes):
    """Current state, sorted by asset_id, so a re-run that changes one asset changes one line."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        for n in sorted(nodes.values(), key=lambda x: x["asset_id"]):
            fh.write(json.dumps(n, sort_keys=True) + "\n")
    os.replace(tmp, path)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return "sha256:" + h.hexdigest()


def admit_run(repo, target, root, names, source_kind, run_id, resolver=None, max_resolve=200,
              path_hint="", write=True, cdn_suffixes=()):
    """Admit every name that earns it. Returns the counts, never raises on one bad name."""
    obj, why = load_scope(repo, target)
    gdir = os.path.join(repo, "graph", target)
    nodes_path = os.path.join(gdir, "nodes.jsonl")
    admitted_path = os.path.join(gdir, "admitted.jsonl")
    nodes = {n.get("key"): n for n in read_jsonl(nodes_path) if n.get("key")}
    seen_keys = {r.get("key") for r in read_jsonl(admitted_path) if r.get("key")}
    prev_hash = next((r.get("event", {}).get("proof", {}).get("hash")
                      for r in reversed(read_jsonl(admitted_path))), None)
    subject = {"slug": target, "root": root}
    hpath = path_hint if os.path.isabs(path_hint) else os.path.join(repo, path_hint)
    proof = {"hash": sha256_file(hpath) if path_hint and os.path.isfile(hpath) else "",
             "prev_hash": prev_hash}
    source = {"kind": source_kind, "path": path_hint or "", "ref": run_id}
    counts = {"names": 0, "admitted": 0, "refused_out_of_scope": 0, "refused_unknown_scope": 0,
              "suppressed_duplicate": 0, "suppressed_no_resolution": 0, "suppressed_cdn": 0,
              "unresolved_due_to_cap": 0, "resolved": 0}
    stamp = now()
    for name in sorted({canon(n) for n in names if canon(n)}):
        counts["names"] += 1
        key = dedupe_key("internal", "host_new", subject, name)
        if key in seen_keys:
            counts["suppressed_duplicate"] += 1
            continue
        sv = scope_verdict(obj, name)
        if sv["verdict"] == "unknown":
            counts["refused_unknown_scope"] += 1
            row = {"key": key, "verdict": "suppressed", "reason": "scope_unknown: " + why,
                   "event": build_event("internal", "host_new", subject, name, stamp, stamp, source,
                                        proof, sv, "inferred", "scope_unknown")}
            if write:
                append_jsonl(admitted_path, row)
            seen_keys.add(key)
            continue
        if sv["verdict"] == "out":
            counts["refused_out_of_scope"] += 1
            row = {"key": key, "verdict": "suppressed", "reason": "out_of_scope: " + sv.get("rule", ""),
                   "event": build_event("internal", "host_new", subject, name, stamp, stamp, source,
                                        proof, sv, "inferred", "out_of_scope")}
            if write:
                append_jsonl(admitted_path, row)
            seen_keys.add(key)
            continue
        resolves, addrs, cname = (None, [], "")
        if resolver is not None:
            if counts["resolved"] >= max_resolve:
                counts["unresolved_due_to_cap"] += 1
            else:
                resolves, addrs, cname = resolver(name)
                counts["resolved"] += 1
        if cname and any(cname == s or cname.endswith("." + s) for s in cdn_suffixes):
            counts["suppressed_cdn"] += 1
            row = {"key": key, "verdict": "suppressed", "reason": "cdn_shared: " + cname,
                   "event": build_event("internal", "host_new", subject, name, stamp, stamp, source,
                                        proof, sv, "observed", "cdn_shared")}
            if write:
                append_jsonl(admitted_path, row)
            seen_keys.add(key)
            continue
        if resolves is not True:
            counts["suppressed_no_resolution"] += 1
            reason = "no_resolution" if resolves is False else "unverified_no_resolution"
            row = {"key": key, "verdict": "suppressed", "reason": reason,
                   "event": build_event("internal", "host_new", subject, name, stamp, stamp, source,
                                        proof, sv, "inferred", reason)}
            if write:
                append_jsonl(admitted_path, row)
            seen_keys.add(key)
            continue
        counts["admitted"] += 1
        ev = build_event("internal", "host_new", subject, name, stamp, stamp, source, proof, sv,
                         "observed", None)
        row = {"key": key, "verdict": "admitted", "reason": "", "event": ev}
        node = nodes.get(key) or {"asset_id": "ast-" + key[:16], "key": key, "kind": "host",
                                  "value": name, "first_seen": stamp, "source": source,
                                  "proof_hash": proof["hash"], "state": "unseen",
                                  "stage": STAGE["host_new"], "events": []}
        node["last_seen"] = stamp
        node["addresses"] = addrs
        node["events"] = sorted(set(node.get("events", []) + [ev["event_id"]]))
        node["scope"] = sv
        nodes[key] = node
        if write:
            append_jsonl(admitted_path, row)
        seen_keys.add(key)
    if write:
        write_nodes(nodes_path, nodes)
    counts["nodes_total"] = len(nodes)
    counts["scope_object"] = "usable" if obj is not None else ("unusable: " + why)
    return counts


def main(argv):
    ap = argparse.ArgumentParser(prog="asset_events")
    ap.add_argument("--repo", required=True)
    ap.add_argument("--target", required=True, help="programme slug")
    ap.add_argument("--root", default="", help="the registrable root the names came from")
    ap.add_argument("--names-file", required=True)
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--source-kind", default="fetch_run")
    ap.add_argument("--max-resolve", type=int, default=200)
    ap.add_argument("--no-resolve", action="store_true",
                    help="record and refuse rather than admit on an unverified name")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if not os.path.isfile(a.names_file):
        print("no names file at %s: nothing to admit, and that is not success" % a.names_file)
        return 3
    names = [l.strip() for l in open(a.names_file, encoding="utf-8", errors="replace")
             if l.strip() and not l.startswith("#")]
    root = a.root or a.target
    got = admit_run(a.repo, a.target, root, names, a.source_kind, a.run_id,
                    resolver=None if a.no_resolve else resolve_doh,
                    max_resolve=a.max_resolve, path_hint=a.names_file, write=a.write)
    if a.json:
        print(json.dumps(got, sort_keys=True))
    else:
        print("%-14s %-26s names=%-5d admitted=%-4d out_of_scope=%-4d unknown_scope=%-3d "
              "duplicate=%-3d no_resolution=%-3d cap=%-3d nodes=%d"
              % (a.target, root, got["names"], got["admitted"], got["refused_out_of_scope"],
                 got["refused_unknown_scope"], got["suppressed_duplicate"],
                 got["suppressed_no_resolution"], got["unresolved_due_to_cap"], got["nodes_total"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

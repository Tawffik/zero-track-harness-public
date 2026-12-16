#!/usr/bin/env python3
"""The fetch link: pull new subdomains and endpoints, write only what is new.

Why this file exists: every other link reads the estate, and the estate was refreshed by
somebody remembering to run recon. That is the one link that fails silently, because a
stale estate looks exactly like a fresh one.

Two sources, both passive or one request deep, both free, no key:

  subdomains   certificate transparency. A CT log query names a host without touching it.
               crt.sh first, certspotter as the fallback, because one free CT endpoint is a
               single point of failure for the whole link.
  endpoints    robots.txt and sitemap.xml of the hosts the programme's scope OBJECT lists as in
               scope (`programmes/<slug>/scope.json`, built by `scripts/zt_scope.py`). Two requests
               per host, one second apart, a user agent that says who is asking. Nothing else is
               probed: not a host only a certificate mentioned, and not a host the page names
               anywhere other than an in-scope row. Until 2026-12-09 this link read every
               host-shaped string on the scope page with a regex, which cannot tell an in-scope row
               from the page's own out-of-scope list, and seven hosts across three programmes that
               a published scope row forbids received requests - 92 requests, between 2026-12-06 and
               2026-12-07. Until 2026-12-15 this docstring said "26 hosts": that figure was the sum of
               three programmes' whole probe sets, hosts probed rather than hosts forbidden, and it is
               not reproducible from any record. The hosts, the programmes, the window, and how they
               were rebuilt from a log that records counts rather than names are in
               `_shared/FETCH-SCOPE-EXPOSURE-2026-12-15.md`. A programme with no usable scope object is
               now not probed at all,
               and the run records why. Nor is a host probed when the object names it but it sits
               outside the programme's own root domain: the in-scope list is collected from prose
               and carries hosts the page merely mentions, such as a platform or an app store.
               Those are counted as "listed outside" and left alone.

Everything it writes is append-only and sorted, so the git diff of a run is exactly what the
run found. A run that finds nothing still writes a log line: "nothing new" is a result, and a
job that commits nothing must be distinguishable from a job that failed.

Exit codes: 0 something answered, 2 every source failed (loud, so a broken job is not a quiet
job), 3 no targets file (nothing to do is not success).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pacing import seconds as pacing_seconds  # the one place a stage asks how fast it may send

PACE_SECONDS = pacing_seconds()  # the estate default from _shared/PACING.json, not a constant in this file

UA = "bounty-recon/1.0 (researcher 0xtefasoliman; scope-read, passive CT and robots only)"
HOST_RE = re.compile(r"^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$")


def get(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json, text/plain, */*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def rows(path):
    out = []
    if not os.path.isfile(path):
        return out
    for line in open(path, encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) >= 3 and not set(cells[0]) <= set("-: "):
            out.append(cells)
    return out


def read_set(path):
    if not os.path.isfile(path):
        return set()
    return {l.strip() for l in open(path, encoding="utf-8") if l.strip() and not l.startswith("#")}


def write_set(path, values, header):
    old = read_set(path)
    merged = sorted(old | set(values))
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(header.rstrip("\n") + "\n")
        for v in merged:
            fh.write(v + "\n")
    return sorted(set(values) - old), merged


def ct_crtsh(root):
    data = json.loads(get(f"https://crt.sh/?q=%25.{root}&output=json"))
    names = set()
    for row in data:
        for n in str(row.get("name_value", "")).split("\n"):
            names.add(n.strip().lower())
    return names, "crt.sh"


def ct_certspotter(root):
    data = json.loads(get(f"https://api.certspotter.com/v1/issuances?domain={root}&include_subdomains=true&expand=dns_names"))
    names = set()
    for row in data:
        for n in row.get("dns_names", []):
            names.add(str(n).strip().lower())
    return names, "certspotter"


def pd_otx(root):
    """AlienVault OTX passive DNS, the third source.

    The two free CT endpoints throttle independently and on 2026-12-06 that cost two roots
    their whole name set in one run: crt.sh timed out for aiven.io and certspotter answered
    HTTPError for vercel.com. A third passive source is the cheapest way for one root's
    throttling to stop meaning "no names this run".
    """
    data = json.loads(get(f"https://otx.alienvault.com/api/v1/indicators/domain/{root}/passive_dns", timeout=45))
    names = {r.get("hostname", "") for r in data.get("passive_dns", []) if r.get("hostname")}
    return under(root, names), "otx"


def under(root, names):
    keep = set()
    for n in names:
        if not n or "*" in n or "@" in n:
            continue
        n = n.lstrip(".")
        if n == root or n.endswith("." + root):
            if HOST_RE.match(n) and len(n) < 254:
                keep.add(n)
    return keep


def programme_dir(repo, slug):
    """The folder this slug writes into. A root whose programme folder does not exist yet is
    created rather than crashing the fetch: vintedgo.com belongs to the vinted programme and has
    no folder of its own, and a missing directory must not cost the whole run its names."""
    d = os.path.join(repo, "programmes", slug)
    os.makedirs(d, exist_ok=True)
    return d


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zt_scope as S  # the single writer of a scope object, so its host matching is the one used here
import asset_events as A  # the only door a name walks through to become an asset (PLAN.md 5.5)


def scope_probe_hosts(repo, slug, root):
    """(hosts to probe, why not, hosts listed but outside root) - from the scope object, never the prose.

    The object is the only place that knows which rows are in scope: it is built by
    scripts/zt_scope.py, which removes the out-of-scope block before collecting in-scope hosts. A
    regex over the page cannot make that distinction, and on 2026-12-09 that difference cost 26
    hosts a request a published scope row forbids. No object, an unreadable one, or one that names
    no hosts means nothing is probed for that programme and the reason is recorded.

    A host is probed only if it belongs to the programme's own root domain as well. The object's
    in-scope host list is collected from the page's prose, so it also carries hosts the page merely
    mentions - a platform, a code host, an app store. Those are other people's assets, so they are
    counted and reported, not contacted.
    """
    path = os.path.join(repo, "programmes", slug, "scope.json")
    if not os.path.isfile(path):
        return set(), "no scope object (run scripts/zt_scope.py --slug %s)" % slug, 0
    try:
        with open(path, encoding="utf-8") as fh:
            obj = json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        return set(), "scope object unreadable (%s)" % type(exc).__name__, 0
    if obj.get("host_coverage") != "hosts":
        return set(), "scope object names no hosts (host_coverage=%s)" % (obj.get("host_coverage") or "unset"), 0
    root = (root or "").lower().strip()
    hosts, outside = set(), 0
    for h in obj.get("in_scope_hosts") or []:
        h = (h or "").lower().strip().lstrip(".")
        if "*" in h or "@" in h or not HOST_RE.match(h) or len(h) >= 254:
            continue  # a wildcard is a rule, not a host: there is nothing to send a request to
        if not S.covered(h, obj):
            continue  # the object also excludes it; an exclusion wins over an in-scope row
        if root and not (h == root or h.endswith("." + root)):
            outside += 1  # named in the page's prose, not the programme's own asset
            continue
        hosts.add(h)
    if not hosts:
        if outside:
            return set(), "scope object lists %d in-scope host(s), none under %s" % (outside, root), outside
        return set(), "scope object lists no concrete in-scope host", 0
    return hosts, "", outside


def load_object(repo, slug):
    """The programme's scope object, or (None, why not)."""
    path = os.path.join(repo, "programmes", slug, "scope.json")
    if not os.path.isfile(path):
        return None, "no scope object"
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh), ""
    except (OSError, json.JSONDecodeError) as exc:
        return None, "scope object unreadable (%s)" % type(exc).__name__


def drop_excluded(hosts, obj):
    """(hosts left, how many dropped) after the scope object's own exclusions.

    The object gated endpoint probes only until 2026-12-15: a name the programme's published page excludes was
    still written into `subdomains.txt`, and the join then queued it. An exclusion is the one scope row a reader
    may not soften, and `subdomains.txt` is the file the join reads, so the exclusions reach it here. A host is
    dropped only because the object excludes it - never for merely not being enumerated, which would empty the
    file for every programme whose page lists a handful of names.
    """
    hosts = set(hosts)
    if not obj:
        return hosts, 0
    out = [h for h in (obj.get("out_of_scope_hosts") or []) if h]
    kept = {h for h in hosts if not any(S.match(h, o) for o in out)}
    return kept, len(hosts) - len(kept)


def endpoints_for(host, budget):
    """robots.txt and sitemap.xml. Returns (robots paths, sitemap urls); counts requests.

    Two different signals, kept apart. A Disallow line names a route the host does not want
    crawled, which is a hint at an application surface. A sitemap URL is a page the host
    advertises, which is usually marketing. Mixing them produces a file nobody reads.
    """
    paths, urls, used = set(), set(), 0
    for probe, parser in (("robots.txt", "robots"), ("sitemap.xml", "sitemap")):
        if budget["left"] <= 0:
            break
        budget["left"] -= 1
        used += 1
        try:
            body = get(f"https://{host}/{probe}", timeout=10)
        except Exception:
            continue
        if parser == "robots":
            for line in body.splitlines():
                m = re.match(r"\s*(?:Disallow|Allow)\s*:\s*(\S+)", line, re.I)
                if m and m.group(1).startswith("/") and m.group(1) not in ("/", "/*"):
                    paths.add(f"https://{host}{m.group(1)}")
        else:
            for loc in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", body):
                # Only sitemap files, not the pages inside them. A marketing sitemap holds
                # twenty thousand page URLs for one host, which is a dump nobody reads. The
                # sitemap files themselves name surface families, which is the useful part.
                if loc.startswith("http") and ".xml" in loc.split("?")[0]:
                    urls.add(loc)
        time.sleep(PACE_SECONDS)
    return paths, urls, used


def main(argv):
    ap = argparse.ArgumentParser(prog="zt_fetch")
    ap.add_argument("--repo", required=True)
    ap.add_argument("--targets", default="_shared/FETCH-TARGETS.md")
    ap.add_argument("--only", default="")
    ap.add_argument("--limit", type=int, default=0, help="roots per run, 0 means all")
    ap.add_argument("--max-endpoint-hosts", type=int, default=25)
    ap.add_argument("--max-resolve", type=int, default=200,
                    help="names resolved per root through a public resolver; 0 admits nothing unverified")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--plan", action="store_true",
                    help="list the hosts each programme would probe and exit: no request, no write")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)

    tpath = os.path.join(a.repo, a.targets)
    if not os.path.isfile(tpath):
        print(f"no targets file at {a.targets}: nothing to fetch, and that is not success")
        return 3
    targets = [(r[0], r[1], r[2] if len(r) > 2 else "") for r in rows(tpath)
               if r[0].lower() not in ("row type", "programme", "id")
               and "root domain" not in r[1].lower()
               and "." in r[1]]
    if a.only:
        targets = [t for t in targets if t[0] == a.only]
    if not targets:
        print("targets file parsed to zero rows: PARSED ZERO, so nothing was fetched")
        return 3

    state_path = os.path.join(a.repo, "_shared", "FETCH-STATE.json")
    state = json.load(open(state_path)) if os.path.isfile(state_path) else {}
    targets.sort(key=lambda t: state.get(f"{t[0]}/{t[1]}", ""))
    if a.limit:
        targets = targets[:a.limit]

    if a.plan:
        for slug, root, _note in targets:
            hosts, why, outside = scope_probe_hosts(a.repo, slug, root)
            if why:
                print(f"{slug:20} {root:28} not probed: {why}")
            else:
                note = f" (+{outside} listed outside {root}, not probed)" if outside else ""
                print(f"{slug:20} {root:28} {len(hosts):2} host(s): {', '.join(sorted(hosts))}{note}")
        print("plan only: no request was sent and nothing was written")
        return 0

    run_id = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    log_rows, ok_sources, failed = [], 0, []
    for slug, root, note in targets:
        names, source = set(), ""
        for fn in (ct_crtsh, ct_certspotter, pd_otx):
            try:
                names, source = fn(root)
                ok_sources += 1
                break
            except Exception as exc:
                failed.append(f"{root} {fn.__name__}: {type(exc).__name__}")
        hosts = under(root, names)
        if not hosts:
            print(f"{slug:20} {root:28} no CT answer ({source or 'all sources failed'})")
            continue
        obj, _why = load_object(a.repo, slug)
        if obj:
            _sha, age = S.object_stamp(os.path.join(a.repo, "programmes", slug, "scope.json"))
            if age >= 24:
                print(f"{'':20} {'subdomains':28} scope object is {age:.0f} hour(s) old: the authority this run "
                      f"read was written before it")
        hosts, dropped = drop_excluded(hosts, obj)
        if dropped:
            print(f"{'':20} {'subdomains':28} {dropped} host(s) dropped: the scope object excludes them")
        if not hosts:
            print(f"{slug:20} {root:28} every CT name is excluded by the scope object; subdomains.txt not written")
            log_rows.append((slug, root, "subdomains", "every CT name is excluded by the scope object", 0, 0, 0))
            continue
        sub_path = os.path.join(programme_dir(a.repo, slug), "subdomains.txt")
        new, total = write_set(sub_path, hosts, f"# subdomains of {root}, from certificate transparency ({source}); sorted, append-only")
        print(f"{slug:20} {root:28} {source:12} ct={len(hosts):5} new={len(new):4} total={len(total):5}")
        log_rows.append((slug, root, "subdomains", source, len(hosts), len(new), len(total)))

        # The names this run ADDED are the only ones the door is asked about: a name already in the
        # file is not new, and asking again would turn every run into a re-admission. The door
        # decides, not this loop: scope verdict first, then resolution, then the record.
        if new:
            got = A.admit_run(a.repo, slug, root, new, "fetch_run", run_id,
                              resolver=None if a.max_resolve == 0 else A.resolve_doh,
                              max_resolve=a.max_resolve, write=not a.dry_run,
                              path_hint=os.path.join("programmes", slug, "subdomains.txt"))
            print(f"{'':20} {'assets':28} admitted={got['admitted']:4} refused_scope="
                  f"{got['refused_out_of_scope'] + got['refused_unknown_scope']:4} "
                  f"unresolved={got['suppressed_no_resolution']:4} "
                  f"duplicate={got['suppressed_duplicate']:4} nodes={got['nodes_total']:4}")

        budget = {"left": a.max_endpoint_hosts * 2}
        ep_new, sm_new, used = set(), set(), 0
        probe_hosts, why_not, _outside = scope_probe_hosts(a.repo, slug, root)
        if why_not:
            print(f"{'':20} {'endpoints':28} not probed: {why_not}")
            log_rows.append((slug, root, "endpoints", "not probed: " + why_not, 0, 0, 0))
        for h in sorted(probe_hosts):
            if budget["left"] <= 0:
                break
            got, urls, u = endpoints_for(h, budget)
            used += u
            ep_new |= got
            sm_new |= urls
        # The `new` column is the count ADDED to the file, not the count parsed this run. On
        # 2026-12-09 two runs in a row logged "robots new=9 total=54" while the file stayed at 54
        # lines: the parsed count was printed and the `added` count write_set returns was thrown
        # away. A column that reports coverage the run did not produce is the one thing this log
        # exists to prevent, so the two counts are kept apart here.
        ep_total = sm_total = 0
        ep_added = sm_added = 0
        if ep_new:
            added, allp = write_set(os.path.join(a.repo, "programmes", slug, "endpoints.txt"), ep_new,
                                    "# routes named in robots.txt of scope-listed hosts; sorted, append-only")
            ep_added, ep_total = len(added), len(allp)
        if sm_new:
            added, allp = write_set(os.path.join(a.repo, "programmes", slug, "sitemap.txt"), sm_new,
                                    "# urls a scope-listed host advertises in sitemap.xml; sorted, append-only")
            sm_added, sm_total = len(added), len(allp)
        print(f"{'':20} {'endpoints':28} requests={used:3} robots new={ep_added:4} total={ep_total:5}  sitemap new={sm_added:5} total={sm_total:6}")
        log_rows.append((slug, root, "endpoints", "robots+sitemap", used, ep_added, ep_total))
        log_rows.append((slug, root, "sitemap", "sitemap.xml", used, sm_added, sm_total))
        state[f"{slug}/{root}"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

    if not a.dry_run:
        log = os.path.join(a.repo, "_shared", "FETCH-LOG.md")
        newfile = not os.path.isfile(log)
        with open(log, "a", encoding="utf-8") as fh:
            if newfile:
                fh.write("# FETCH-LOG - one row per source per run\n\n")
                fh.write("Row type: date | programme | root | what | source | seen | new | total\n\n")
            stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            for r in log_rows:
                fh.write(f"{stamp} | {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} | {r[6]}\n")
        json.dump(state, open(state_path, "w"), indent=1, sort_keys=True)

    if failed:
        print("source failures: " + "; ".join(failed))
    if ok_sources == 0:
        print("::error:: every CT source failed for every target; this run proves nothing")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

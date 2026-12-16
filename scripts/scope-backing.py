#!/usr/bin/env python3
"""scope-backing - an authorised host with no asset row behind it is a target nobody can work.

A scope object says which hosts the programme authorises. The ledger says which assets the estate holds rows
for, and every later gate judges a host against those rows: an attempt is bound to an asset, and a host the
ledger does not name is a host nothing can be filed against. Nothing compared the two.

On 2026-12-09 cloudinary's `scope.json` named five authorised hosts and its `LEDGER.json` held a single
placeholder row, so `scope-gate` printed "1 host(s) and 1 asset(s) judged" and exited 0 while five authorised
hosts were named nowhere in the file the gates read. This refuses that shape, and it names the hosts, because
a lane can act on "5 unbacked: api.cloudinary.com, dimensions.cloudinary.com, ..." and cannot act on a count.

Two deliberate limits, both measured rather than assumed:

  * The hosts judged are the ones the harness would actually contact - `_shared/FETCH-TARGETS.md` gives each
    programme its root, and `scripts/zt_fetch.py`'s own `scope_probe_hosts()` filters the scope object to the
    hosts under that root. `scope.json`'s `in_scope_hosts` also carries hosts the scope page merely mentions (a
    platform, a code host, an app store), and judging those would red four programmes for other people's assets.
  * The host axis is only applied where the scope page states its assets as hosts. Where the scope table names
    products or services instead (aiven's "Aiven for OpenSearch", mattermost's "Mattermost server"), a host is
    not expected to appear in an asset name and the host list comes from the page's prose, so the check would
    red a programme whose ledger is complete. Measured 2026-12-09: aiven 5 of 5 probe hosts named, superdrug 19
    of 19, vercel 1 of 1; cloudinary 0 of 5 and vinted 0 of 12, on scope tables that do name hosts.

    python3 scripts/scope-backing.py --repo .            # exit 1 when an authorised host is unbacked
    python3 scripts/scope-backing.py --repo . --prove    # run its own refusal cases before the tree

Exit: 0 every authorised host has an asset row behind it; 1 at least one does not, or a prove case stopped
refusing; 2 nothing to judge - no programme has an authorised host, which is not a pass.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import zt_fetch as F                                                    # noqa: E402
import zt_harness as H                                                  # noqa: E402

# A placeholder row is the compiler saying it could not read the scope. It names no asset, so it backs no host.
PLACEHOLDER = re.compile(r"^\s*\(")
HOSTISH = re.compile(r"https?://|[a-z0-9][a-z0-9-]*\.[a-z]{2,}")


def fetch_targets(repo):
    """(programme, root) pairs from the targets file, filtered the way the fetcher filters them."""
    path = os.path.join(repo, "_shared", "FETCH-TARGETS.md")
    if not os.path.isfile(path):
        return []
    return [(r[0], r[1]) for r in F.rows(path)
            if "." in r[1] and r[0].lower() not in ("row type", "programme", "id")
            and "root domain" not in r[1].lower()]


def scope_file(repo, slug):
    for cand in ("scope.md", "SCOPE.md"):
        p = os.path.join(repo, "programmes", slug, cand)
        if os.path.isfile(p):
            return p
    return ""


def host_shaped(scope_path):
    """True when the scope page states at least one asset as a host rather than as a product name."""
    if not scope_path:
        return False
    text = open(scope_path, encoding="utf-8").read()
    for tbl in H.parse_tables(text, scope_path):
        for row in tbl["rows"]:
            if any(HOSTISH.search(c or "") for c in row):
                return True
    return False


def asset_names(ledger):
    """The names an asset row offers, with placeholder rows dropped."""
    out = []
    for a in ledger.get("assets") or []:
        if not isinstance(a, dict):
            continue
        name = str(a.get("name") or a.get("id") or "").strip()
        if name and not PLACEHOLDER.match(name):
            out.append(name.lower())
    return out


def backs(name, host):
    """Does one asset name back one host? A wildcard row backs the hosts it covers.

    `*.shopify.com` is a row the page publishes and the ledger carries; `www.shopify.com`,
    `apps.shopify.com` and `bugbounty.shopify.com` sit under it. Comparing names literally called those
    three unbacked on 2026-12-12 while the ledger held the row that covers them.
    """
    name, host = name.lower(), host.lower()
    if host in name:
        return True
    if name.startswith("*."):
        apex = name[2:]
        return host == apex or host.endswith("." + apex)
    return False


def judge(repo, targets=None):
    """(rows, slugs with unbacked hosts, programmes judged, skipped). Reads only."""
    rows, unbacked, judged, skipped = [], [], 0, []
    for slug, root in (targets if targets is not None else fetch_targets(repo)):
        hosts, why, _outside = F.scope_probe_hosts(repo, slug, root)
        if not hosts:
            continue
        ledger_path = os.path.join(repo, "programmes", slug, "LEDGER.json")
        ledger = {}
        if os.path.isfile(ledger_path):
            try:
                with open(ledger_path, encoding="utf-8") as fh:
                    ledger = json.load(fh)
            except (OSError, ValueError):
                ledger = {}
        names = asset_names(ledger)
        sp = scope_file(repo, slug)
        if not names:
            # No asset row at all: nothing in the ledger can back any host, whatever shape the scope is in.
            if slug not in unbacked:
                unbacked.append(slug)
            rows.append((slug, "%d authorised host(s), and the ledger holds no asset row that names anything: %s"
                               % (len(hosts), ", ".join(sorted(hosts)))))
            judged += 1
            continue
        if not host_shaped(sp):
            skipped.append(slug)
            continue
        judged += 1
        missing = sorted(h for h in hosts if not any(backs(n, h) for n in names))
        if missing:
            if slug not in unbacked:
                unbacked.append(slug)
            rows.append((slug, "%d of %d authorised host(s) unbacked by any asset row: %s" %
                               (len(missing), len(hosts), ", ".join(missing))))
    return rows, unbacked, judged, skipped


def _fixture(root, hosts, assets, table_hosts=True):
    d = os.path.join(root, "programmes", "demo")
    os.makedirs(os.path.join(root, "_shared"), exist_ok=True)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(root, "_shared", "FETCH-TARGETS.md"), "w", encoding="utf-8") as fh:
        fh.write("| programme | root domain | note |\n| --- | --- | --- |\n| demo | demo.io | fixture |\n")
    with open(os.path.join(d, "scope.json"), "w", encoding="utf-8") as fh:
        json.dump({"slug": "demo", "host_coverage": "hosts", "in_scope_hosts": hosts}, fh)
    with open(os.path.join(d, "LEDGER.json"), "w", encoding="utf-8") as fh:
        json.dump({"assets": assets}, fh)
    with open(os.path.join(d, "scope.md"), "w", encoding="utf-8") as fh:
        if table_hosts:
            fh.write("# Scope\n\n## In scope\n\n| Asset | Category |\n| --- | --- |\n")
            for h in hosts:
                fh.write("| https://%s | website |\n" % h)
        else:
            fh.write("# Scope\n\n## In scope\n\n| Service | Covers |\n| --- | --- |\n| Demo Cloud | managed demo |\n")


def prove():
    """The cases this gate must refuse, and the two it must not. Returns the cases that stopped holding."""
    bad = []
    with tempfile.TemporaryDirectory() as d:
        _fixture(d, ["api.demo.io", "www.demo.io"], [])
        rows, unbacked, _, _ = judge(d)
        if unbacked != ["demo"]:
            bad.append("a scope naming two hosts and a ledger with no asset row was not refused")
        elif not all(h in rows[0][1] for h in ("api.demo.io", "www.demo.io")):
            bad.append("the refusal did not name both unbacked hosts")
    with tempfile.TemporaryDirectory() as d:
        _fixture(d, ["api.demo.io"], [{"name": "api.demo.io", "id": "api-demo-io", "tier": "tier 1"}])
        _, unbacked, _, _ = judge(d)
        if unbacked:
            bad.append("a host with an asset row behind it was refused")
    with tempfile.TemporaryDirectory() as d:
        _fixture(d, ["a.demo.io"], [{"name": "(no scope read: the programme itself)", "id": "unscoped",
                                     "tier": "unscoped"}])
        _, unbacked, _, _ = judge(d)
        if unbacked != ["demo"]:
            bad.append("the placeholder row backed a host, so a ledger that names nothing would read clean")
    with tempfile.TemporaryDirectory() as d:
        _fixture(d, ["api.demo.io", "www.demo.io", "demo.io"],
                 [{"name": "*.demo.io", "id": "demo-io", "tier": "Wildcard"}])
        _, unbacked, _, _ = judge(d)
        if unbacked:
            bad.append("a wildcard asset row did not back the hosts under it")
    with tempfile.TemporaryDirectory() as d:
        _fixture(d, ["www.demo.io"], [{"name": "*.api.demo.io", "id": "api-demo-io", "tier": "Wildcard"}])
        _, unbacked, _, _ = judge(d)
        if unbacked != ["demo"]:
            bad.append("a wildcard row backed a host outside its own subtree")
    with tempfile.TemporaryDirectory() as d:
        _fixture(d, ["a.demo.io"], [{"name": "Demo Cloud", "id": "demo-cloud", "tier": "tier 1"}], table_hosts=False)
        _, unbacked, judged, skipped = judge(d)
        if unbacked or judged or skipped != ["demo"]:
            bad.append("a scope that states its assets as services was judged on the host axis")
    return bad


def main(argv=None):
    ap = argparse.ArgumentParser(prog="scope-backing")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--prove", action="store_true",
                    help="run the seeded cases first: an unbacked host is refused and named, a backed host is not, "
                         "the placeholder row backs nothing, and a service-shaped scope is not judged on hosts")
    a = ap.parse_args(argv)

    if a.prove:
        bad = prove()
        if bad:
            print("scope-backing/1  DEFECTS (%d)" % len(bad))
            for b in bad:
                print("  " + b)
            return 1
        print("scope-backing/1  PROVE CLEAN  six seeded cases: an unbacked host is refused and named, a backed "
              "host is not refused, a wildcard row backs the hosts under it and not one outside its subtree, "
              "the placeholder row backs nothing, and a service-shaped scope is not judged on the host axis")

    rows, unbacked, judged, skipped = judge(a.repo)
    if unbacked:
        print("scope-backing/1  DEFECTS (%d)" % len(unbacked))
        for slug, why in rows:
            if slug in unbacked:
                print("  %s: %s" % (slug, why))
        return 1
    if not judged:
        print("scope-backing/1  NOTHING TO JUDGE  no programme has an authorised host to back, which is not a pass")
        return 2
    note = (" (%d programme(s) skipped: their scope states assets as services, so the host axis does not apply: %s)"
            % (len(skipped), ", ".join(skipped))) if skipped else ""
    print("scope-backing/1  CLEAN  %d programme(s): every authorised host has an asset row behind it%s"
          % (judged, note))
    return 0


if __name__ == "__main__":
    sys.exit(main())

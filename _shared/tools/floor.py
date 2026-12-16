#!/usr/bin/env python3
"""floor.py - the duplicate floor for a target, in one command.

What it does, in the order the lane has been doing it by hand:
  1. asks OSV for every published advisory on the package
  2. ranks the classes by density, so the crowded ones are visible before any work starts
  3. picks the advisory closest to the boundary the lane means to work and QUOTES it
  4. tries to read the programme's own page and says plainly when it could not
  5. prints a verdict: mined, thin, or clean - and what a candidate would have to distinguish itself from

Usage:
  python3 floor.py litellm
  python3 floor.py pghoard --focus "path traversal,file,credential"
  python3 floor.py litellm --page https://security.litellm.ai/
  python3 floor.py karapace --ecosystem PyPI --page https://bugcrowd.com/aiven-mbb-og

Exit codes: 0 report produced, 2 OSV unreachable (no report), 3 package not found on OSV.

Two floors, not one: OSV carries published advisories that reached a vulnerability database, and a
GitHub repository carries its own security advisories at
GET /repos/{owner}/{repo}/security-advisories, which are NOT mirrored into OSV or into the global
/advisories/{id} endpoint. Asking OSV alone reports a clean floor that omits every repository-level
advisory - on 2026-12-12 that made six real Aiven advisory IDs read as invented, because all six 404
on OSV and on the global endpoint while resolving fine on the scoped one. Pass --repo for any GitHub
project, and resolve any ID you intend to rely on at both.

Why it runs first: on 2026-12-12 the floor found GHSA-99j8-wv67-4c72 on aiven-operator, a
cross-namespace secret-exfiltration advisory that was not on the lane's own burned list - the third
time that day a floor turned up something the list had missed. A burned list is a set of claims about
the outside world, and every ID in it has to be resolved before it is used to skip a repo or bound a
search. The floor resolves them; the list does not.

Two rules this tool exists to keep:
  - it quotes the closest advisory instead of only counting them, because a count is not a floor;
  - it says when a page could not be read, because a floor computed from a page nobody read
    is worse than no floor: it looks like a measurement.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from collections import Counter
from datetime import date

OSV_QUERY = "https://api.osv.dev/v1/query"
UA = "floor.py/1.0 (duplicate-floor read; contact: programme security address)"

# Classes, most specific first. A summary is counted once, under the first bucket that matches.
BUCKETS = [
    ("authentication / authorization bypass", ("bypass", "improper authentication", "improper authorization",
                                               "authentication", "authorization", "unauthorized")),
    ("SSRF / request forgery", ("ssrf", "server-side request", "request forgery")),
    ("credential or key exposure", ("credential", "api key", "secret", "leak", "harvest", "pass-the-hash",
                                    "password hash")),
    ("RCE / eval / template injection", ("rce", "remote code", "eval", "template injection", "command injection",
                                         "code injection", "deserializ")),
    ("file read / write / traversal", ("file read", "file write", "path traversal", "arbitrary file", "local file",
                                       "zip slip", "archive")),
    ("SQL injection", ("sql injection", "sqli")),
    ("XSS", ("xss", "cross-site scripting")),
    ("denial of service", ("denial of service", "dos", "resource exhaustion")),
]

DEFAULT_FOCUS = ("auth", "credential", "key", "ssrf", "upstream", "config", "bypass", "traversal")


def http_json(url: str, payload: dict | None = None, timeout: int = 25):
    """Returns (status, body). status 0 means the transport failed, so 'rejected' and 'unreachable'
    are never the same fact."""
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers={
        "User-Agent": UA, "Content-Type": "application/json", "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        return e.code, None
    except (urllib.error.URLError, TimeoutError, ValueError):
        return 0, None


ECOSYSTEMS = ["PyPI", "npm", "Go", "crates.io", "RubyGems", "Maven", "NuGet", "Packagist", "Hex", "Pub"]


def repo_advisories(repo: str) -> tuple[list[dict] | None, int]:
    """Repository-level GitHub advisories, shaped like OSV entries. None means the endpoint did not answer."""
    status, body = http_json(f"https://api.github.com/repos/{repo}/security-advisories")
    if not isinstance(body, list):
        return None, status
    out = []
    for a in body:
        out.append({
            "id": a.get("ghsa_id"),
            "summary": a.get("summary") or "",
            "details": a.get("description") or "",
            "published": a.get("published_at") or "",
            "aliases": [x for x in [a.get("cve_id")] if x],
            "severity": a.get("severity"),
            "repo": repo,
            "source": "repo",
            "ranges": [
                f"{(v.get('package') or {}).get('name') or '(unpackaged)'} {v.get('vulnerable_version_range') or ''}"
                f" -> {v.get('patched_versions') or ''}"
                for v in (a.get("vulnerabilities") or [])
            ],
        })
    return out, status


def osv_for(name: str, ecosystem: str) -> tuple[list[dict] | None, int]:
    """(vulns, status) for one ecosystem. None means OSV did not answer."""
    payload = {"package": {"name": name, "ecosystem": ecosystem}}
    status, out = http_json(OSV_QUERY, payload)
    if out is None:
        return None, status
    vulns = list(out.get("vulns", []))
    # OSV paginates; follow next_page_token so a floor is never half-read silently
    while out.get("next_page_token"):
        payload["page_token"] = out["next_page_token"]
        status, out = http_json(OSV_QUERY, payload)
        if out is None:
            return None, status
        vulns.extend(out.get("vulns", []))
    return vulns, status


def osv_advisories(name: str, ecosystem: str | None) -> tuple[list[dict] | None, str | None, str]:
    """Probe the named ecosystem, or the common ones in turn, until one answers with advisories.

    Returns (vulns, ecosystem_that_answered, note). vulns None means OSV never answered at all;
    [] means it answered and there is nothing under any probed coordinate.
    """
    tried = [ecosystem] if ecosystem else ECOSYSTEMS
    log: list[str] = []
    answered = False
    for eco in tried:
        vulns, status = osv_for(name, eco)
        if status == 0:
            log.append(f"{eco} unreachable")
            continue
        answered = True
        if vulns:
            log.append(f"{eco} {len(vulns)}")
            return vulns, eco, "probed " + ", ".join(log)
        log.append(f"{eco} 0")
    note = "probed " + ", ".join(log)
    if not answered:
        return None, None, note
    return [], None, note


def dedupe(vulns: list[dict]) -> list[dict]:
    """OSV lists the same advisory under several coordinates (PYSEC + GHSA + CVE).

    Collapse them by shared id or alias so the count is advisories, not rows, and prefer the
    GHSA id as the one a reader can look up. Returns one representative per advisory, keeping
    the newest published date in the group.
    """
    parent: dict[str, str] = {}

    def find(x: str) -> str:
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: str, b: str) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for v in vulns:
        vid = v.get("id")
        if not vid:
            continue
        find(vid)
        for alias in v.get("aliases") or []:
            union(vid, alias)

    groups: dict[str, list[dict]] = {}
    for v in vulns:
        vid = v.get("id")
        if not vid:
            continue
        groups.setdefault(find(vid), []).append(v)

    out = []
    for members in groups.values():
        members.sort(key=lambda m: (m.get("published") or ""), reverse=True)
        rep = dict(members[0])
        ghsa = next((m["id"] for m in members if str(m.get("id", "")).startswith("GHSA")), None)
        if ghsa and ghsa != rep.get("id"):
            rep["osv_id"] = rep.get("id")
            rep["id"] = ghsa
        ids = sorted({m.get("id") for m in members if m.get("id")})
        rep["all_ids"] = ids
        rep["published"] = max((m.get("published") or "") for m in members) or rep.get("published")
        out.append(rep)
    return out


REGISTRIES = [
    ("PyPI", "https://pypi.org/pypi/{}/json"),
    ("npm", "https://registry.npmjs.org/{}"),
    ("crates.io", "https://crates.io/api/v1/crates/{}"),
    ("RubyGems", "https://rubygems.org/api/v1/gems/{}.json"),
    ("NuGet", "https://api.nuget.org/v3-flatcontainer/{}/index.json"),
    ("Packagist", "https://repo.packagist.org/p2/{}.json"),
    # Go modules are not on a package registry: the proxy answers for the module path itself.
    ("Go proxy", "https://proxy.golang.org/{}/@latest"),
]


def registry_known(name: str) -> list[str]:
    """Which registries actually know this name. A clean floor and a typo look identical in OSV."""
    known = []
    for label, template in REGISTRIES:
        if label == "NuGet":
            arg = name.lower()
        elif label == "Go proxy":
            # the proxy escapes uppercase as !lowercase
            arg = "".join("!" + c.lower() if c.isupper() else c for c in name)
        else:
            arg = name
        url = template.format(arg)
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=12) as r:
                if r.status == 200:
                    known.append(label)
        except Exception:  # noqa: BLE001 - an unreachable registry is not a missing package
            continue
    return known


def classify(summary: str) -> str:
    s = summary.lower()
    for label, words in BUCKETS:
        if any(w in s for w in words):
            return label
    return "other / unclassified"


def closeness(vuln: dict, focus: tuple[str, ...]) -> int:
    text = " ".join([vuln.get("summary") or "", vuln.get("details") or ""]).lower()
    return sum(1 for w in focus if w in text)


def fetch_page(url: str, timeout: int = 20) -> dict:
    """Returns {'state': read|empty|unreachable, 'note':..., 'text':...}."""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
            ctype = r.headers.get("Content-Type", "")
            status = r.status
    except urllib.error.HTTPError as e:
        return {"state": "unreachable", "note": f"HTTP {e.code} from {url}", "text": ""}
    except Exception as e:  # noqa: BLE001 - any transport failure is the same fact here
        return {"state": "unreachable", "note": f"{type(e).__name__} fetching {url}", "text": ""}

    body = raw.decode("utf-8", "replace")
    text = re.sub(r"<script.*?</script>|<style.*?</style>", " ", body, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) < 200:
        return {"state": "empty",
                "note": f"{status} {ctype}, {len(raw)} bytes, but only {len(text)} characters of readable text "
                        f"after scripts are stripped - almost certainly client-side rendered. NOT READ.",
                "text": text}
    return {"state": "read", "note": f"{status} {ctype}, {len(raw)} bytes, {len(text)} characters of text",
            "text": text}


def verdict(total: int, recent: int, closest: int, top_class: str, top_count: int) -> tuple[str, str]:
    if total == 0:
        return ("clean", "No published advisory exists under this coordinate. That is a low duplicate floor - "
                         "and it is not evidence the code is clean; it means nobody has published one here.")
    named = "" if top_class.startswith("other") else f", with {top_count} in '{top_class}' alone"
    if total >= 40 or (top_count >= 10 and recent >= 20):
        return ("mined", f"{total} advisories, {recent} in the last twelve months{named}. A candidate here has "
                         f"to be distinct from the reports above, not from an idea - and that is the most "
                         f"expensive way to earn a small band.")
    if total >= 10 or top_count >= 4:
        return ("worked", f"{total} advisories, {recent} in the last twelve months{named}. The floor is real but not "
                          f"saturated: a candidate needs a named difference from the closest report, and the "
                          f"cheapest next step is reading the fix of that one rather than hunting a new class.")
    return ("thin", f"{total} advisories and {recent} in the last twelve months. A low floor: the boundary is "
                    f"probably not mined, so a well-controlled candidate here is worth writing.")


def main() -> int:
    ap = argparse.ArgumentParser(description="Duplicate floor for a target, from OSV plus the programme page.")
    ap.add_argument("name", help="package or project name, e.g. litellm")
    ap.add_argument("--ecosystem", default=None,
                    help="pin one OSV ecosystem; omit to probe PyPI, npm, Go, crates.io and the rest")
    ap.add_argument("--focus", default=",".join(DEFAULT_FOCUS),
                    help="comma-separated words describing the boundary you mean to work")
    ap.add_argument("--page", default=None, help="the programme or policy page to try to read")
    ap.add_argument("--repo", default=None,
                    help="owner/name of the GitHub repo; also reads its repository-level advisories, "
                         "which OSV never carries")
    args = ap.parse_args()

    focus = tuple(w.strip().lower() for w in args.focus.split(",") if w.strip())
    eco = args.ecosystem or None

    repo_adv, repo_status = (None, 0)
    if args.repo:
        repo_adv, repo_status = repo_advisories(args.repo)
        if repo_status == 404:
            print(f"# floor: {args.name}\n\n**`{args.repo}` does not exist on GitHub (404).** A repo that is not "
                  f"there carries no advisories, and a coordinate that names it is wrong.\n", file=sys.stderr)
            return 2

    vulns, matched_eco, probe_note = osv_advisories(args.name, eco)
    if repo_adv:
        vulns = (vulns or []) + repo_adv
    if vulns is None:
        print(f"# floor: {args.name}\n\n**OSV could not be reached. No floor is reported.** A floor computed "
              f"from a source that did not answer is not a measurement.\n", file=sys.stderr)
        return 2

    if not vulns:
        print(f"# Duplicate floor - `{args.name}`\n")
        print(f"**Coordinate:** {args.name}  \n**Read:** {date.today().isoformat()}  \n**OSV:** {probe_note}\n")
        if args.repo:
            print(f"**No advisories on OSV and none on `{args.repo}`'s own security advisories** "
                  f"(`GET /repos/{args.repo}/security-advisories` returned an empty list). That is the "
                  f"strongest clean floor this tool can give: both places a published advisory would appear "
                  f"were asked.\n")
            if args.page:
                page = fetch_page(args.page)
                print(f"**Programme page:** {page['note']}")
            return 3
        known = registry_known(args.name)
        if known:
            print(f"**No advisories on OSV.** A package of this name exists on {', '.join(known)} - check the "
                  f"page before assuming it is your target, since a name can belong to an unrelated project. "
                  f"So this is a clean "
                  f"floor, not a clean project: nobody has published an advisory under it. Read the code with "
                  f"that in mind. For a Go module this is weak evidence - the Go vuln DB indexes modules by "
                  f"reported advisory, and a provider or an operator often has none even after years of "
                  f"published bugs, so check the repo's own security tab too.\n")
        else:
            print(f"**No advisories, and nothing answered.** No registry I checked (PyPI, npm, crates.io, "
                  f"RubyGems, NuGet, Packagist, the Go proxy) knows `{args.name}`, and OSV has no advisories "
                  f"under it. That is more likely a wrong coordinate than a clean target: confirm the package "
                  f"name, or pass --ecosystem for a Maven group:artifact, before reading any code.\n")
        if args.page:
            page = fetch_page(args.page)
            print(f"**Programme page:** {page['note']}")
        return 3

    raw_rows = len(vulns)
    repo_rows = sum(1 for v in vulns if v.get("source") == "repo")
    vulns = dedupe(vulns)
    total = len(vulns)
    dated = sorted((v.get("published") or "")[:10] for v in vulns if v.get("published"))
    latest = dated[-1] if dated else "unknown"
    cutoff = f"{date.today().year - 1}-{date.today().month:02d}-{date.today().day:02d}"
    recent = sum(1 for d in dated if d >= cutoff)

    classes = Counter(classify(v.get("summary") or "") for v in vulns)
    top_class, top_count = classes.most_common(1)[0]

    ranked = sorted(vulns, key=lambda v: (closeness(v, focus), v.get("published") or ""), reverse=True)
    closest = ranked[0]
    runners = ranked[1:5]

    state, sentence = verdict(total, recent, closeness(closest, focus), top_class, top_count)
    high_sev = [v for v in vulns if str(v.get("severity", "")).lower() in ("high", "critical")
                and (v.get("published") or "")[:10] >= cutoff]
    if state == "thin" and high_sev:
        state = "worked"
        sentence = (f"{total} advisories and a high-severity one inside the last twelve months "
                    f"(`{high_sev[0].get('id')}`). A thin count is not a thin floor: a candidate still has to "
                    f"be distinct from that report, so read its fix before writing anything.")

    print(f"# Duplicate floor - `{args.name}`\n")
    print(f"**Coordinate:** {args.name}" + (f" ({matched_eco})" if matched_eco else "") + f"  \n"
          f"**Read:** {date.today().isoformat()} from `POST {OSV_QUERY}` - {probe_note}  \n"
          f"**Focus:** the boundary this lane means to work - {', '.join(focus)}\n")

    print("## The number\n")
    print(f"| measure | value |\n| --- | --- |\n| advisories (distinct) | **{total}** |\n"
          f"| OSV rows behind them | {raw_rows - repo_rows} (one advisory is often indexed as PYSEC + GHSA + CVE) |\n"
          f"| of which repository-level (not in OSV) | {repo_rows} |\n"
          f"| earliest / latest published | {dated[0] if dated else 'unknown'} / {latest} |\n"
          f"| published in the last twelve months | **{recent}** |\n")

    print("## Density by class\n")
    print("| class | advisories |\n| --- | --- |")
    for label, count in classes.most_common():
        print(f"| {label} | {count} |")
    print()

    print("## The closest published advisory, quoted\n")
    origin = " (repository-level, not in OSV)" if closest.get("source") == "repo" else ""
    print(f"- **`{closest.get('id')}`** - {(closest.get('published') or '')[:10]} - "
          f"*{closest.get('summary') or '(no summary)'}*{origin}")
    if closest.get("ranges"):
        print(f"- affected: {'; '.join(closest['ranges'])}")
    aliases = [a for a in (closest.get("all_ids") or closest.get("aliases") or []) if a != closest.get("id")]
    if aliases:
        print(f"- also published as: {', '.join(aliases)}")
    details = (closest.get("details") or "").strip().replace("\n", " ")
    if details:
        print(f"- its own words: {details[:400]}{'...' if len(details) > 400 else ''}")
    print()

    if runners:
        print("### The next four, because a candidate has to be distinct from these too\n")
        print("* = repository-level, not in OSV.\n")
        print("| advisory | published | summary |\n| --- | --- | --- |")
        for v in runners:
            print(f"| `{v.get('id')}`{'' if v.get('source') != 'repo' else '*'}"
                  f" | {(v.get('published') or '')[:10]} | "
                  f"{(v.get('summary') or '')[:120].replace('|', '/')} |")
        print()

    if args.page:
        print("## The programme page\n")
        page = fetch_page(args.page)
        print(f"**{args.page}** - {page['note']}\n")
        if page["state"] != "read":
            print("> The page was NOT read. Anything the band, the scope or the rules would tell you is "
                  "missing from this report, and a floor that assumes a band nobody read is the failure this "
                  "tool exists to prevent. Read it in a browser before quoting a figure.\n")

    print("## Verdict\n")
    print(f"**{state.upper()}.** {sentence}\n")
    print("## What this does not tell you\n")
    print("- **What the code does.** A floor is prior art, not a code review: the tree at HEAD may carry "
          "the fix even when a published release does not.\n"
          "- **What the programme pays.** Unless the page was read above, the band is unverified.\n"
          "- **That the list is complete.** OSV mirrors the advisory databases; a repository's own security "
          "tab, an unpublished fix, or a report closed as informational is not in it.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

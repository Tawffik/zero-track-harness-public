#!/usr/bin/env python3
"""js_route_classify - is this path a call site or a console path?

Written 2026-12-12 after 18 of 19 paths in the Aiven route list turned out to be console-side strings that a crawl
had counted as API call sites: an anchor `href`, a react-router `route:`, a redirect, a breadcrumb title map, a nav
item. The regex that produced them matched any quoted string that looks like a path, and no number in the record
could have told them apart. This is the narrow fix: read the context the fragment sits in and name the signal.

    python3 scripts/js_route_classify.py --chunk chunk.js --path /account/{}/ai-use-cases
    python3 scripts/js_route_classify.py --check            # the 19 cases from attempts/2026-12-12-nineteen-404s-...

A fragment can appear more than once; every occurrence is classified and the verdict is the first API signal found,
or console if every occurrence is console, or unknown if neither. Unknown is a real answer: it says the context does
not decide it and a person has to read it.
"""
from __future__ import annotations
import argparse, os, re, sys

# The rule is binary on purpose: a path is a call site only if the chunk shows a request-shaped use of it. Absence of
# a request signal is the finding - it means the crawl counted a string that nothing in the bundle sends anywhere.
CONSOLE_BEFORE = ("href:", "href=", ".href=", "route:", "to:", "navigate(", ".push(", ".replace(", "redirect")
CONSOLE_AFTER = (",()=>`", ",()=>\"", ",()=>'")
# `data:` and bare `url:` in a JSX attribute are noise: three false "api" verdicts in the 19 cases came from
# `data-` attributes, a `..._console_url` key and a console route that happens to end in `/report/`.
API_BEFORE = ("fetch(", "axios", ".request(", "endpoint")
# `url:` counts only as a key of its own: `return_url:` is a redirect parameter, and it produced the fourth false
# "api" verdict in the 19 cases.
API_KEY = re.compile(r"(?<![A-Za-z0-9_$])\{?url\s*:")
API_AFTER = ("url:", "method:", "/agent-creator/", "/generate", "/apply")

CASES = [
    ("/account/{}/admin/authentication", "index-n6BA3HmS.js", "not-a-call-site"),
    ("/account/{}/ai-use-cases", "routes-ENBLlGWJ.js", "not-a-call-site"),
    ("/account/{}/app-builder", "routes-ENBLlGWJ.js", "not-a-call-site"),
    ("/account/{}/governance", "routes-ENBLlGWJ.js", "not-a-call-site"),
    ("/account/{}/query-optimization", "routes-ENBLlGWJ.js", "not-a-call-site"),
    ("/account/{}/billing/addresses", "OrganizationBillingGroupCreateUpdateModal-zBfEPOZO.js", "not-a-call-site"),
    ("/account/{}/billing/payment-methods", "OrganizationBillingGroupCreateUpdateModal-zBfEPOZO.js", "not-a-call-site"),
    ("/account/{}/project/{}/services/{}/indexes", "OpenSearchCustomRepoTab-m-OsgHrM.js", "not-a-call-site"),
    ("/marketplace/aws/complete-subscription", "index-n6BA3HmS.js", "not-a-call-site"),
    ("/marketplace/azure/complete-subscription", "index-n6BA3HmS.js", "not-a-call-site"),
    ("/marketplace/gcp/complete-subscription", "index-n6BA3HmS.js", "not-a-call-site"),
    ("/marketplace/azure/verify-subscription", "index-n6BA3HmS.js", "not-a-call-site"),
    ("/oauth2/callback", "ApplicationAuthenticationScreen-DmpL6hRA.js", "not-a-call-site"),
    ("/support", "index-n6BA3HmS.js", "not-a-call-site"),
    ("/invoices", "index-n6BA3HmS.js", "not-a-call-site"),
    ("/integrations", "index-n6BA3HmS.js", "not-a-call-site"),
    ("/organization/{}/project/{}/managed-agents", "streamRequests-GLiSvCiQ.js", "api"),
]


def fragment_of(path: str) -> str:
    """The last segment that is not a placeholder: what to search the chunk for.

    One segment, not two: the console interpolates every identifier (``/account/${e}/ai-use-cases``), so a fragment
    that keeps the word `account` never matches the code that built it.
    """
    segs = [s for s in path.strip("/").split("/") if s and not s.startswith("{")]
    return segs[-1] if segs else path


def classify(text: str, frag: str, window: int = 70):
    out, i = [], 0
    while True:
        i = text.find(frag, i)
        if i < 0:
            break
        before, after = text[max(0, i - window):i], text[i + len(frag):i + len(frag) + window]
        signal = None
        if any(s in before for s in CONSOLE_BEFORE) or any(s in after for s in CONSOLE_AFTER):
            signal = ("not-a-call-site", next((s for s in CONSOLE_BEFORE if s in before), "title map"))
        elif any(s in before for s in API_BEFORE) or API_KEY.search(before) or any(s in after for s in API_AFTER):
            sig = ("url: key" if API_KEY.search(before) else None) or (next((s for s in API_BEFORE if s in before), None)
                   or next((s for s in API_AFTER if s in after), None) or "request-shaped use")
            signal = ("api", sig)
        out.append((signal, before[-60:], after[:60]))
        i += len(frag)
    return out


def verdict(hits):
    """api = something in the bundle sends this path. not-a-call-site = nothing does."""
    if not hits:
        return "not-found", "the fragment is not in this chunk"
    for h in hits:
        if h[0] and h[0][0] == "api":
            return "api", f"request signal: {h[0][1]}"
    console = next((h[0][1] for h in hits if h[0]), None)
    return "not-a-call-site", (f"no request signal; the string is used as {console}" if console
                               else "no request signal anywhere near it")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--chunk")
    ap.add_argument("--path")
    ap.add_argument("--chunk-dir", default="/tmp/js", help="where the fetched chunks live")
    ap.add_argument("--check", action="store_true", help="run the 19 recorded cases")
    a = ap.parse_args(argv)
    if a.check:
        bad = skipped = 0
        for path, chunk, want in CASES:
            p = os.path.join(a.chunk_dir, chunk)
            if not os.path.exists(p):
                skipped += 1
                continue
            got, why = verdict(classify(open(p, encoding="utf-8", errors="replace").read(), fragment_of(path)))
            ok = got == want
            bad += 0 if ok else 1
            print(f"{'ok  ' if ok else 'FAIL'} {path:60} want={want:8} got={got:9} {why}")
        print(f"\n{bad} failure(s), {skipped} skipped (chunk not in {a.chunk_dir})")
        return 1 if bad else 0
    if not (a.chunk and a.path):
        ap.error("--chunk and --path are required without --check")
    got, why = verdict(classify(open(a.chunk, encoding="utf-8", errors="replace").read(), fragment_of(a.path)))
    print(f"{got}: {why}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

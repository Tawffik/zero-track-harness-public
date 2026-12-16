#!/usr/bin/env python3
"""Is the URL a techniques block cites actually the programme's policy page?

A block is only as good as the page it quotes. Three of the first twenty-seven blocks read the wrong URL: one 404, one
submission form with no rules on it, one security-practices page. This check makes that measurable instead of lucky.

For every programme with a `techniques` block it takes the cited URL, fetches it, and asks two questions:

  * does it resolve?  A transport error, a 4xx or a 5xx is DEAD.
  * does it carry rules text?  A page that is a form, a login wall, a marketing page or a security-practices overview is
    WRONG-SOURCE, however healthy its status code.

A page counts as carrying rules text when at least MIN_MARKERS of the rule markers below appear in its visible text and it
is at least MIN_CHARS long. The markers are the words a policy uses and a form does not: scope, eligibility, prohibition.

  python3 scripts/technique-source-check.py --repo .            # every programme with a block
  python3 scripts/technique-source-check.py --repo . --json      # machine-readable
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request

MIN_CHARS = 600
SHELL_MARKERS = ("__next_data__", "window.__", "<div id=\"root\"", "<div id=\"app\"", "loading", "enable javascript",
                 "you need to enable javascript")
MIN_MARKERS = 4
UA = "Mozilla/5.0 (compatible; technique-source-check/1)"

MARKERS = [
    "in scope", "out of scope", "out-of-scope", "scope", "prohibited", "not permitted", "must not", "do not",
    "eligible", "bounty", "reward", "vulnerability", "disclosure", "rate limit", "rate-limit",
    "requests per second", "testing", "researcher", "report",
]


def visible_text(html):
    html = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", html)
    text = re.sub(r"(?s)<[^>]+>", " ", html)
    text = (text.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
                .replace("&#39;", "'").replace("&quot;", '"'))
    return re.sub(r"\s+", " ", text).strip()


def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read(600000)
        charset = r.headers.get_content_charset() or "utf-8"
        return r.status, raw.decode(charset, "replace")


def judge(url, evidence=None):
    if not url:
        return "UNREAD", "no source URL recorded", 0, 0
    try:
        status, body = fetch(url)
    except urllib.error.HTTPError as e:
        return "DEAD", "HTTP %s" % e.code, 0, 0
    except Exception as e:
        return "DEAD", "%s: %s" % (type(e).__name__, str(e)[:80]), 0, 0
    if status >= 400:
        return "DEAD", "HTTP %s" % status, 0, 0
    text = visible_text(body).lower()
    hits = sorted({m for m in MARKERS if m in text})
    if len(text) < MIN_CHARS and any(m in body.lower() for m in SHELL_MARKERS):
        # The server sent an app shell: the rules are rendered by JavaScript in the page. Fetching cannot judge it, and
        # calling that WRONG-SOURCE would be a false accusation against a page a browser reads fine.
        if evidence and os.path.isfile(evidence):
            etext = visible_text(open(evidence, encoding="utf-8", errors="ignore").read()).lower()
            ehits = sorted({m for m in MARKERS if m in etext})
            if len(etext) >= MIN_CHARS and len(ehits) >= MIN_MARKERS:
                return "OK-EVIDENCE", "%d characters of saved page text, %d rule markers" % (len(etext), len(ehits)), len(etext), len(ehits)
            return "SHELL-UNJUDGED", "JavaScript shell and no saved page text to judge it by", len(text), len(hits)
        return "SHELL-UNJUDGED", "JavaScript shell: needs a browser read, and no saved page text was given", len(text), len(hits)
    if len(text) < MIN_CHARS:
        if evidence and os.path.isfile(evidence):
            etext = visible_text(open(evidence, encoding="utf-8", errors="ignore").read()).lower()
            ehits = sorted({m for m in MARKERS if m in etext})
            if len(etext) >= MIN_CHARS and len(ehits) >= MIN_MARKERS:
                return "OK-EVIDENCE", "%d characters of saved page text, %d rule markers" % (len(etext), len(ehits)), len(etext), len(ehits)
        if any(f in body.lower() for f in ("<form", "submit", "sign in", "log in")):
            return "WRONG-SOURCE", "a submission form or sign-in page, not a policy (%d characters)" % len(text), len(text), len(hits)
        return "SHELL-UNJUDGED", "only %d characters of visible text: an unrendered shell, so this check cannot judge it" % len(text), len(text), len(hits)
    if len(hits) < MIN_MARKERS:
        return "WRONG-SOURCE", "only %d rule markers on the page (%s)" % (len(hits), ", ".join(hits[:6]) or "none"), len(text), len(hits)
    return "OK", "%d characters, %d rule markers" % (len(text), len(hits)), len(text), len(hits)


def programmes(repo):
    base = os.path.join(repo, "programmes")
    if not os.path.isdir(base):
        return []
    return sorted(d for d in os.listdir(base)
                  if os.path.isdir(os.path.join(base, d)) and not d.startswith("_"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", default=".")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--evidence-dir", default=None,
                    help="directory of saved page text named <slug>.txt, used to judge pages that only render in a browser. "
                         "Defaults to <repo>/_shared/technique-evidence")
    a = ap.parse_args(argv)
    evdir = a.evidence_dir or os.path.join(a.repo, "_shared", "technique-evidence")
    if not os.path.isdir(evdir):
        evdir = None
    rows, counts = [], {}
    for slug in programmes(a.repo):
        path = os.path.join(a.repo, "programmes", slug, "scope.json")
        if not os.path.isfile(path):
            continue
        try:
            scope = json.load(open(path))
        except Exception:
            rows.append({"slug": slug, "verdict": "UNREADABLE", "why": "scope.json is not JSON", "url": ""})
            counts["UNREADABLE"] = counts.get("UNREADABLE", 0) + 1
            continue
        block = scope.get("techniques")
        if not isinstance(block, dict):
            rows.append({"slug": slug, "verdict": "NO-BLOCK", "why": "no techniques block, so nothing is claimed to be read", "url": ""})
            counts["NO-BLOCK"] = counts.get("NO-BLOCK", 0) + 1
            continue
        url = (block.get("source") or {}).get("url") or ""
        evidence = os.path.join(evdir, slug + ".txt") if evdir else None
        verdict, why, chars, marks = judge(url, evidence)
        rows.append({"slug": slug, "verdict": verdict, "why": why, "url": url, "chars": chars, "markers": marks})
        counts[verdict] = counts.get(verdict, 0) + 1
    if a.json:
        print(json.dumps({"counts": counts, "rows": rows}, indent=2))
    else:
        for r in rows:
            if r["verdict"] in ("OK", "OK-EVIDENCE", "NO-BLOCK"):
                continue
            print("%-14s %-14s %s  %s" % (r["verdict"], r["slug"], r["url"] or "-", r["why"]))
        print()
        total = sum(v for k, v in counts.items() if k != "NO-BLOCK")
        print("programmes with a block: %d   OK: %d   OK-EVIDENCE: %d   SHELL-UNJUDGED: %d   DEAD: %d   WRONG-SOURCE: %d   UNREAD: %d"
              % (total, counts.get("OK", 0), counts.get("OK-EVIDENCE", 0), counts.get("SHELL-UNJUDGED", 0),
                 counts.get("DEAD", 0), counts.get("WRONG-SOURCE", 0), counts.get("UNREAD", 0)))
        print("programmes with no block: %d" % counts.get("NO-BLOCK", 0))
    return 0


if __name__ == "__main__":
    sys.exit(main())

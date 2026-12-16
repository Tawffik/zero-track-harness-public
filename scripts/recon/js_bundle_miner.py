#!/usr/bin/env python3
"""js-bundle-miner - endpoints, parameters and GraphQL operation names out of a JS bundle.

The caller does the fetching, so every request goes through the scope gate and the rate limiter.
Emits one JSON object per finding with the source URL.
"""
from __future__ import annotations
import argparse, json, re, sys

ABS = re.compile(r"https?://[A-Za-z0-9._~:/?#\[\]@!$&'()*+,;=%-]{6,200}")
ROOT = re.compile(r"""["'`](/[A-Za-z0-9_\-][A-Za-z0-9_\-./]{1,120})["'`]""")
PARAM_Q = re.compile(r"[?&]([A-Za-z_][A-Za-z0-9_]{1,40})=")
PARAM_SET = re.compile(r"""(?:searchParams|params|query|data|body)\s*(?:\.set|\[)\s*\(?\s*["']([A-Za-z_][A-Za-z0-9_]{1,40})["']""")
GQL = re.compile(r"\b(query|mutation|subscription)\s+([A-Za-z_][A-Za-z0-9_]{2,60})")
GQL_OP = re.compile(r"""operationName["']?\s*[:=]\s*["']([A-Za-z_][A-Za-z0-9_]{2,60})["']""")
NOISE = re.compile(r"\.(png|jpe?g|gif|svg|woff2?|ttf|eot|ico|css|map)$", re.I)


def mine(text, source):
    seen, out = set(), []

    def add(kind, value):
        key = (kind, value)
        if key in seen or len(value) > 200:
            return
        seen.add(key)
        out.append({"kind": kind, "value": value, "source": source})

    for m in ABS.findall(text):
        add("url", m.rstrip(".,;\\"))
    for m in ROOT.findall(text):
        if not NOISE.search(m):
            add("path", m)
    for m in PARAM_Q.findall(text):
        add("param", m)
    for m in PARAM_SET.findall(text):
        add("param", m)
    for kind, name in GQL.findall(text):
        add("gqlop", "%s:%s" % (kind, name))
    for m in GQL_OP.findall(text):
        add("gqlop", "operation:%s" % m)
    if re.search(r"['\"`]/?(?:api/)?graphql\b", text):
        add("gqlendpoint", "graphql")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="stdin")
    ap.add_argument("--file", default="")
    a = ap.parse_args(argv)
    text = open(a.file, encoding="utf-8", errors="replace").read() if a.file else sys.stdin.read()
    for row in mine(text, a.source):
        print(json.dumps(row))
    return 0


if __name__ == "__main__":
    sys.exit(main())

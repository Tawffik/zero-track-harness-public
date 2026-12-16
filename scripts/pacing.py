"""pacing - the one place a stage asks how fast it may send.

His decision, 2026-12-12 08:06 EET: 2 seconds between requests to any host by default, and a per-programme entry only
where that programme's own page publishes a rate. The data lives in one file, `_shared/PACING.json` in
`bounty-targets`; this module is how a stage reads it, so no stage carries its own number.

    from pacing import seconds
    gap = seconds("okx")            # 2.0
    gap = seconds()                 # 2.0, the default

Resolution order for the file: `--pacing PATH`, then `$ZT_PACING`, then `_shared/PACING.json` under the working
directory, then `../bounty-targets/_shared/PACING.json`. A stage that finds no file does not fall back to a number it
invented: it uses the default 2.0 s and `source` says the file was not found, so the gap between "paced by the rule"
and "paced by a constant" is visible in the run record rather than hidden.
"""
from __future__ import annotations

import json
import os

DEFAULT_SECONDS = 2.0
HERE = os.path.dirname(os.path.abspath(__file__))
ROOTS = (
    os.path.abspath(os.path.join(HERE, "..")),           # this repo
    os.path.abspath(os.path.join(HERE, "..", "..", "bounty-targets")),  # the repo that owns the data
)
CANDIDATES = tuple(os.path.join(r, "_shared", "PACING.json") for r in ROOTS) + (
    os.path.join("_shared", "PACING.json"),
    os.path.join("..", "bounty-targets", "_shared", "PACING.json"),
)


def find(explicit=None):
    if explicit:
        return explicit if os.path.isfile(explicit) else None
    env = os.environ.get("ZT_PACING")
    if env:
        return env if os.path.isfile(env) else None
    for c in CANDIDATES:
        if os.path.isfile(c):
            return c
    return None


def load(explicit=None):
    path = find(explicit)
    if not path:
        return {"schema": "missing", "default": {"seconds_between_requests": DEFAULT_SECONDS}, "programmes": []}
    try:
        return json.load(open(path, encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"schema": "unreadable", "default": {"seconds_between_requests": DEFAULT_SECONDS}, "programmes": []}


def seconds(programme=None, explicit=None):
    """The interval to wait before the next request, in seconds, and where it came from."""
    doc = load(explicit)
    default = float((doc.get("default") or {}).get("seconds_between_requests") or DEFAULT_SECONDS)
    if programme:
        for p in doc.get("programmes") or []:
            if p.get("slug") == programme:
                published = p.get("published_max_requests_per_second")
                effective = float(p.get("effective_seconds_between_requests") or default)
                if published:
                    # the page's ceiling is a permission, never a requirement: never send faster than the default
                    effective = max(effective, 1.0 / float(published), default)
                return effective
    return default


def decision(programme=None, explicit=None):
    """The same answer with its source, for a run record that has to show what it was paced by."""
    doc = load(explicit)
    path = find(explicit)
    default = float((doc.get("default") or {}).get("seconds_between_requests") or DEFAULT_SECONDS)
    for p in doc.get("programmes") or []:
        if programme and p.get("slug") == programme:
            return {"seconds": seconds(programme, explicit),
                    "source": ("PACING.json entry for %s (published %s/s)"
                               % (programme, p.get("published_max_requests_per_second"))),
                    "file": path or "not found, default used"}
    if not path:
        return {"seconds": default, "source": "no PACING.json found: the 2.0 s fallback, not the rule",
                "file": "not found"}
    return {"seconds": default, "source": "PACING.json default", "file": path}


if __name__ == "__main__":
    import sys
    prog = sys.argv[1] if len(sys.argv) > 1 else None
    print(json.dumps(decision(prog), indent=1))

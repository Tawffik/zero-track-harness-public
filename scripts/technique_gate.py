#!/usr/bin/env python3
"""Technique gate: what a programme's own page allows, enforced by the stage.

The authority is the programme page, read live and dated, and written into the programme's
`scope.json` as a `techniques` block. This module is the only thing a stage asks before it
sends. Two properties matter more than the rest:

  * fail closed. A scope record with no `techniques` block allows one paced request per row
    and refuses everything else by name, because a page that was never read authorises
    nothing beyond reading.
  * default deny. A technique the page does not name is refused, not assumed allowed.

Usage as a library:

    import technique_gate as gate
    scope = gate.load("programmes/cloudinary/scope.json")
    d = gate.decide(scope, stage="mutation", technique="payload_fuzz")
    if not d["allow"]:
        raise SystemExit("refused %s: %s" % (d["rule_id"], d["reason"]))
    pacing = gate.pacing(scope)          # seconds between requests, and where that number came from

Usage from a shell, which is also how a stage wrapper should call it:

    python3 scripts/technique_gate.py --scope programmes/cloudinary/scope.json \
        --stage mutation --technique payload_fuzz
    # exit 0 allowed, 3 refused (the reason is printed as JSON on stdout)
"""
import argparse
import datetime
import json
import sys

SCHEMA = 1
ESTATE_PACING_SECONDS = 2.0


def load(path):
    with open(path) as f:
        return json.load(f)


def _norm(value):
    return str(value or "").strip().lower().replace("-", "_").replace(" ", "_")


def _block(scope):
    block = scope.get("techniques")
    if isinstance(block, dict):
        return block
    return None



def _windows(block):
    """Blackout windows, freezes and testing pauses published on the page.

    A window is {"start": ISO 8601, "end": ISO 8601, "timezone": optional IANA name,
    "quote": the page's own words, "source": the page it was read from}. Naive start/end are
    read in the named timezone; an offset on either timestamp wins over the timezone field.
    """
    w = (block or {}).get("blackout_windows") or []
    return [x for x in w if isinstance(x, dict)]


def _parse(ts, tzname):
    if not ts:
        return None
    text = str(ts).strip().replace("Z", "+00:00")
    try:
        dt = datetime.datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        if tzname:
            try:
                from zoneinfo import ZoneInfo
                dt = dt.replace(tzinfo=ZoneInfo(tzname))
            except Exception:
                dt = dt.replace(tzinfo=datetime.timezone.utc)
        else:
            dt = dt.replace(tzinfo=datetime.timezone.utc)
    return dt


def open_window(block, now=None):
    """The window that covers `now` (default: the real clock), or None.

    A window with no end is treated as open from its start onward: a page that says testing is
    paused without saying until when has not authorised anything, so the refusal stands.
    """
    now = now or datetime.datetime.now(datetime.timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=datetime.timezone.utc)
    for w in _windows(block):
        start = _parse(w.get("start"), w.get("timezone"))
        end = _parse(w.get("end"), w.get("timezone"))
        if start is None:
            continue
        if now < start:
            continue
        if end is not None and now >= end:
            continue
        return w
    return None


def _window_refusal(block, w, now):
    src = w.get("source") or ((block or {}).get("source") or {}).get("url", "")
    span = "%s to %s" % (w.get("start"), w.get("end") or "no stated end")
    if w.get("timezone"):
        span += " (%s)" % w["timezone"]
    return {"allow": False, "rule_id": "BLACKOUT-WINDOW", "source": src,
            "window": {"start": w.get("start"), "end": w.get("end"), "timezone": w.get("timezone")},
            "reason": "a published window is open, %s: %s"
                      % (span, w.get("quote") or "the page pauses testing during this window")}

def decide(scope, stage, technique, requests_in_cell=1, now=None):
    """Return {"allow": bool, "rule_id": str, "reason": str, "source": str}."""
    t, st = _norm(technique), _norm(stage)
    block = _block(scope)
    _w = open_window(block, now)
    if _w is not None:
        return _window_refusal(block, _w, now)
    if block is None:
        if t == "single_request" and int(requests_in_cell) <= 1:
            return {"allow": True, "rule_id": "NO-BLOCK-ALLOW-01", "source": "default",
                    "reason": "no techniques block in scope.json: the page was not read, "
                              "so only one paced request per row is allowed"}
        return {"allow": False, "rule_id": "NO-BLOCK-REFUSE-01", "source": "default",
                "reason": "no techniques block in scope.json: the programme page was not read, "
                          "so %s is refused rather than assumed allowed" % t}

    if int(block.get("schema", 0)) != SCHEMA:
        return {"allow": False, "rule_id": "SCHEMA-UNKNOWN", "source": "record",
                "reason": "techniques block schema %r is not %d; the gate refuses a shape it "
                          "does not understand" % (block.get("schema"), SCHEMA)}

    source = (block.get("source") or {}).get("url", "")
    sr = (block.get("stage_rules") or {}).get(st)
    if isinstance(sr, dict) and sr.get("allowed") is False:
        return {"allow": False, "rule_id": sr.get("rule", "STAGE-REFUSED"), "source": source,
                "reason": sr.get("reason", "this stage is refused by the programme's own rules")}

    for p in block.get("prohibited") or []:
        if _norm(p.get("technique")) != t:
            continue
        applies = [_norm(a) for a in (p.get("applies_to") or [])]
        if applies and st not in applies:
            continue
        return {"allow": False, "rule_id": p.get("id", "T-PROH"), "source": source,
                "reason": "prohibited on the page: %s" % (p.get("quote") or p.get("technique"))}

    for a in block.get("allowed") or []:
        if _norm(a.get("technique")) != t:
            continue
        cap = a.get("max_requests_per_cell")
        if cap is not None and int(requests_in_cell) > int(cap):
            return {"allow": False, "rule_id": a.get("id", "T-ALLOW"), "source": source,
                    "reason": "%s is capped at %s requests per cell; %s were asked for"
                              % (t, cap, requests_in_cell)}
        return {"allow": True, "rule_id": a.get("id", "T-ALLOW"), "source": source,
                "reason": "named on the page as allowed"}

    return {"allow": False, "rule_id": "DEFAULT-DENY", "source": source,
            "reason": "%s is not named on the page, so it is refused rather than assumed allowed" % t}


def stage_allowed(scope, stage, now=None):
    st = _norm(stage)
    block = _block(scope)
    _w = open_window(block, now)
    if _w is not None:
        return _window_refusal(block, _w, now)
    if block is None:
        return {"allow": True, "rule_id": "NO-BLOCK-STAGE-01", "source": "default",
                "reason": "no techniques block: the stage may read, one paced request per row"}
    sr = (block.get("stage_rules") or {}).get(st)
    if isinstance(sr, dict) and sr.get("allowed") is False:
        return {"allow": False, "rule_id": sr.get("rule", "STAGE-REFUSED"),
                "source": (block.get("source") or {}).get("url", ""),
                "reason": sr.get("reason", "this stage is refused by the programme's own rules")}
    return {"allow": True, "rule_id": "STAGE-OK", "source": (block.get("source") or {}).get("url", ""),
            "reason": "no rule on the page refuses this stage"}


def pacing(scope):
    """Seconds between requests, and where the number came from."""
    rate = ((_block(scope) or {}).get("rate") or {})
    rps = rate.get("max_requests_per_second")
    if rps:
        page_seconds = 1.0 / float(rps)
        # A published ceiling is a permission, not an instruction (2026-12-12). okx says "Please limit your requests to
        # 5 requests per second", which is faster than the estate's 2 s; reading that as the pacing would have made a
        # page's allowance speed us up past our own norm. The slower of the two always applies, so our default wins
        # whenever the programme allows more and the page's interval wins only when the page is stricter than we are.
        if page_seconds < ESTATE_PACING_SECONDS:
            return {"seconds": ESTATE_PACING_SECONDS, "source": "estate default",
                    "rule_id": rate.get("id", "RATE-PAGE"),
                    "note": "the programme allows %s requests per second, which is faster than the estate's %s s; the "
                            "slower of the two applies" % (rps, ESTATE_PACING_SECONDS)}
        return {"seconds": page_seconds, "source": "page",
                "rule_id": rate.get("id", "RATE-PAGE"),
                "note": "ceiling published by the programme: %s requests per second, stricter than the estate's %s s"
                        % (rps, ESTATE_PACING_SECONDS)}
    return {"seconds": ESTATE_PACING_SECONDS, "source": "estate default",
            "rule_id": rate.get("id", "RATE-NONE-PUBLISHED"),
            "note": rate.get("note") or "the programme publishes no rate ceiling; the estate's 2 s pacing applies"}


def state_change_allowed(scope):
    sc = ((_block(scope) or {}).get("state_change") or {})
    if sc.get("allowed") is True:
        return {"allow": True, "rule_id": sc.get("id", "STATE-ALLOWED"), "reason": sc.get("quote", "")}
    return {"allow": False, "rule_id": sc.get("id", "STATE-REFUSED"),
            "reason": sc.get("quote") or "no rule on the page permits changing state, so nothing changes state"}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--scope", required=True)
    ap.add_argument("--stage", required=True)
    ap.add_argument("--technique", default="single_request")
    ap.add_argument("--requests-in-cell", type=int, default=1)
    ap.add_argument("--now", default=None,
                    help="ISO 8601 instant to judge windows against; defaults to the real clock")
    a = ap.parse_args(argv)
    now = _parse(a.now, "UTC") if a.now else None
    d = decide(load(a.scope), a.stage, a.technique, a.requests_in_cell, now=now)
    print(json.dumps(d, indent=2))
    return 0 if d["allow"] else 3


if __name__ == "__main__":
    sys.exit(main())

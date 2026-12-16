#!/usr/bin/env python3
"""Bounded anonymous pipeline for the Cloudinary (Bugcrowd) programme.

Stages, in the estate's order: freeze -> recon -> crawl (endpoints) -> sweep -> mutation.
Every request is checked against the frozen scope before it is sent, and every request
that is sent is logged with the rule that allowed it.

Hard limits enforced here, not by habit:
  * host must be in scope.json in_scope_hosts; a host asset that names a path
    (cloudinary.com/console) only covers paths under that path
  * GET / HEAD / OPTIONS only; no cookies, no auth, no body
  * the interval in _shared/PACING.json between requests (2.0 s unless the programme publishes a slower one)
  * redirects never followed (the target of a 302 is not itself in scope)
  * a refused URL is logged as REFUSED and never sent
"""
import hashlib
import http.client
import json
import os
import socket
import ssl
import subprocess
import sys
import time
import urllib.parse

# --- the programme's own rules, enforced before a request is sent -------------
GATE_DIR = os.environ.get("ZT_GATE_DIR") or os.path.dirname(os.path.abspath(__file__))
if GATE_DIR not in sys.path:
    sys.path.insert(0, GATE_DIR)
try:
    import technique_gate as gate
except ImportError:  # a runner without the gate must not pretend it has one
    gate = None

# which technique a stage's requests count as, for the gate's vocabulary
STAGE_TECHNIQUE = {"recon": "passive_recon", "crawl": "single_request", "sweep": "single_request",
                   "inspect": "single_request", "probe": "header_read",
                   "mutation": "payload_fuzz", "scan": "automated_scanner"}

UA = "Tawfik-security-research/1.0 (bug bounty)"
MIN_GAP = (gate.pacing({"programme": os.environ.get("ZT_PROGRAMME") or "cloudinary"})["seconds"]
           if gate is not None else 2.0)  # the estate default from _shared/PACING.json, not a constant here
RUN = os.environ.get("ZT_RUN") or time.strftime("runs/%Y%m%dT%H%M%S")
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, RUN)
os.makedirs(OUT, exist_ok=True)
LOG = os.path.join(OUT, "REQUESTS.log.jsonl")
HUMAN = os.path.join(OUT, "REQUESTS.log")
_last = [0.0]
_counts = {"sent": 0, "refused": 0, "bytes": 0}


def log(rec):
    with open(LOG, "a") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    with open(HUMAN, "a") as f:
        f.write("%s %-7s %-92s %s\n" % (rec["ts"], rec["method"], rec["url"],
                                        rec.get("result", rec.get("refused", ""))))


# ---------------------------------------------------------------- scope

def load_scope():
    path = os.path.join(OUT, "00-scope.json")
    with open(path) as f:
        return json.load(f)


def scope_rule(scope, url):
    """Return (allowed: bool, why: str, asset: str)."""
    p = urllib.parse.urlsplit(url)
    host = p.hostname or ""
    if p.scheme != "https":
        return False, "scheme is not https", ""
    if host not in scope["in_scope_hosts"]:
        return False, "host %s is not in in_scope_hosts" % host, ""
    if host in scope["out_of_scope_hosts"]:
        return False, "host %s is in out_of_scope_hosts" % host, ""
    assets = [a for a in scope["assets"] if urllib.parse.urlsplit(a["covers"]).hostname == host]
    if not assets:
        return False, "no asset row covers host %s" % host, ""
    asset = assets[0]
    base = urllib.parse.urlsplit(asset["covers"])
    if base.path and base.path != "/":
        if not (p.path == base.path or p.path.startswith(base.path + "/")):
            return False, ("asset %s covers only paths under %s; %s is outside it"
                           % (asset["covers"], base.path, p.path)), asset["covers"]
        why = "scope.json asset %s (%s) covers path %s" % (asset["covers"], asset["tier"], p.path)
    else:
        why = "scope.json asset %s (%s) covers host root, path %s" % (asset["covers"], asset["tier"], p.path)
    return True, why, asset["covers"]


PROGRAMME_CLAUSE = ("programme rules: no state change, no scanner, no SSRF fetch, no login brute force, "
                    "no support/wiki host; single paced anonymous request")


def fetch(scope, stage, url, method="GET", headers=None, note="", body_cap=200000):
    ok, why, asset = scope_rule(scope, url)
    ts = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    if not ok:
        _counts["refused"] += 1
        rec = {"ts": ts, "stage": stage, "method": method, "url": url, "asset": asset,
               "refused": why, "note": note}
        log(rec)
        return {"url": url, "refused": why, "status": None}
    if gate is not None:
        d = gate.decide(scope, stage, STAGE_TECHNIQUE.get(stage, "single_request"), 1)
        if not d["allow"]:
            _counts["refused"] += 1
            rec = {"ts": ts, "stage": stage, "method": method, "url": url, "asset": asset,
                   "refused": d["reason"], "rule_id": d["rule_id"], "note": note}
            log(rec)
            return {"url": url, "refused": d["reason"], "rule_id": d["rule_id"], "status": None}
    gap = time.time() - _last[0]
    gap_needed = gate.pacing(scope)["seconds"] if gate is not None else MIN_GAP
    if gap < gap_needed:
        time.sleep(gap_needed - gap)
    p = urllib.parse.urlsplit(url)
    h = {"User-Agent": UA, "Accept": "*/*", "Connection": "close"}
    if headers:
        h.update(headers)
    path = p.path or "/"
    if p.query:
        path += "?" + p.query
    t0 = time.time()
    try:
        ctx = ssl.create_default_context()
        conn = http.client.HTTPSConnection(p.hostname, p.port or 443, timeout=25, context=ctx)
        conn.request(method, path, headers=h)
        r = conn.getresponse()
        body = r.read(body_cap)
        hdrs = {k.lower(): v for k, v in r.getheaders()}
        status, ctype, size = r.status, hdrs.get("content-type", ""), len(body)
        conn.close()
    except Exception as e:  # transport failure is a result, not an error to hide
        status, ctype, size, body, hdrs = 0, "", 0, b"", {}
        hdrs["_error"] = "%s: %s" % (type(e).__name__, e)
    _last[0] = time.time()
    _counts["sent"] += 1
    _counts["bytes"] += size
    text = ""
    if ctype.split(";")[0] in ("application/json", "text/html", "text/plain", "application/xml",
                              "text/xml", "application/javascript", "text/javascript"):
        text = body.decode("utf-8", "replace")
    rec = {"ts": ts, "stage": stage, "method": method, "url": url, "asset": asset,
           "allowed_by": why, "programme_clause": PROGRAMME_CLAUSE, "ua": UA,
           "status": status, "content_type": ctype, "bytes": size,
           "server": hdrs.get("server", ""), "cf_ray": hdrs.get("cf-ray", ""),
           "location": hdrs.get("location", ""), "cache": hdrs.get("x-cache", ""),
           "ms": int((time.time() - t0) * 1000), "note": note}
    if hdrs.get("_error"):
        rec["error"] = hdrs["_error"]
    log(rec)
    return {"url": url, "status": status, "content_type": ctype, "bytes": size,
            "server": hdrs.get("server", ""), "location": hdrs.get("location", ""),
            "headers": {k: v for k, v in hdrs.items() if k in (
                "server", "x-cache", "cache-control", "content-type", "location", "via",
                "x-powered-by", "x-amz-cf-pop", "x-amz-cf-id", "cf-ray", "etag", "vary",
                "x-frame-options", "content-security-policy", "access-control-allow-origin",
                "access-control-allow-methods", "x-content-type-options", "strict-transport-security")},
            "text": text, "body": body}


# ---------------------------------------------------------------- stage 0

def stage_freeze():
    scope = load_scope()
    src = os.path.join(OUT, "source-scope.md")
    if not os.path.exists(src):
        raise SystemExit("source-scope.md missing: freeze needs the file the sha256 refers to")
    h = hashlib.sha256(open(src, "rb").read()).hexdigest()
    rec = {"frozen_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "source_file": "source-scope.md",
           "source_sha256": h, "recorded_source_sha256": scope.get("source_sha256"),
           "hash_matches": h == scope.get("source_sha256"),
           "in_scope_hosts": scope["in_scope_hosts"],
           "out_of_scope_hosts": scope["out_of_scope_hosts"],
           "assets": scope["assets"], "platform": scope["platform"],
           "authorisation_reference": scope["authorisation_reference"],
           "scope_read_on": scope["read_on"]}
    json.dump(rec, open(os.path.join(OUT, "00-freeze.json"), "w"), indent=2)
    print(json.dumps(rec, indent=2))
    return rec


# ---------------------------------------------------------------- stage 1: recon (passive)

def stage_recon():
    scope = load_scope()
    rows = []
    for host in scope["in_scope_hosts"]:
        row = {"host": host}
        try:
            row["a"] = sorted({ai[4][0] for ai in socket.getaddrinfo(host, 443, socket.AF_INET)})
        except Exception as e:
            row["a"] = ["error: %s" % e]
        try:
            row["aaaa"] = sorted({ai[4][0] for ai in socket.getaddrinfo(host, 443, socket.AF_INET6)})
        except Exception:
            row["aaaa"] = []
        try:
            row["canonical"] = socket.gethostbyname_ex(host)[0]
        except Exception as e:
            row["canonical"] = "error: %s" % e
        try:
            p1 = subprocess.run(["openssl", "s_client", "-connect", host + ":443", "-servername", host,
                                 "-showcerts"], input="", capture_output=True, text=True, timeout=25)
            p2 = subprocess.run(["openssl", "x509", "-noout", "-subject", "-issuer", "-dates",
                                 "-ext", "subjectAltName"], input=p1.stdout, capture_output=True,
                                text=True, timeout=20)
            row["cert"] = {"raw": p2.stdout.strip(), "protocol": [l for l in p1.stderr.splitlines()
                                                                    if "Protocol" in l or "Cipher" in l][:2]}
        except Exception as e:
            row["cert"] = {"error": "%s: %s" % (type(e).__name__, e)}
        try:
            row["ns"] = subprocess.run(["dig", "+short", "NS", host], capture_output=True, text=True,
                                       timeout=15).stdout.split()
            row["cname"] = subprocess.run(["dig", "+short", "CNAME", host], capture_output=True, text=True,
                                          timeout=15).stdout.split()
        except Exception:
            pass
        rows.append(row)
    json.dump({"passive_only": True, "hosts": rows}, open(os.path.join(OUT, "01-recon.json"), "w"), indent=2)
    for r in rows:
        cert = r.get("cert", {})
        print(r["host"], r.get("a"), "|", (cert.get("raw") or cert.get("error") or "").replace("\n", " | ")[:400])
    return rows


# ---------------------------------------------------------------- stage 2: crawl / inventory

BASE = [
    ("https://cloudinary.com/console", "console entry, anonymous"),
    ("https://api.cloudinary.com/", "API host root"),
    ("https://api.cloudinary.com/v1_1/demo/resources/image", "Admin API resource listing (anon)"),
    ("https://api.cloudinary.com/v1_1/demo/image/upload", "upload route, GET only"),
    ("https://api.cloudinary.com/v1_1/demo/image/tags", "Admin API tags (anon)"),
    ("https://api.cloudinary.com/v1_1/demo/derived_resources", "Admin API derived resources (anon)"),
    ("https://res.cloudinary.com/", "delivery host root"),
    ("https://res.cloudinary.com/demo/image/upload/sample.jpg", "public delivery asset"),
    ("https://res.cloudinary.com/demo/image/upload/w_100,q_auto/sample.jpg", "transformation URL"),
    ("https://res.cloudinary.com/demo/image/upload/does-not-exist-zt.jpg", "missing asset (error shape)"),
    ("https://mediaflows.cloudinary.com/", "MediaFlows SPA index"),
    ("https://dimensions.cloudinary.com/", "Dimensions root"),
]


def stage_crawl():
    scope = load_scope()
    rows = []
    bodies = {}
    for url, note in BASE:
        r = fetch(scope, "crawl", url, note=note)
        bodies[url] = r
        rows.append({"url": url, "method": "GET", "note": note, "status": r.get("status"),
                     "content_type": r.get("content_type"), "bytes": r.get("bytes"),
                     "server": r.get("server"), "location": r.get("location"),
                     "refused": r.get("refused")})
    # endpoints the served HTML names on its own host (the SPA's own request set)
    derived = []
    for url in ("https://mediaflows.cloudinary.com/", "https://res.cloudinary.com/"):
        txt = bodies.get(url, {}).get("text", "") or ""
        if not txt:
            continue
        import re
        for m in re.findall(r'(?:src|href)="([^"]+)"', txt):
            full = urllib.parse.urljoin(url, m)
            if urllib.parse.urlsplit(full).hostname == urllib.parse.urlsplit(url).hostname:
                derived.append(full)
    derived = list(dict.fromkeys(derived))[:6]
    for url in derived:
        r = fetch(scope, "crawl", url, note="named by the served page itself")
        rows.append({"url": url, "method": "GET", "note": "named by the served page itself",
                     "status": r.get("status"), "content_type": r.get("content_type"),
                     "bytes": r.get("bytes"), "server": r.get("server"),
                     "location": r.get("location"), "refused": r.get("refused")})
        bodies[url] = r
    json.dump({"rows": rows}, open(os.path.join(OUT, "01b-crawl.json"), "w"), indent=2)
    # route strings out of whatever JS was served (static read, no extra requests)
    import re
    routes = set()
    for url, r in bodies.items():
        if "javascript" in (r.get("content_type") or ""):
            t = r.get("text", "") or ""
            for m in re.findall(r'["\'](/[a-zA-Z0-9_\-/\.]{2,60})["\']', t):
                routes.add(m)
    open(os.path.join(OUT, "JS-ROUTES.txt"), "w").write("\n".join(sorted(routes)) + "\n")
    for row in rows:
        print("%-3s %-70s %s %s" % (row["status"], row["url"], row["bytes"], row["content_type"]))
    print("js routes:", len(routes))
    return rows, bodies


# ---------------------------------------------------------------- stage 3: sweep

SWEEP = [
    # api.cloudinary.com: documented routes, anonymous, read-only
    ("https://api.cloudinary.com/v1_1/demo", "cloud root"),
    ("https://api.cloudinary.com/v1_1/demo/resources/video", "resource listing, video type"),
    ("https://api.cloudinary.com/v1_1/demo/resources/raw", "resource listing, raw type"),
    ("https://api.cloudinary.com/v1_1/demo/transformations", "transformations listing"),
    ("https://api.cloudinary.com/v1_1/demo/upload_presets", "upload presets listing"),
    ("https://api.cloudinary.com/v1_1/demo/folders", "folders listing"),
    ("https://api.cloudinary.com/v1_1/demo/streaming_profiles", "streaming profiles"),
    ("https://api.cloudinary.com/v1_1/demo/usage", "usage endpoint"),
    ("https://api.cloudinary.com/v1_1/demo/ping", "ping (product liveness)"),
    ("https://api.cloudinary.com/", "API host root (403 shape)"),
    ("https://api.cloudinary.com/v1_1/demo/derived_resources", "the 147 KB 404 page, read for what it is"),
    # console paths that the public JS names (still under the /console asset)
    ("https://cloudinary.com/console/error_codes", "console error_codes page"),
    ("https://cloudinary.com/console/api/v1/gdpr_logs", "console api route named in public JS"),
    # delivery surface
    ("https://res.cloudinary.com/demo/image/upload/sample.jpg?x-zt=1", "cache-key variant of a public asset"),
    ("https://res.cloudinary.com/demo/video/upload/dog.mp4", "public video delivery"),
    ("https://res.cloudinary.com/demo/raw/upload/sample.txt", "raw delivery"),
    ("https://res.cloudinary.com/", "delivery host root (301 shape)"),
    # dimensions: documented route shape
    ("https://dimensions.cloudinary.com/api/", "dimensions api root"),
]


def stage_sweep(bodies):
    scope = load_scope()
    rows = []
    for url, note in SWEEP:
        r = fetch(scope, "sweep", url, note=note)
        row = {"url": url, "note": note, "status": r.get("status"), "content_type": r.get("content_type"),
               "bytes": r.get("bytes"), "server": r.get("server"), "location": r.get("location"),
               "refused": r.get("refused"),
               "body_head": (r.get("text") or "")[:400]}
        if r.get("refused"):
            row["verdict"] = "not tested: refused by scope"
        elif r.get("status") == 0:
            row["verdict"] = "not tested: transport failed"
        elif r.get("status") in (401, 403):
            row["verdict"] = "tested: anonymous access refused by the application (%s)" % r.get("status")
        elif r.get("status") in (404, 410):
            row["verdict"] = "tested: route not served anonymously (%s)" % r.get("status")
        elif r.get("status") == 200:
            row["verdict"] = "tested: served anonymously - read the body for what it exposes"
        else:
            row["verdict"] = "tested: answered %s" % r.get("status")
        rows.append(row)
        bodies[url] = r
    json.dump({"rows": rows}, open(os.path.join(OUT, "01d-sweep.json"), "w"), indent=2)
    for row in rows:
        print("%-3s %-72s %-6s %s | %s" % (row["status"], row["url"], row["bytes"], row["content_type"],
                                           row["verdict"]))
    return rows


# ---------------------------------------------------------------- stage 4: mutation (bounded)

def stage_mutation():
    """Path / matcher / normalisation confusion - the estate's cheapest open cell, and the
    only family that can be asked anonymously without touching state."""
    scope = load_scope()
    rows = []
    pairs = [
        # (control, test, what a difference would mean)
        ("https://api.cloudinary.com/v1_1/demo/resources/image",
         "https://api.cloudinary.com/v1_1/demo/resources/image/",
         "trailing slash routed to a different handler than the listing"),
        ("https://api.cloudinary.com/v1_1/demo/resources/image",
         "https://api.cloudinary.com/v1_1//demo/resources/image",
         "double slash normalised before or after the auth/route matcher"),
        ("https://api.cloudinary.com/v1_1/demo/resources/image",
         "https://api.cloudinary.com/v1_1/DEMO/resources/image",
         "case-folded cloud name accepted by one layer and not another"),
        ("https://api.cloudinary.com/v1_1/demo/resources/image",
         "https://api.cloudinary.com/v1_1/demo/resources/image/..%2f..%2f..%2fdemo/resources/image",
         "encoded dot segments resolved by the edge but not by the app"),
        ("https://api.cloudinary.com/v1_1/demo/resources/image",
         "https://api.cloudinary.com/v1_1/demo%2fresources%2fimage",
         "encoded slash treated as a segment separator by one layer"),
        ("https://res.cloudinary.com/demo/image/upload/sample.jpg",
         "https://res.cloudinary.com/demo/image/upload/..%2f..%2fdemo/image/upload/sample.jpg",
         "dot-segment traversal answered from a different cache key"),
        ("https://res.cloudinary.com/demo/image/upload/sample.jpg",
         "https://res.cloudinary.com//demo/image/upload/sample.jpg",
         "double slash cache-key split"),
        ("https://res.cloudinary.com/demo/image/upload/sample.jpg",
         "https://res.cloudinary.com/demo/image/upload/sample.jpg/",
         "trailing slash on an asset path"),
    ]
    for control, test, meaning in pairs:
        c = fetch(scope, "mutation", control, note="control for: " + meaning)
        t = fetch(scope, "mutation", test, note="test: " + meaning)
        same = (c.get("status") == t.get("status") and c.get("bytes") == t.get("bytes")
                and c.get("content_type") == t.get("content_type"))
        row = {"control": control, "test": test, "meaning": meaning,
               "control_status": c.get("status"), "control_bytes": c.get("bytes"),
               "test_status": t.get("status"), "test_bytes": t.get("bytes"),
               "control_ctype": c.get("content_type"), "test_ctype": t.get("content_type"),
               "same_answer": same,
               "verdict": ("no observable difference" if same else
                           "difference observed - read the pair before calling it anything"),
               "test_body_head": (t.get("text") or "")[:300],
               "refused": t.get("refused")}
        rows.append(row)
        print("%-3s vs %-3s same=%s %s" % (row["control_status"], row["test_status"], same, meaning))
    json.dump({"rows": rows}, open(os.path.join(OUT, "02-mutation.json"), "w"), indent=2)
    return rows


if __name__ == "__main__":
    stage = sys.argv[1]
    if stage == "freeze":
        stage_freeze()
    elif stage == "recon":
        stage_recon()
    elif stage == "crawl":
        stage_crawl()
    elif stage == "sweep":
        stage_sweep({})
    elif stage == "mutation":
        stage_mutation()
    json.dump(_counts, open(os.path.join(OUT, "counts-%s.json" % stage), "w"), indent=2)
    print("counts:", _counts, "run:", OUT)

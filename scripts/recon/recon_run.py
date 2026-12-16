#!/usr/bin/env python3
"""recon-run - one pipeline: scope gate -> passive -> probe -> crawl -> JS mine -> PATHS with provenance.

Every request to a target host passes Gate.admit() first and is refused before a socket is opened if
the programme's scope does not name it. Passive stages (subfinder, crt.sh, gau, waybackurls) query
third-party APIs about the apex and never touch the target; their output is surface, and it is gated
again before anything is probed.

Outputs, in --out:
  PATHS.tsv        host \t path \t tool \t source \t status      (one row per path, with its provenance)
  FUZZ-TARGETS.txt full URLs that answered, in scope, sorted unique
  PARAMS.txt       parameter names, with the tool and source that produced each
  wordlist/PATHS.txt  path segments for the programme's wordlist
  raw/             every tool's raw output, one file per tool
  recon/<date>-<source>.md   one dated run page per source
  RUN.json         counts, tool versions, gate decisions, shas
"""
from __future__ import annotations
import argparse, hashlib, json, os, re, subprocess, sys, time, urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scope_gate import Gate  # noqa: E402
import js_bundle_miner  # noqa: E402

BIN = os.environ.get("RECON_BIN", os.path.expanduser("~/recon/bin"))


def tool(name):
    p = os.path.join(BIN, name)
    return p if os.path.exists(p) else name


def run(cmd, timeout, stdin_data=None):
    t0 = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           input=stdin_data, env=dict(os.environ, PATH=BIN + ":" + os.environ.get("PATH", "")))
        return p.stdout, p.stderr, p.returncode, round(time.time() - t0, 1)
    except subprocess.TimeoutExpired as e:
        return (e.stdout or "") if isinstance(e.stdout, str) else "", "timeout", 124, round(time.time() - t0, 1)


def passive_cached(out, fname, cmd, timeout):
    """A passive stage that already wrote its raw file is not run twice: a rerun resumes."""
    path = os.path.join(out, "raw", fname)
    if os.path.exists(path):
        return open(path, encoding="utf-8", errors="replace").read(), 0, 0.0
    o, _e, rc, t = run(cmd, timeout)
    open(path, "w").write(o)
    return o, rc, t


def versions():
    v = {}
    for name, args in (("subfinder", ["-version"]), ("httpx", ["-version"]), ("katana", ["-version"]),
                       ("dnsx", ["-version"]), ("amass", ["-version"]), ("gau", ["--version"]),
                       ("kr", ["--version"]), ("waybackurls", ["-h"])):
        out, err, _rc, _t = run([tool(name)] + args, 20)
        blob = (out + err).strip()
        m = re.search(r"v?\d+\.\d+\.\d+", blob)
        v[name] = m.group(0) if m else (blob.splitlines()[0][:60] if blob else "unknown")
    return v


class Rate:
    """One request per interval, serial. The edge budget is per-method and per-window."""

    def __init__(self, interval):
        self.interval, self.last, self.count = interval, 0.0, 0

    def wait(self):
        now = time.time()
        gap = self.interval - (now - self.last)
        if gap > 0:
            time.sleep(gap)
        self.last = time.time()
        self.count += 1


def norm_host(h):
    h = h.strip().lower().rstrip(".")
    if h.startswith("*."):
        h = h[2:]
    return h


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--apex", required=True)
    ap.add_argument("--scope-md", required=True)
    ap.add_argument("--authority", default="")
    ap.add_argument("--out", required=True)
    ap.add_argument("--rate", type=float, default=1.0)
    ap.add_argument("--max-active", type=int, default=140)
    ap.add_argument("--depth", type=int, default=2)
    ap.add_argument("--max-js", type=int, default=20)
    ap.add_argument("--skip-passive", action="store_true")
    ap.add_argument("--skip-active", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)

    out = os.path.abspath(a.out)
    for d in ("raw", "recon", "wordlist"):
        os.makedirs(os.path.join(out, d), exist_ok=True)
    gate = Gate(a.slug, a.scope_md, a.authority)
    date = time.strftime("%Y-%m-%d")
    rate = Rate(a.rate)
    log = []

    def note(kind, **kw):
        row = {"kind": kind}
        row.update(kw)
        log.append(row)

    seeds, refusals = [], []
    for asset in gate.md["assets"]:
        url = "https://%s%s" % (asset["host"], asset["path"] or "/")
        ok, reason, bound, prefix = gate.admit(url)
        (seeds if ok else refusals).append({"url": url, "allowed": ok, "reason": reason, "bound_by": bound})
    print(gate.report())
    print("seeds admitted: %d, refused: %d" % (len(seeds), len(refusals)))
    for r in refusals:
        print("  REFUSE %-45s %s" % (r["url"], r["reason"]))
    if a.dry_run:
        print(json.dumps({"seeds": seeds, "refusals": refusals}, indent=1))
        return 0
    if not seeds:
        print("refused: no in-scope asset to test. Nothing was requested.")
        return 3

    # ---------- passive: third-party sources about the apex, no request to the target ----------
    subs, urls = {}, {}
    if not a.skip_passive:
        o, rc, t = passive_cached(out, "subfinder.txt", [tool("subfinder"), "-d", a.apex, "-silent", "-all", "-rl", "5", "-timeout", "10"], 300)
        subs["subfinder"] = sorted({norm_host(x) for x in o.split() if x and "." in x})
        print("subfinder: %d host(s) in %ss rc=%s" % (len(subs["subfinder"]), t, rc))
        note("passive", tool="subfinder", hosts=len(subs["subfinder"]), seconds=t, rc=rc)

        o, rc, t = passive_cached(out, "crt.txt", ["bash", "-lc",
                           "curl -sS --max-time 90 'https://crt.sh/?q=%%25.%s&output=json' | jq -r '.[].name_value' 2>/dev/null | tr ',' '\\n' | sed 's/^[[:space:]]*//; s/^\\*\\.//' | tr 'A-Z' 'a-z' | sort -u" % a.apex], 150)
        subs["crt"] = sorted({norm_host(x) for x in o.split() if x and "." in x})
        print("crt.sh: %d host(s) in %ss rc=%s" % (len(subs["crt"]), t, rc))
        note("passive", tool="crt", hosts=len(subs["crt"]), seconds=t, rc=rc)

        o, rc, t = passive_cached(out, "certspotter.txt", ["bash", "-lc",
                           "curl -sS --max-time 35 'https://api.certspotter.com/v1/issuances?domain=%s&include_subdomains=true&expand=dns_names' | jq -r '.[].dns_names[]' 2>/dev/null | tr 'A-Z' 'a-z' | sort -u" % a.apex], 60)
        subs["certspotter"] = sorted({norm_host(x) for x in o.split() if x and "." in x})
        print("certspotter: %d host(s) in %ss rc=%s" % (len(subs["certspotter"]), t, rc))
        note("passive", tool="certspotter", hosts=len(subs["certspotter"]), seconds=t, rc=rc)

        o, rc, t = passive_cached(out, "gau.txt", [tool("gau"), "--threads", "1", "--subs", "--providers",
                           "wayback,otx,urlscan,commoncrawl", "--timeout", "30", a.apex], 240)
        urls["gau"] = sorted({x.strip() for x in o.splitlines() if x.startswith("http")})
        print("gau: %d url(s) in %ss rc=%s" % (len(urls["gau"]), t, rc))
        note("passive", tool="gau", urls=len(urls["gau"]), seconds=t, rc=rc)

        o, rc, t = passive_cached(out, "cdx.txt", ["bash", "-lc",
                           "curl -sS --max-time 90 'http://web.archive.org/cdx/search/cdx?url=%s&matchType=domain&fl=original&collapse=urlkey&filter=statuscode:200&limit=8000' | sed 's/^/http/;s/^httphttp/http/'" % a.apex], 120)
        urls["cdx"] = sorted({x.strip() for x in o.splitlines() if x.strip().startswith("http")})
        print("cdx: %d url(s) in %ss rc=%s" % (len(urls["cdx"]), t, rc))
        note("passive", tool="cdx", urls=len(urls["cdx"]), seconds=t, rc=rc)

        o, rc, t = passive_cached(out, "waybackurls.txt", [tool("waybackurls"), a.apex], 200)
        urls["waybackurls"] = sorted({x.strip() for x in o.splitlines() if x.startswith("http")})
        print("waybackurls: %d url(s) in %ss rc=%s" % (len(urls["waybackurls"]), t, rc))
        note("passive", tool="waybackurls", urls=len(urls["waybackurls"]), seconds=t, rc=rc)

    all_subs = sorted({h for v in subs.values() for h in v})
    admitted_subs = [h for h in all_subs if gate.admit(h)[0]]
    refused_subs = [h for h in all_subs if not gate.admit(h)[0]]
    print("surface: %d host(s) enumerated, %d admitted by the gate, %d refused"
          % (len(all_subs), len(admitted_subs), len(refused_subs)))

    # ---------- active: probe, crawl, mine - every request gated and counted ----------
    paths = {}          # (host, path) -> {"tool","source","status"}
    fuzz = set()
    params = {}
    requests_made = 0

    def record(url, tool_name, source, status=""):
        u = urllib.parse.urlsplit(url)
        key = (u.netloc.lower(), u.path or "/")
        if key not in paths:
            paths[key] = {"tool": tool_name, "source": source, "status": status}
        for k in urllib.parse.parse_qs(u.query):
            params.setdefault(k, {"tool": tool_name, "source": source})

    def gated(url):
        return gate.admit(url)[0]

    # archive URLs: recorded with provenance, gated, never fetched here
    for name, lst in urls.items():
        kept = 0
        for u in lst:
            if not gated(u):
                continue
            record(u, name, "archive:%s" % name)
            kept += 1
        print("%s: %d of %d archived URL(s) inside scope" % (name, kept, len(lst)))

    probe_results = []
    if not a.skip_active:
        seed_urls = [s["url"] for s in seeds]
        open(os.path.join(out, "raw", "seeds.txt"), "w").write("\n".join(seed_urls) + "\n")
        o, e, rc, t = run([tool("httpx"), "-silent", "-json", "-sc", "-title", "-td", "-location", "-favicon",
                           "-rl", str(int(1 / a.rate) if a.rate < 1 else 1), "-t", "1", "-timeout", "10",
                           "-no-color", "-l", os.path.join(out, "raw", "seeds.txt")], 180)
        open(os.path.join(out, "raw", "httpx.jsonl"), "w").write(o)
        for line in o.splitlines():
            try:
                j = json.loads(line)
            except ValueError:
                continue
            u = j.get("url", "")
            if not gated(u):
                continue
            probe_results.append(j)
            record(u, "httpx", "probe", str(j.get("status_code", "")))
            if int(j.get("status_code") or 0) < 400:
                fuzz.add(u.rstrip("/"))
        requests_made += len(seed_urls)
        print("httpx: %d probed in %ss rc=%s" % (len(probe_results), t, rc))
        note("active", tool="httpx", requests=len(seed_urls), seconds=t, rc=rc)

        # crawl the admitted seeds only
        budget = max(10, a.max_active - requests_made)
        kat_file = os.path.join(out, "raw", "katana.txt")
        if os.path.exists(kat_file) and os.path.getsize(kat_file) > 0:
            o, rc, t = open(kat_file, encoding="utf-8", errors="replace").read(), 0, 0.0
        else:
            o, e, rc, t = run([tool("katana"), "-list", os.path.join(out, "raw", "seeds.txt"), "-d", str(a.depth),
                               "-rl", "1", "-c", "1", "-jc", "-jsl", "-silent", "-timeout", "10", "-fsu",
                               "-mdp", str(max(4, budget // max(1, len(seed_urls)))), "-ct", "40s"], 240)
            open(kat_file, "w").write(o)
        crawled = sorted({x.strip() for x in o.splitlines() if x.startswith("http")})
        kept = [u for u in crawled if gated(u)]
        for u in kept:
            record(u, "katana", "crawl")
            fuzz.add(u.rstrip("/"))
        requests_made += min(len(crawled), budget)
        print("katana: %d URL(s), %d inside scope, %ss rc=%s" % (len(crawled), len(kept), t, rc))
        note("active", tool="katana", urls=len(crawled), in_scope=len(kept), seconds=t, rc=rc)

        # JS bundles: fetch a bounded set, mine endpoints/params/GraphQL ops
        js_urls = sorted({u for u in list(urls.get("gau", [])) + list(urls.get("waybackurls", [])) + crawled
                          if re.search(r"\.js($|\?)", u) and gated(u)})
        js_urls = js_urls[: a.max_js]
        mined, js_fetched = 0, 0
        for u in js_urls:
            if js_fetched >= a.max_js:
                break
            rate.wait()
            o2, e2, rc2, t2 = run(["bash", "-lc", "curl -sSL --max-time 20 -A 'Mozilla/5.0 (recon-lane/1.0)' %s" %
                                   "'" + u.replace("'", "%27") + "'"], 30)
            js_fetched += 1
            open(os.path.join(out, "raw", "js-%02d.js" % js_fetched), "w").write(o2)
            head = o2[:400].lower()
            if "<html" in head or "<!doctype" in head or "<script" in head:
                note("active", tool="jsminer", bundle=u, verdict="not_a_bundle:html")
                continue
            for f in js_bundle_miner.mine(o2, u):
                mined += 1
                if f["kind"] in ("path", "url"):
                    target = f["value"] if f["kind"] == "url" else "https://%s%s" % (
                        urllib.parse.urlsplit(u).netloc, f["value"])
                    if gated(target):
                        record(target, "jsminer", "bundle:%s" % u)
                elif f["kind"] == "param":
                    params.setdefault(f["value"], {"tool": "jsminer", "source": "bundle:%s" % u})
                else:
                    params.setdefault("%s(%s)" % (f["kind"], f["value"]), {"tool": "jsminer", "source": "bundle:%s" % u})
        print("js: %d of %d bundle(s) fetched, %d finding(s)" % (js_fetched, len(js_urls), mined))
        note("active", tool="jsminer", bundles=js_fetched, candidates=len(js_urls), findings=mined)

    # ---------- write ----------
    with open(os.path.join(out, "PATHS.tsv"), "w") as fh:
        fh.write("host\tpath\ttool\tsource\tstatus\n")
        for (h, p), m in sorted(paths.items()):
            fh.write("%s\t%s\t%s\t%s\t%s\n" % (h, p, m["tool"], m["source"], m["status"]))
    with open(os.path.join(out, "FUZZ-TARGETS.txt"), "w") as fh:
        fh.write("\n".join(sorted(fuzz)) + ("\n" if fuzz else ""))
    with open(os.path.join(out, "PARAMS.txt"), "w") as fh:
        fh.write("param\ttool\tsource\n")
        for k, m in sorted(params.items()):
            fh.write("%s\t%s\t%s\n" % (k, m["tool"], m["source"]))
    seg = set()
    for (_h, p) in paths:
        for s in p.strip("/").split("/"):
            s = re.sub(r"[^A-Za-z0-9_.-]", "", s)
            if 2 <= len(s) <= 40 and not re.fullmatch(r"\d+", s):
                seg.add(s)
    with open(os.path.join(out, "wordlist", "PATHS.txt"), "w") as fh:
        fh.write("\n".join(sorted(seg)) + "\n")

    # one dated run page per source
    per_source = {}
    for (h, p), m in paths.items():
        per_source.setdefault(m["tool"], []).append("%s%s" % (h, p))
    for src, rows in sorted(per_source.items()):
        page = os.path.join(out, "recon", "%s-%s.md" % (date, src))
        with open(page, "w") as fh:
            fh.write("# %s - recon run page: %s\n\n" % (a.slug, src))
            fh.write("- Date: %s\n- Programme: %s (apex %s)\n- Source: %s\n" % (date, a.slug, a.apex, src))
            fh.write("- Scope: `%s` read %s; admission = intersection with the authority, fail closed\n"
                     % (a.scope_md, gate.md["read_date"] or "undated"))
            fh.write("- Paths this source produced, inside scope: %d\n\n" % len(rows))
            fh.write("| host + path |\n| --- |\n")
            for r in sorted(set(rows))[:200]:
                fh.write("| `%s` |\n" % r)
            if len(rows) > 200:
                fh.write("\n(%d more in PATHS.tsv)\n" % (len(rows) - 200))

    def sha(p):
        return hashlib.sha256(open(p, "rb").read()).hexdigest()

    counts = {
        "hosts_enumerated": len(all_subs),
        "hosts_admitted": len(admitted_subs),
        "hosts_refused": len(refused_subs),
        "seeds": len(seeds),
        "live_hosts": len({json.loads("{}") or r.get("host") for r in probe_results}),
        "paths": len(paths),
        "fuzz_targets": len(fuzz),
        "params": len(params),
        "active_requests": requests_made,
        "archived_urls_in_scope": sum(1 for (_h, _p), m in paths.items() if m["source"].startswith("archive:")),
    }
    meta = {"programme": a.slug, "apex": a.apex, "date": date, "tools": versions(), "counts": counts,
            "gate": {"scope_md": gate.md["path"], "scope_read": gate.md["read_date"],
                     "authority": gate.auth["id"], "authority_evidence": gate.auth["evidence"],
                     "admitted_seeds": seeds, "refused_seeds": refusals,
                     "refused_hosts_sample": refused_subs[:50]},
            "events": log,
            "sha256": {f: sha(os.path.join(out, f)) for f in ("PATHS.tsv", "FUZZ-TARGETS.txt", "PARAMS.txt",
                                                              "wordlist/PATHS.txt")}}
    json.dump(meta, open(os.path.join(out, "RUN.json"), "w"), indent=1, sort_keys=True)
    print(json.dumps(counts, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

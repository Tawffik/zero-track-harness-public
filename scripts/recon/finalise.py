#!/usr/bin/env python3
"""finalise - separate real surface from noise, then diff against what the estate already held.

A path found on a host whose root answers 403 and whose every sampled path answers 404 is not surface:
it is a link on an error page. Those rows stay in PATHS.tsv with a status and are kept out of
FUZZ-TARGETS.txt and the wordlist feed until something answers.
"""
import json, os, re, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scope_gate import Gate

OUT = sys.argv[1] if len(sys.argv) > 1 else "out/cloudinary"
HELD = ["/tmp/held-endpoints.txt", "/tmp/held-js-endpoints.txt"]
PROBED = {  # observed with httpx, 1 request per second, serial
    "https://api.cloudinary.com/": 403, "https://api.cloudinary.com/about": 404,
    "https://api.cloudinary.com/addons": 404, "https://api.cloudinary.com/assets": 404,
    "https://api.cloudinary.com/blog": 404, "https://api.cloudinary.com/blog/": 404,
    "https://api.cloudinary.com/blog/gtm.js": 404, "https://api.cloudinary.com/contact": 404,
}
gate0 = Gate("cloudinary", "scope/cloudinary-scope.md", "scope/authoritative_scope.yaml")
rows, dropped = [], []
for l in list(open(os.path.join(OUT, "PATHS.tsv")))[1:]:
    r = l.rstrip("\n").split("\t")
    ok, reason, _b, _p = gate0.admit("https://%s%s" % (r[0], r[1]))
    (rows if ok else dropped).append(r if ok else (r[0], r[1], r[2], r[3], "refused:" + reason))
print("dropped %d row(s) the gate refuses" % len(dropped))
root_status = {r[0]: r[4] for r in rows if r[1] == "/"}
final, noise = [], []
for host, path, tool, source, status in rows:
    url = "https://%s%s" % (host, path)
    verdict = status or ("404" if PROBED.get(url) == 404 else "unverified")
    if not status and root_status.get(host) == "403" and verdict in ("404", "unverified"):
        verdict = "noise:error_page_link"
        noise.append((host, path))
    final.append((host, path, tool, source, verdict))
with open(os.path.join(OUT, "PATHS.tsv"), "w") as fh:
    fh.write("host\tpath\ttool\tsource\tstatus\n")
    for r in final:
        fh.write("\t".join(r) + "\n")
keep = [r for r in final if r[4] in ("200", "301", "302", "307", "308")]
with open(os.path.join(OUT, "FUZZ-TARGETS.txt"), "w") as fh:
    fh.write("\n".join(sorted({"https://%s%s" % (r[0], r[1]) for r in keep})) + "\n")
seg = set()
for h, p, _t, _s, v in final:
    if v.startswith("noise"):
        continue
    for s in p.strip("/").split("/"):
        s = re.sub(r"[^A-Za-z0-9_.-]", "", s)
        if 2 <= len(s) <= 40 and not re.fullmatch(r"\d+", s):
            seg.add(s)
open(os.path.join(OUT, "wordlist", "PATHS.txt"), "w").write("\n".join(sorted(seg)) + "\n")

def norm_held(line):
    line = line.strip()
    if not line or line.startswith("#"):
        return None
    line = line.split("#")[0].strip()
    if not line:
        return None
    if line.startswith("http"):
        u = urllib.parse.urlsplit(line)
        return (u.netloc.lower(), u.path or "/")
    return ("", line)

held = set()
for f in HELD:
    if os.path.exists(f):
        for line in open(f):
            k = norm_held(line)
            if k:
                held.add(k)
held_paths = {p for (_h, p) in held}
today = {(h, p) for (h, p, _t, _s, v) in final}
today_paths = {p for (_h, p) in today}
gate = Gate("cloudinary", "scope/cloudinary-scope.md", "scope/authoritative_scope.yaml")
held_out_of_scope = sorted({h for (h, p) in held if h and not gate.admit("https://%s%s" % (h, p))[0]})
report = {
    "held_lines": len(held),
    "held_distinct_paths": len(held_paths),
    "today_paths": len(today),
    "today_verified_answering": len(keep),
    "today_noise": len(noise),
    "new_paths_not_held": len(today_paths - held_paths),
    "new_verified_not_held": len({p for (h, p, _t, _s, v) in keep if p not in held_paths}),
    "held_hosts_out_of_scope": held_out_of_scope,
    "dropped_out_of_scope": len(dropped),
    "held_lines_out_of_scope": sum(1 for (h, p) in held if h and not gate.admit("https://%s%s" % (h, p))[0]),
}
print(json.dumps(report, indent=1))
json.dump(report, open(os.path.join(OUT, "DIFF-HELD.json"), "w"), indent=1)

import json, urllib.request, urllib.parse, time
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from pacing import seconds as pacing_seconds  # the one place a stage asks how fast it may send

PACE_SECONDS = pacing_seconds()  # the estate default from _shared/PACING.json; npm publishes no ceiling we record

QUERIES = ["keywords:mcp-server", "keywords:mcp", "modelcontextprotocol", "mcp server", "mcp"]
scored = {}

for q in QUERIES:
    url = "https://registry.npmjs.org/-/v1/search?text=" + urllib.parse.quote(q) + "&size=250"
    try:
        d = json.load(urllib.request.urlopen(url, timeout=30))
    except Exception as e:
        print("search err", q, e)
        continue
    for o in d.get("objects", []):
        p = o["package"]
        n = p["name"]
        s = o.get("searchScore", 0) or 0
        scored[n] = max(scored.get(n, 0), s)

print("unique:", len(scored))
top = [n for n, _ in sorted(scored.items(), key=lambda x: -x[1])[:160]]

rows = []
for i, n in enumerate(top):
    enc = urllib.parse.quote(n, safe="")
    try:
        d = json.load(urllib.request.urlopen("https://api.npmjs.org/downloads/point/last-week/" + enc, timeout=20))
        dl = d.get("downloads") or 0
    except Exception:
        dl = 0
    try:
        m = json.load(urllib.request.urlopen("https://registry.npmjs.org/" + enc, timeout=20))
        created = (m.get("time", {}) or {}).get("created", "")[:10]
        latest = (m.get("dist-tags", {}) or {}).get("latest", "")
        repo = ""
        r = m.get("repository")
        if isinstance(r, dict):
            repo = r.get("url", "")
        elif isinstance(r, str):
            repo = r
        desc = (m.get("description") or "")[:80]
    except Exception:
        created, latest, repo, desc = "", "", "", ""
    rows.append({"name": n, "dl": dl, "created": created, "latest": latest, "repo": repo, "desc": desc})
    time.sleep(PACE_SECONDS)

rows.sort(key=lambda r: -r["dl"])
json.dump(rows, open("/downloads/mcp/ranked.json", "w"), indent=1)
for r in rows[:60]:
    print(f"{r['dl']}\t{r['created']}\t{r['latest']}\t{r['name']}\t{r['desc']}")

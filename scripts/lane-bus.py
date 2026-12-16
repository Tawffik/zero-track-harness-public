#!/usr/bin/env python3
"""lane-bus - the connectivity table between lanes, and the transport that makes an edge machine.

His instruction, 2026-12-13: every cross-lane handoff goes through him, and that is the defect - the system has to
talk to itself, so a lane's output reaches the lane that needs it without a message. This script is the table and the
wire.

Two things it holds, and they are the same thing seen twice:

  * **the table** - `_shared/BUS.json`, one row per edge: the lane that produces, the file it writes, the lane that
    consumes, the file it reads, and the mode. `machine` means the consumer's own code opens the producer's path,
    which is proved by scanning the tree rather than asserted here. `human` means the edge exists only because a
    person carried it, and the row says in one line why it cannot be a file yet.
  * **the wire** - `_shared/bus/<topic>.json`, a fixed envelope a producer publishes and a consumer reads. A
    consumer that reads it writes an artefact naming the decision it took and the sequence number it read, so a
    cycle can be shown end to end instead of described.

    python3 scripts/lane-bus.py --repo . --scan          # the edges the code actually carries, no table needed
    python3 scripts/lane-bus.py --repo . --check         # every machine edge still in the code, every human edge still human
    python3 scripts/lane-bus.py --repo . --write         # regenerate _shared/BUS.md from the table
    python3 scripts/lane-bus.py --repo . --prove         # planted cases
    python3 scripts/lane-bus.py --repo . publish --topic gate.verdict --from L09 --payload-file x.json
    python3 scripts/lane-bus.py --repo . consume --topic gate.verdict --lane L02
    python3 scripts/lane-bus.py --repo . --cycle         # publish from the gate, consume as the plan lane, name both files

Exit: 0 ok, 1 a defect, 2 cannot run.
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone

TABLE = os.path.join("_shared", "BUS.json")
PAGE = os.path.join("_shared", "BUS.md")
BUS_DIR = os.path.join("_shared", "bus")
SCAN_ROOTS = ("scripts", "radar", "tools", "bin")
PATH_RE = re.compile(r"^(_shared|radar|programmes|submissions|estate|_knowledge|docs|gates|lanes|scripts|tools|bin)"
                     r"/[A-Za-z0-9_.\-/]+$")
JOIN_RE = re.compile(r"^([A-Z][A-Z0-9_]*)\s*=\s*os\.path\.join\((.*)\)\s*$")
LIT_RE = re.compile(r"""["']([^"']+)["']""")
INLINE_JOIN = re.compile(r"os\.path\.join\(([^()]*)\)")
WRITE_MODE = re.compile(r"""["'](?:w|a|w\+|a\+|x)["']""")
OPENS = re.compile(r"\bopen\(|write_text\(|read_text\(|json\.load\(|os\.path\.(?:exists|isfile)")


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", str(name or "").lower()).strip("-")


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def python_files(repo):
    out = []
    for root in SCAN_ROOTS:
        top = os.path.join(repo, root)
        if not os.path.isdir(top):
            continue
        for name in sorted(os.listdir(top)):
            if name.endswith(".py"):
                out.append(os.path.join(root, name))
    return out


def constants(text):
    """`BOARD = os.path.join("radar", "BOARD.md")` is a path; a reader of the file is a reader of that path."""
    found = {}
    for line in text.split("\n"):
        m = JOIN_RE.match(line.strip())
        if not m:
            continue
        parts = LIT_RE.findall(m.group(2))
        path = "/".join(p.strip("/") for p in parts if p)
        if PATH_RE.match(path):
            found[m.group(1)] = path
    return found


def scan(repo):
    """path -> {"writers": [...], "readers": [...]}, read from the code and from nothing else."""
    out = {}
    for rel in python_files(repo):
        try:
            text = open(os.path.join(repo, rel), encoding="utf-8").read()
        except Exception:
            continue
        consts = constants(text)
        # `path = os.path.join(repo, GATE)` carries the path through a local name; follow it in this file.
        seen_local = {}
        for line in text.split("\n"):
            m = re.match(r"\s*(\w+)\s*=\s*os\.path\.join\(\s*[\w.]+\s*,\s*([A-Z][A-Z0-9_]*)\s*\)", line)
            if m and m.group(2) in consts:
                seen_local.setdefault(m.group(1), set()).add(consts[m.group(2)])
        # a local name assigned to two different paths is not a path, it is a variable: drop it
        local = {k: list(v)[0] for k, v in seen_local.items() if len(v) == 1}
        for line in text.split("\n"):
            paths = [p for p in LIT_RE.findall(line) if PATH_RE.match(p)]
            for inner in INLINE_JOIN.findall(line):
                joined = "/".join(x.strip("/") for x in LIT_RE.findall(inner) if x)
                if PATH_RE.match(joined):
                    paths.append(joined)
            for name, p in consts.items():
                if re.search(r"\b%s\b" % re.escape(name), line):
                    paths.append(p)
            for name, p in local.items():
                if re.search(r"\b%s\b" % re.escape(name), line):
                    paths.append(p)
            if not paths:
                continue
            write = bool(WRITE_MODE.search(line)) and bool(OPENS.search(line))
            read = bool(OPENS.search(line)) and not write
            if not (write or read):
                continue
            for p in paths:
                cell = out.setdefault(p, {"writers": [], "readers": []})
                bucket = "writers" if write else "readers"
                if rel not in cell[bucket]:
                    cell[bucket].append(rel)
    return out


def edges_from_scan(found):
    edges = []
    for path in sorted(found):
        cell = found[path]
        for w in cell["writers"]:
            for r in cell["readers"]:
                if w == r:
                    continue
                edges.append({"writes": path, "producer": w, "reader": r})
    return edges


def load_table(repo):
    p = os.path.join(repo, TABLE)
    if not os.path.isfile(p):
        return None
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return None


def check(repo, table, found):
    """Every machine edge is still in the code; every human edge is still human; every path is in the tree."""
    if table is None:
        return ["%s is missing: nothing records which lane hands what to which" % TABLE]
    out = []
    seen = set()
    for e in table.get("edges") or []:
        eid = e.get("id") or "?"
        if eid in seen:
            out.append("%s: two edges share an id" % eid)
        seen.add(eid)
        path = e.get("writes") or ""
        if not path:
            out.append("%s: names no file it writes" % eid)
            continue
        if not os.path.exists(os.path.join(repo, path)):
            out.append("%s: writes %r, which is not in the tree" % (eid, path))
        mode = e.get("mode")
        cell = found.get(path, {"writers": [], "readers": []})
        if mode == "machine":
            if not e.get("reader"):
                out.append("%s: machine, and names no reader" % eid)
            elif e["reader"] not in cell["readers"] and e["reader"] not in \
                    found.get(os.path.dirname(path), {}).get("readers", []):
                out.append("%s: says %s reads %s, and no line of it opens that path" % (eid, e["reader"], path))
            if e.get("producer") and e["producer"] not in cell["writers"] and e["producer"] not in \
                    found.get(os.path.dirname(path), {}).get("writers", []):
                out.append("%s: says %s writes %s, and no line of it writes that path" % (eid, e["producer"], path))
        elif mode == "human":
            if not (e.get("why_human") or "").strip():
                out.append("%s: a human edge with no reason in one line" % eid)
            readers = [r for r in cell["readers"] if r != e.get("reader")]
            if readers:
                out.append("%s: a human edge, and %s already opens %s - it is machine now, mark it"
                           % (eid, readers[0], path))
        else:
            out.append("%s: mode must be machine or human, not %r" % (eid, mode))
    return out


def counts(table, found):
    edges = (table or {}).get("edges") or []
    machine = [e for e in edges if e.get("mode") == "machine"]
    human = [e for e in edges if e.get("mode") == "human"]
    tonight = [e for e in edges if (e.get("converted_on") or "") == "2026-12-13"]
    lane_id = re.compile(r"\bL(\d\d)\b")
    lanes = set()
    for e in edges:
        for side in (e.get("from_lane") or "", e.get("to_lane") or ""):
            lanes.update(lane_id.findall(side))
    return {"machine": len(machine), "human": len(human), "created_tonight": len(tonight),
            "edges": len(edges), "in_the_code": len(edges_from_scan(found)), "lanes_named": len(lanes)}


def render(table, found):
    c = counts(table, found)
    out = ["# BUS - what one lane hands another, and whether a person is still carrying it", "",
           "**His instruction, 2026-12-13.** Every cross-lane handoff went through him, and that is the defect: the",
           "system has to talk to itself, so a lane's output reaches the lane that needs it without a message. This",
           "page is the table. `machine` means the consumer's own code opens the producer's path - the scan in",
           "`scripts/lane-bus.py --check` proves it, so an edge cannot be claimed that only exists because a person",
           "typed something. `human` means it is still carried by hand, and the row says in one line why.", "",
           "**%d edge(s): %d machine, %d human, %d created on 2026-12-13.** The scan sees %d edge(s) in the code"
           % (c["edges"], c["machine"], c["human"], c["created_tonight"], c["in_the_code"]),
           "today; %d lane(s) are named at one end of a row." % c["lanes_named"], "",
           "| id | from | writes | to | reads | mode | why it is not machine |",
           "| --- | --- | --- | --- | --- | --- | --- |"]
    for e in table.get("edges") or []:
        out.append("| %s | %s | `%s` | %s | %s | **%s** | %s |" % (
            e.get("id") or "-", e.get("from_lane") or "-", e.get("writes") or "-",
            e.get("to_lane") or "-", ("`%s`" % e["reader"]) if e.get("reader") else "-",
            e.get("mode") or "-", e.get("why_human") or "-"))
    out += ["", "**The wire.** A producer publishes `_shared/bus/<topic>.json`: `{seq, topic, from, at, payload}`. A",
            "consumer reads it and writes `_shared/bus/consumed/<topic>.<lane>.json` naming the sequence it read and",
            "the decision it took, so the cycle is two files and a read rather than a claim. `--cycle` runs one.", "",
            "**What this page is not.** It is not a diagram of what should happen. A row is here because the code was",
            "read, and `--check` fails when the code and the row disagree in either direction.", ""]
    return "\n".join(out)


def publish(repo, topic, frm, payload):
    os.makedirs(os.path.join(repo, BUS_DIR), exist_ok=True)
    path = os.path.join(repo, BUS_DIR, "%s.json" % topic)
    seq = 1
    if os.path.isfile(path):
        try:
            seq = int(json.load(open(os.path.join(repo, BUS_DIR, "%s.json" % topic),
                                     encoding="utf-8")).get("seq") or 0) + 1
        except Exception:
            seq = 1
    env = {"seq": seq, "topic": topic, "from": frm, "at": now(), "payload": payload}
    json.dump(env, open(os.path.join(repo, BUS_DIR, "%s.json" % topic), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    return path, env


def consume(repo, topic, lane, decide):
    path = os.path.join(repo, BUS_DIR, "%s.json" % topic)
    if not os.path.isfile(os.path.join(repo, BUS_DIR, "%s.json" % topic)):
        print("CANNOT CONSUME: no %s" % path)
        return 2
    env = json.load(open(os.path.join(repo, BUS_DIR, "%s.json" % topic), encoding="utf-8"))
    decision = decide(env.get("payload") or {})
    out_dir = os.path.join(repo, BUS_DIR, "consumed")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "%s.%s.json" % (topic, slug(lane)))
    doc = {"topic": topic, "seq": env.get("seq"), "by": lane, "at": now(),
           "read_from": os.path.join(BUS_DIR, "%s.json" % topic),
           "published_by": env.get("from"), "published_at": env.get("at"),
           "decision": decision, "payload_keys": sorted((env.get("payload") or {}).keys())}
    json.dump(doc, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return out_path, doc


def gate_decision(payload):
    """What the plan lane does with a gate verdict, computed from the payload and from nothing else."""
    name = payload.get("programme") or "the target"
    if payload.get("verdict") == "pass":
        return "plan %s: it passed both entry tests" % name
    fields = payload.get("required_fields") or []
    return ("do not plan %s: refused at the entry gate; required fields seen on the product's own form: %s"
            % (name, ", ".join(fields) or "none"))


def cycle(repo):
    gate = os.path.join(repo, "radar", "TARGET-GATE.json")
    if not os.path.isfile(gate):
        print("CANNOT RUN: no radar/TARGET-GATE.json to publish")
        return 2
    doc = json.load(open(gate, encoding="utf-8"))
    rows = doc.get("targets") or []
    if not rows:
        print("CANNOT RUN: the gate record holds no row")
        return 2
    row = rows[0]
    payload = {"programme": row.get("programme"),
               "verdict": row.get("verdict"),
               "required_fields": (row.get("signup") or {}).get("required_fields")}
    p_path, env = publish(repo, "gate.verdict", "L09 radar", payload)
    c_path, doc2 = consume(repo, "gate.verdict", "L02 bounty-plan-and-depth", gate_decision)
    print("published %s  seq %d  from %s" % (os.path.relpath(p_path, repo), env["seq"], env["from"]))
    print("consumed  %s  by %s  read seq %d" % (os.path.relpath(c_path, repo), doc2["by"], doc2["seq"]))
    print("decision: %s" % doc2["decision"])
    print("no message was sent for this: the consumer read the file the producer wrote")
    return 0


def prove():
    import shutil
    import tempfile

    root = tempfile.mkdtemp(prefix="lane-bus-")
    os.makedirs(os.path.join(root, "scripts"))
    os.makedirs(os.path.join(root, "_shared"))
    open(os.path.join(root, "scripts", "writer.py"), "w").write(
        'import os\nOUT = os.path.join("_shared", "STATE.md")\nopen(OUT, "w").write("x")\n')
    open(os.path.join(root, "scripts", "reader.py"), "w").write(
        'import os\nIN = os.path.join("_shared", "STATE.md")\nprint(open(IN).read())\n')
    open(os.path.join(root, "_shared", "STATE.md"), "w").write("x")
    found = scan(root)

    good = {"edges": [{"id": "E1", "writes": "_shared/STATE.md", "producer": "scripts/writer.py",
                       "reader": "scripts/reader.py", "mode": "machine"}]}
    cases = [("a machine edge the code carries", check(root, good, found), [])]

    lying = json.loads(json.dumps(good))
    lying["edges"][0]["reader"] = "scripts/ghost.py"
    cases.append(("a reader that does not open the path", len(check(root, lying, found)), 1))

    human = {"edges": [{"id": "H1", "writes": "_shared/STATE.md", "mode": "human",
                        "why_human": "a person reads it and types the number"}]}
    cases.append(("a human edge the code has already made machine", len(check(root, human, found)), 1))

    human_ok = {"edges": [{"id": "H2", "writes": "_shared/NOBODY.md", "mode": "human",
                           "why_human": "nothing reads it yet"}]}
    open(os.path.join(root, "_shared", "NOBODY.md"), "w").write("x")
    cases.append(("a human edge nothing reads", check(root, human_ok, scan(root)), []))

    noreason = {"edges": [{"id": "H3", "writes": "_shared/NOBODY.md", "mode": "human"}]}
    cases.append(("a human edge with no reason", len(check(root, noreason, scan(root))), 1))

    cases.append(("no table at all", len(check(root, None, found)), 1))

    ghost = {"edges": [{"id": "E2", "writes": "_shared/GONE.md", "producer": "scripts/writer.py",
                        "reader": "scripts/reader.py", "mode": "machine"}]}
    cases.append(("an edge whose file is not in the tree",
                  any("GONE" in d for d in check(root, ghost, found)), True))

    # the wire: a consumer's decision changes with the payload it read, and names the sequence
    publish(root, "t", "A", {"verdict": "refused", "programme": "X", "required_fields": ["phone"]})
    p2, doc = consume(root, "t", "B", gate_decision)
    cases.append(("a refused verdict is not planned", "do not plan X" in doc["decision"], True))
    publish(root, "t", "A", {"verdict": "pass", "programme": "X", "required_fields": []})
    p3, doc3 = consume(root, "t", "B", gate_decision)
    cases.append(("a passing verdict is planned", doc3["decision"].startswith("plan X"), True))
    cases.append(("the consumer names the sequence it read", doc3["seq"], 2))
    shutil.rmtree(root, ignore_errors=True)

    bad = 0
    for name, got, want in cases:
        ok = got == want
        bad += 0 if ok else 1
        print("%-48s %s" % (name, "ok" if ok else "FAIL got %r want %r" % (got, want)))
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("cmd", nargs="?", choices=["publish", "consume"])
    ap.add_argument("--topic")
    ap.add_argument("--from", dest="frm")
    ap.add_argument("--lane")
    ap.add_argument("--payload-file")
    ap.add_argument("--scan", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--cycle", action="store_true")
    ap.add_argument("--prove", action="store_true")
    a = ap.parse_args()

    if a.prove:
        bad = prove()
        print("planted cases: %d wrong" % bad)
        return 1 if bad else 0

    found = scan(a.repo)

    if a.scan:
        edges = edges_from_scan(found)
        for e in edges:
            print("%-34s %-30s -> %s" % (e["writes"], e["producer"], e["reader"]))
        print("%d edge(s) in the code, %d path(s) written or read" % (len(edges), len(found)))
        return 0

    if a.cmd == "publish":
        payload = json.load(open(a.payload_file, encoding="utf-8")) if a.payload_file else {}
        path, env = publish(a.repo, a.topic, a.frm, payload)
        print("published %s seq %d" % (os.path.relpath(path, a.repo), env["seq"]))
        return 0

    if a.cmd == "consume":
        res = consume(a.repo, a.topic, a.lane, gate_decision)
        if res == 2:
            return 2
        path, doc = res
        print("consumed %s: %s" % (os.path.relpath(path, a.repo), doc["decision"]))
        return 0

    if a.cycle:
        return cycle(a.repo)

    table = load_table(a.repo)
    if a.write:
        if table is None:
            print("CANNOT RUN: %s is missing" % TABLE)
            return 2
        open(os.path.join(a.repo, PAGE), "w", encoding="utf-8").write(render(table, found))
        print("wrote %s: %s" % (PAGE, counts(table, found)))
        return 0

    defects = check(a.repo, table, found)
    for x in defects:
        print("DEFECT: %s" % x)
    c = counts(table, found)
    print("%d edge(s): %d machine, %d human, %d created 2026-12-13; %d lane(s) named; %d defect(s)"
          % (c["edges"], c["machine"], c["human"], c["created_tonight"], c["lanes_named"], len(defects)))
    return 1 if defects else 0


if __name__ == "__main__":
    sys.exit(main())

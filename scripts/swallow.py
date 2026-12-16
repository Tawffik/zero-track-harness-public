#!/usr/bin/env python3
"""swallow.py - count the places a workflow step's failure does not fail the run.

Three shapes are counted: a fallback echo, a bare `|| true` / `|| :`, and `continue-on-error: true`.

The count is not the finding. The finding is which of them guard the tool the run
exists to use: a step that installs nuclei and ends in a fallback echo leaves the run green
with the scanner absent, and the log says "live verification unavailable" inside a
passing run. Those are separated from the swallows that are deliberate for optional
steps, and the second group is reported by count only, so it stops growing unnoticed.

The counted set has a blind spot and says so: a swallow is matched to a tool by its own line, or by the
three lines after a `continue-on-error`, so a step whose `run:` is three hundred lines long hides its own
`continue-on-error` behind it. Those are found by a second, wider window - a tool name anywhere in the step
the swallow sits in - and are PRINTED, NOT COUNTED. They do not change the exit code until they have been
baselined deliberately; a number that turns a push red the moment it is first measured is a number nobody
reads twice.

  python3 scripts/swallow.py --feed _shared --out SWALLOWS.md     # report
  python3 scripts/swallow.py --feed _shared --fail-on-guarded     # the gate
  python3 scripts/swallow.py --prove                              # the planted cases, then the tree

Exit codes:
  0  no guarded swallow outside the baseline
  1  a guarded swallow that the baseline does not carry, or a baseline row that matches nothing any more
  3  CANNOT CHECK: the feed is absent, unreadable or not JSON. Nothing was counted, and a 3 is not a verdict.

The baseline is how a guarded swallow that belongs to another lane's file stays visible without turning every push
red: one row per known swallow, naming the owner and the date it is reviewed. A row whose swallow is gone is a
failure, not a pass, so the number can only go down.
"""

import argparse
import json
import os
import re
import sys
import tempfile

SWALLOW = re.compile(r"\|\|\s*(echo|true|:)")
CONTINUE = re.compile(r"continue-on-error:\s*true")

# Tools a run exists for. A swallow on a line that names one of these, or on an
# install step, is a guarded swallow.
TOOLS = ("nuclei", "subfinder", "ffuf", "amass", "notify", "mitmproxy", "httpx",
         "pytest", "pip install", "npm ci", "npm install", "go install", "git pull")


def scan(path):
    hits = []
    name = os.path.basename(path)
    lines = open(path).read().splitlines()
    for i, line in enumerate(lines, 1):
        s = line.strip()
        if CONTINUE.search(s):
            hits.append({"line": i, "text": s, "kind": "continue-on-error", "guarded": False})
            continue
        if SWALLOW.search(s):
            # a count that defaults to 0 when the file is absent is not a guard on a tool
            counting = bool(re.match(r"^[A-Z_]+=\$\(", s)) and re.search(r"wc -l|grep -c", s)
            guarded = (not counting) and any(t in s for t in TOOLS)
            hits.append({"line": i, "text": s, "kind": "||", "guarded": guarded})
    # a continue-on-error on a step whose next lines install a tool is guarded too
    for h in hits:
        if h["kind"] == "continue-on-error":
            window = " ".join(lines[h["line"] - 1: h["line"] + 4])
            if any(t in window for t in TOOLS):
                h["guarded"] = True
    # the wider window: a tool name anywhere in the step this swallow sits in. Reported, not counted.
    starts = [i for i, l in enumerate(lines) if re.match(r"^      - name:", l)]
    for h in hits:
        if h["guarded"]:
            h["wide"] = False
            continue
        idx = h["line"] - 1
        st = max([s for s in starts if s <= idx], default=0)
        en = min([s for s in starts if s > idx], default=len(lines))
        body = "\n".join(lines[st:en])
        tool = next((t for t in TOOLS if t in body), None)
        h["wide"] = tool is not None
        h["wide_tool"] = tool
        h["wide_step"] = lines[st].strip()[:80] if st < len(lines) else ""
    return name, hits


def collect(feed):
    """(total, guarded hits, per-file rows) from feed/workflow-src.json, or None when it cannot be read."""
    path = os.path.join(feed, "workflow-src.json")
    if not os.path.isfile(path):
        print(f"CANNOT CHECK: no feed at {path}, so there is nothing to count")
        print("Not a verdict on the workflows: nothing was counted.")
        return None
    try:
        src = json.load(open(path))
    except (OSError, ValueError) as e:
        print(f"CANNOT CHECK: the feed at {path} is not readable JSON ({e})")
        print("Not a verdict on the workflows: nothing was counted.")
        return None
    if not isinstance(src, dict):
        print(f"CANNOT CHECK: the feed at {path} is not an object of workflow bodies")
        print("Not a verdict on the workflows: nothing was counted.")
        return None
    total, guarded, wide, per_file = 0, [], [], []
    coe_total = coe_matched = 0
    for key, body in sorted(src.items()):
        tmp = os.path.join(tempfile.gettempdir(), "swallow-" + key.replace("/", "_"))
        open(tmp, "w").write(body)
        _name, hits = scan(tmp)
        os.remove(tmp)
        total += len(hits)
        g = [h for h in hits if h["guarded"]]
        guarded += [{"file": key, **h} for h in g]
        wide += [{"file": key, **h} for h in hits if h.get("wide")]
        coe = [h for h in hits if h["kind"] == "continue-on-error"]
        coe_total += len(coe)
        coe_matched += len([h for h in coe if h["guarded"] or h.get("wide")])
        per_file.append((key, len(hits), len(g)))
    vocab = {"names": len(TOOLS), "coe_total": coe_total, "coe_matched": coe_matched}
    return total, guarded, wide, per_file, vocab


def apply_baseline(guarded, baseline):
    """(rows not carried by the baseline, baseline rows that matched nothing)."""
    left = list(guarded)
    stale = []
    for row in baseline:
        want = int(row.get("count", 1))
        matched = 0
        for h in list(left):
            if h["file"] == row["file"] and row["text"] in h["text"]:
                left.remove(h)
                matched += 1
                if matched == want:
                    break
        if matched < want:
            stale.append({**row, "matched": matched})
    return left, stale


def report(total, guarded, per_file, feed, out, wide=()):
    L = ["# Swallowed step failures", "",
         f"Counted across {len(per_file)} workflow files in the estate's owned repos: "
         f"**{total} places where a step's failure does not fail the run**, of which "
         f"**{len(guarded)} guard the tool the run exists to use**.", "",
         "| workflow | swallows | of which guarded |", "| --- | --- | --- |"]
    for key, n, g in sorted(per_file, key=lambda x: -x[1]):
        if n:
            L.append(f"| {key} | {n} | {g} |")
    L += ["", f"## The {len(guarded)} that guard a tool the run exists for", "",
          "| workflow | line | step |", "| --- | --- | --- |"]
    for h in guarded:
        L.append(f"| {h['file']} | {h['line']} | {h['text'][:120].replace('|', '/')} |")
    if wide:
        L += ["", f"## {len(wide)} more the wider window sees, reported and not counted", "",
              "A swallow inside a step whose `run:` names a tool the run exists for. Not counted until a baseline "
              "row is written deliberately: a number that reds a push the day it is first measured is a number "
              "nobody reads twice.", "",
              "| workflow | line | swallow | step |", "| --- | --- | --- | --- |"]
        for h in wide:
            L.append(f"| {h['file']} | {h['line']} | {h['text'][:110].replace('|', '/')} | "
                     f"{h.get('wide_step', '')[:60].replace('|', '/')} |")
    L += ["", "## Method, and what this does not say", "",
          "A swallow is a fallback echo, a bare `|| true` / `|| :`, or `continue-on-error: true`. A swallow is marked "
          "guarded when its own line, or the three lines after a `continue-on-error`, names a tool the run "
          "installs or calls. That is a text test, so it will miss a guard written as a separate shell "
          "function and it will over-count a line that mentions a tool in a comment. It is a floor, not a "
          "census.", ""]
    if out:
        open(out, "w").write("\n".join(L) + "\n")


def one_run(feed, baseline_path, fail_on_guarded, out=None, quiet=False):
    got = collect(feed)
    if got is None:
        return 3
    total, guarded, wide, per_file, vocab = got
    baseline = []
    if baseline_path:
        if not os.path.isfile(baseline_path):
            print(f"CANNOT CHECK: the baseline at {baseline_path} is not there, so known rows cannot be told from new")
            print("Not a verdict on the workflows: nothing was compared.")
            return 3
        try:
            baseline = json.load(open(baseline_path)).get("rows", [])
        except (OSError, ValueError) as e:
            print(f"CANNOT CHECK: the baseline at {baseline_path} is not readable JSON ({e})")
            print("Not a verdict on the workflows: nothing was compared.")
            return 3
    new, stale = apply_baseline(guarded, baseline)
    report(total, guarded, per_file, feed, out, wide)
    if not quiet:
        print(f"{total} swallows across {len(per_file)} workflow files; {len(guarded)} guard the tool the run exists for")
        for h in guarded[:15]:
            print(f"  {h['file']}:{h['line']}  {h['text'][:100]}")
        if baseline:
            print(f"  {len(guarded) - len(new)} carried by the baseline as another lane's debt, {len(new)} new")
        if wide:
            coe = [h for h in wide if h["kind"] == "continue-on-error"]
            print(f"reported, not counted: {len(wide)} more swallow(s) whose step names a tool the run exists for "
                  f"beyond the three-line window - {len(coe)} of them a step-level continue-on-error, which means "
                  f"the whole step cannot fail, and {len(wide) - len(coe)} a fallback inside such a step")
            for h in wide[:20]:
                print(f"  {h['file']}:{h['line']}  {h['text'][:90]}  [step: {h['wide_step']}]")
            if len(wide) > 20:
                print(f"  ... {len(wide) - 20} more, all of them written by --out")
        print(f"vocabulary: {vocab['names']} names ({', '.join(TOOLS)}), so {vocab['coe_matched']} of "
              f"{vocab['coe_total']} step-level continue-on-error in the feed are seen and the rest are outside it. "
              f"A green here does not cover the ones outside it, and the number above is a floor, not a census.")
    if not fail_on_guarded:
        return 0
    if stale:
        for row in stale:
            print(f"FAIL: baseline row {row['file']} '{row['text']}' matches {row['matched']} of {row.get('count', 1)} "
                  f"- that swallow is gone, so the row comes out (owner {row.get('owner', 'unnamed')})")
    if new:
        for h in new:
            print(f"FAIL: guarded swallow {h['file']}:{h['line']}  {h['text'][:100]}")
    if stale or new:
        print("FAIL: guarded swallows present that the baseline does not carry, or baseline rows that no longer match")
        return 1
    return 0


PROVE = [
    ("a step that installs nuclei and ends in a fallback echo", {"r/w.yml": "steps:\n  - run: bash install_nuclei.sh || echo nope\n"}, True, 1),
    ("a workflow with no swallow", {"r/clean.yml": "steps:\n  - run: bash install_nuclei.sh\n"}, True, 0),
    ("a fallback echo on a tool the run does not exist for", {"r/opt.yml": "steps:\n  - run: echo hello || echo nope\n"}, True, 0),
]


def prove():
    ok = 0
    for name, src, fail_on, want in PROVE:
        d = tempfile.mkdtemp(prefix="swallow-prove-")
        json.dump(src, open(os.path.join(d, "workflow-src.json"), "w"))
        got = one_run(d, None, fail_on, quiet=True)
        good = got == want
        ok += good
        print(f"  prove: {name} -> exit {got}, wanted {want}  {'ok' if good else 'WRONG'}")
    # the baseline carries a known row, and a row that matches nothing is a failure
    d = tempfile.mkdtemp(prefix="swallow-prove-")
    json.dump({"r/w.yml": "steps:\n  - run: bash install_nuclei.sh || echo nope\n"}, open(os.path.join(d, "workflow-src.json"), "w"))
    b = os.path.join(d, "baseline.json")
    json.dump({"rows": [{"file": "r/w.yml", "text": "install_nuclei.sh", "owner": "the lane that owns r", "review": "2026-12-16"}]}, open(b, "w"))
    got = one_run(d, b, True, quiet=True)
    ok += got == 0
    print(f"  prove: the same swallow carried by the baseline -> exit {got}, wanted 0  {'ok' if got == 0 else 'WRONG'}")
    json.dump({"rows": [{"file": "r/w.yml", "text": "install_nuclei.sh", "owner": "x", "review": "2026-12-16"}]}, open(b, "w"))
    json.dump({"r/other.yml": "steps:\n  - run: true\n"}, open(os.path.join(d, "workflow-src.json"), "w"))
    got = one_run(d, b, True, quiet=True)
    ok += got == 1
    print(f"  prove: a baseline row whose swallow is gone -> exit {got}, wanted 1  {'ok' if got == 1 else 'WRONG'}")
    # a feed that is absent is not a verdict
    got = one_run(tempfile.mkdtemp(prefix="swallow-prove-"), None, True, quiet=True)
    ok += got == 3
    print(f"  prove: no feed -> exit {got}, wanted 3  {'ok' if got == 3 else 'WRONG'}")
    print(f"prove: {ok}/{len(PROVE) + 3} cases hold")
    return 0 if ok == len(PROVE) + 3 else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--feed", default="_shared")
    ap.add_argument("--out", default="")
    ap.add_argument("--baseline", default="scripts/swallow-baseline.json")
    ap.add_argument("--fail-on-guarded", action="store_true")
    ap.add_argument("--prove", action="store_true")
    a = ap.parse_args()

    if a.prove:
        rc = prove()
        if rc:
            print("prove FAILED: a planted case did not behave, so this gate cannot be trusted on the tree")
            return rc
        print("prove: planted cases hold; now the tree")
        if not a.fail_on_guarded:
            return 0

    return one_run(a.feed, a.baseline, a.fail_on_guarded, a.out)


if __name__ == "__main__":
    sys.exit(main())

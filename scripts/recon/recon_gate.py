#!/usr/bin/env python3
"""recon-gate - the refusal is a check, not a habit.

Reds a recon output directory when:
  R1 a PATHS.tsv row is not 5 fields (host, path, tool, source, status) - provenance is not optional
  R2 a row's tool is not one of the lane's tools - an unattributed path cannot be reproduced
  R3 a row's host is refused by the scope gate - the fuzz lane must never be handed an out-of-scope host
  R4 a FUZZ-TARGETS.txt URL is refused by the scope gate
  R5 no dated run page (YYYY-MM-DD-<source>.md) exists - an undated run is not a record

  python3 recon_gate.py --slug cloudinary --paths out/cloudinary/PATHS.tsv \
      --fuzz out/cloudinary/FUZZ-TARGETS.txt --recon-dir out/cloudinary/recon \
      --scope-md scope/cloudinary-scope.md --authority scope/authoritative_scope.yaml
  python3 recon_gate.py --prove ...    # the refusals first: a gate nobody has seen refuse is a claim
"""
from __future__ import annotations
import argparse, os, re, shutil, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scope_gate import Gate

TOOLS = {"subfinder", "crt", "certspotter", "gau", "waybackurls", "cdx", "httpx", "katana", "jsminer"}
PAGE = re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.md$")


def judge(gate, paths_file, fuzz_file, recon_dir):
    red = []
    if not os.path.exists(paths_file):
        return ["R0 no PATHS.tsv at %s" % paths_file]
    for i, line in enumerate(open(paths_file), 1):
        if i == 1 and line.startswith("host\t"):
            continue
        f = line.rstrip("\n").split("\t")
        if len(f) != 5 or not all(x.strip() for x in f[:4]):
            red.append("R1 line %d is not 5 non-empty fields: %r" % (i, line[:80]))
            continue
        host, path, tool, _source, _status = f
        if tool not in TOOLS:
            red.append("R2 line %d tool %r is not a lane tool" % (i, tool))
        ok, reason, _b, _p = gate.admit("https://%s%s" % (host, path))
        if not ok:
            red.append("R3 line %d host %s refused: %s" % (i, host, reason))
    if fuzz_file and os.path.exists(fuzz_file):
        for i, line in enumerate(open(fuzz_file), 1):
            u = line.strip()
            if not u:
                continue
            ok, reason, _b, _p = gate.admit(u)
            if not ok:
                red.append("R4 FUZZ-TARGETS line %d %s refused: %s" % (i, u, reason))
    if not os.path.isdir(recon_dir) or not any(PAGE.match(n) for n in os.listdir(recon_dir)):
        red.append("R5 no dated run page in %s" % recon_dir)
    # The triage files are the queue a lane actually reads, so they are judged with the rest of the stage.
    red.extend(triage_refusals(gate, os.path.join(recon_dir, "extracted", "triage") if recon_dir else ""))
    return red


TRIAGE_URL = re.compile(r"https?://([A-Za-z0-9][A-Za-z0-9._-]*)(/[^\s`)\"'<>]*)?")
# The files a lane opens to decide what to work: a promotion lives here. Everything else in the triage folder is
# analysis, and an analysis file that quotes an off-scope URL is not a queue entry.
TRIAGE_QUEUES = {"EASY_WINS.md", "hunter_queue.md", "EXPOSURE_QUEUE.md", "OPPORTUNITY.md", "DISCLOSURE_DESK.md"}
OUT_OF_SCOPE = re.compile(r"out[ -]of[ -]scope|not in scope|excluded", re.I)
# A namespace or a schema is not a host anybody can send a request to; counting one as a promotion outside the
# allowlist is the kind of false positive that teaches a lane to ignore the gate.
NOT_A_HOST = {"www.sitemaps.org", "sitemaps.org", "www.w3.org", "w3.org", "schemas.android.com", "ns.adobe.com"}
SCHEMA_PATH = re.compile(r"^/(schemas|schema|ns|xmlns)/", re.I)


def triage_refusals(gate, triage_dir):
    """Every host a triage file promotes, joined against the programme's own allowlist.

    The triage files (`EASY_WINS.md`, `hunter_queue.md`, the derived probes) are written by hand, so nothing in
    them passes the gate on the way in. On 2026-12-12 the cloudinary triage promoted four source maps on
    `product-gallery.cloudinary.com` and `app-gallery.cloudinary.com`, neither of which the programme's page
    lists: a lane trusting that file spends its first requests out of scope and anything found there cannot be
    filed. The join belongs here because `Gate.admit` is the one place a host is admitted - a file is not a
    decision point, the gate is.
    """
    red = []
    if not triage_dir or not os.path.isdir(triage_dir):
        return red
    for name in sorted(os.listdir(triage_dir)):
        if not name.endswith(".md") or name not in TRIAGE_QUEUES:
            continue
        seen = set()
        for line in open(os.path.join(triage_dir, name), encoding="utf-8", errors="replace"):
            # A line that already says the host is out of scope is the marking the note asked for, not a
            # promotion: judging it would make the gate red for agreeing with it.
            if OUT_OF_SCOPE.search(line):
                continue
            for host, path in TRIAGE_URL.findall(line):
                if host.lower() in NOT_A_HOST or SCHEMA_PATH.match(path or ""):
                    continue
                if (host, path) in seen:
                    continue
                seen.add((host, path))
                ok, reason, _b, _p = gate.admit("https://%s%s" % (host, path or "/"))
                if not ok:
                    red.append("T1 %s promotes %s%s: not_in_allowlist (%s)" % (name, host, path or "/", reason))
    return red


def prove(gate):
    ok = 0
    tmp = tempfile.mkdtemp(prefix="recon-gate-prove-")
    good = os.path.join(tmp, "good")
    os.makedirs(os.path.join(good, "recon"))
    open(os.path.join(good, "recon", "2026-12-10-katana.md"), "w").write("# page\n")
    open(os.path.join(good, "PATHS.tsv"), "w").write("host\tpath\ttool\tsource\tstatus\napi.cloudinary.com\t/\thttpx\tprobe\t403\n")
    open(os.path.join(good, "FUZZ-TARGETS.txt"), "w").write("https://cloudinary.com/console\n")
    cases = [
        ("clean output is accepted", [], judge(gate, os.path.join(good, "PATHS.tsv"), os.path.join(good, "FUZZ-TARGETS.txt"), os.path.join(good, "recon"))),
        ("a row with no provenance is refused", ["R1"],
         judge(gate, _plant(tmp, "noprov", "api.cloudinary.com\t/\n"), "", os.path.join(good, "recon"))),
        ("a tool outside the lane is refused", ["R2"],
         judge(gate, _plant(tmp, "badtool", "api.cloudinary.com\t/\tmanual\tprobe\t200\n"), "", os.path.join(good, "recon"))),
        ("an out-of-scope host is refused", ["R3"],
         judge(gate, _plant(tmp, "oos", "support.cloudinary.com\t/\thttpx\tprobe\t200\n"), "", os.path.join(good, "recon"))),
        ("an undated run page is refused", ["R5"],
         judge(gate, os.path.join(good, "PATHS.tsv"), "", tmp)),
        ("a triage file promoting a host outside the allowlist is refused",
         ["T1", "not_in_allowlist", "product-gallery.cloudinary.com"],
         judge(gate, os.path.join(good, "PATHS.tsv"), "", _plant_triage(tmp, good))),
        ("a triage file that stays inside the allowlist passes",
         [],
         judge(gate, os.path.join(good, "PATHS.tsv"), "", _plant_triage(tmp, good, inside=True))),
    ]
    for label, want, got in cases:
        passed = all(w in " ".join(got) for w in want) if want else not got
        ok += passed
        print("%s  %s%s" % ("PASS" if passed else "FAIL", label,
                            "" if passed else "  got: %s" % (got[:2],)))
    shutil.rmtree(tmp, ignore_errors=True)
    return 0 if ok == len(cases) else 1


def _plant_triage(tmp, good, inside=False):
    """A recon dir whose triage file promotes one host: inside the allowlist, or the one the note named."""
    d = os.path.join(tmp, "triage-in" if inside else "triage-out")
    triage = os.path.join(d, "extracted", "triage")
    os.makedirs(triage, exist_ok=True)
    shutil.copy(os.path.join(good, "recon", "2026-12-10-katana.md"), os.path.join(d, "2026-12-10-katana.md"))
    os.makedirs(os.path.join(d, "recon"), exist_ok=True)
    shutil.copy(os.path.join(good, "recon", "2026-12-10-katana.md"), os.path.join(d, "recon", "2026-12-10-katana.md"))
    host = "api.cloudinary.com" if inside else "product-gallery.cloudinary.com"
    open(os.path.join(triage, "EASY_WINS.md"), "w").write(
        "# Easy wins\n\n- exposure_signature (1): `http://%s/1.2.3/all.js.map`\n" % host)
    return d


def _plant(tmp, name, body):
    d = os.path.join(tmp, name)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "PATHS.tsv")
    open(p, "w").write("host\tpath\ttool\tsource\tstatus\n" + body)
    return p


def all_triage(repo="."):
    """Every programme whose recon produced a triage queue, judged against its own allowlist.

    This is what the push loop runs. A programme with no scope.md is judged on its authority alone, which is what
    Gate already does when one source is missing, and it says so in the refusal rather than passing quietly.
    """
    total = 0
    programmes = os.path.join(repo, "programmes")
    for slug in sorted(os.listdir(programmes)) if os.path.isdir(programmes) else []:
        triage = os.path.join(programmes, slug, "recon", "extracted", "triage")
        if not os.path.isdir(triage):
            continue
        scope_md = os.path.join(programmes, slug, "scope.md")
        authority = os.path.join(programmes, slug, "scope.json")
        gate = Gate(slug, scope_md, authority if os.path.exists(authority) else "")
        red = triage_refusals(gate, triage)
        total += len(red)
        for r in red:
            print("recon-gate/1  RED  %s: %s" % (slug, r))
    print("recon-gate/1  %s  %d promotion(s) outside the allowlist" % ("RED" if total else "CLEAN", total))
    return 1 if total else 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".", help="repository root, for --all-triage")
    ap.add_argument("--slug", default="")
    ap.add_argument("--scope-md", default="")
    ap.add_argument("--authority", default="")
    ap.add_argument("--paths", default="")
    ap.add_argument("--fuzz", default="")
    ap.add_argument("--recon-dir", default="")
    ap.add_argument("--triage-dir", default="", help="judge the triage queue files alone, against the allowlist")
    ap.add_argument("--all-triage", action="store_true",
                    help="judge every programme's triage queue in the repository, the way the push loop runs it")
    ap.add_argument("--prove", action="store_true")
    a = ap.parse_args(argv)
    if a.all_triage:
        return all_triage(a.repo)
    if not a.slug or not a.scope_md:
        # With no programme named, the honest default is every programme's queue: that is what the push loop
        # wants, and a gate that errors on the loop's own invocation measures nothing.
        return all_triage(a.repo)
    gate = Gate(a.slug, a.scope_md, a.authority)
    if a.prove:
        return prove(gate)
    if a.all_triage:
        return all_triage(a.repo)
    if a.triage_dir:
        red = triage_refusals(gate, a.triage_dir)
        for r in red:
            print("recon-gate/1  RED  %s" % r)
        print("recon-gate/1  %s  %d promotion(s) outside the allowlist" % ("RED" if red else "CLEAN", len(red)))
        return 1 if red else 0
    red = judge(gate, a.paths, a.fuzz, a.recon_dir)
    for r in red:
        print("recon-gate/1  RED  %s" % r)
    print("recon-gate/1  %s  %d refusal(s)" % ("RED" if red else "CLEAN", len(red)))
    return 1 if red else 0


if __name__ == "__main__":
    sys.exit(main())

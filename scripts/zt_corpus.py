#!/usr/bin/env python3
"""Replay reworded duplicates against the record.

The point of this file is to be honest about what it measures. A candidate row lives
in the record. If the record being searched still contains that candidate, then every
variant of it matches itself and the score is a tautology. So by default the record is
read with candidate rows removed: what is left is what we have actually claimed and
what we have actually produced, which is what a new lane's candidate must not repeat.

  --include-candidates   put the candidates back in. Only for showing the tautology,
                         never for quoting a rate.

Output: caught out of total, then every miss with the variant text and the guard's
answer, then per-case counts. A miss is the interesting line.
"""
from __future__ import annotations
import argparse, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zt_dupe as D

SYN = {"authorization": ["access control", "permission handling"],
       "misconfiguration": ["configuration weakness", "settings flaw"],
       "xss": ["cross-site scripting", "script injection"],
       "serves": ["hands out", "delivers"], "reads": ["exposes", "returns"],
       "blocks": ["rejects", "refuses"], "allows": ["permits", "lets"],
       "private": ["non-public", "restricted"],
       "unauthenticated": ["without a session", "with no login"],
       "contributor": ["low-privilege author", "contributor-level user"],
       "registry": ["proxy store", "artifact proxy"], "filter": ["blocklist", "guard"],
       "handler": ["endpoint", "route"], "token": ["credential", "key"],
       "organization": ["org", "tenant"]}


def reword(text, rng, level):
    out = []
    for w in text.split():
        bare = w.strip(".,;:").lower()
        if bare in SYN and rng.random() < (0.5 * level):
            out.append(rng.choice(SYN[bare]))
        else:
            out.append(w)
    if level >= 3:
        out = out[::2] + out[1::2]
    return " ".join(out)


def variants(asset, klass, what, rng):
    return [("host-case", asset.upper(), klass, what),
            ("sentence-order", asset, klass, " ".join(reversed(re.split(r"(?<=[.;])\s+", what)))),
            ("class-synonym", asset, SYN.get(klass.lower(), [klass])[0], what),
            ("param-names", asset, klass, re.sub(r"\b[A-Za-z]+[A-Z][A-Za-z]+\b", "renamedParam", what)),
            ("light-paraphrase", asset, klass, reword(what, rng, 1)),
            ("heavy-paraphrase", asset, klass, reword(what, rng, 2)),
            ("class-synonym+heavy", asset, SYN.get(klass.lower(), [klass])[0], reword(what, rng, 3))]


def intended_rows(cand_path, record, repo="."):
    """The record rows that describe THIS finding, resolved by the finding's own folder.

    Wording-independent: a submissions row whose file lives in the same finding folder as
    the candidate is that finding's record. A catch by any other row is a catch for the
    wrong reason, and is counted separately.
    """
    folder = os.path.dirname(os.path.abspath(cand_path))
    evidence = ""
    rows = D.rows_from(cand_path)
    if rows and len(rows[0]) > 4:
        evidence = rows[0][4]
    out = []
    for h in record:
        rowfile = h.get("file") or ""
        if not rowfile:
            continue
        if os.path.dirname(os.path.abspath(os.path.join(repo, rowfile))) == folder:
            out.append(h["source"])
            continue
        base = os.path.basename(rowfile)
        stem = os.path.splitext(base)[0]
        if base and (base in evidence or (len(stem) > 8 and stem in evidence)):
            out.append(h["source"])
    return out


def best_overlap(probe, record):
    """For a miss: which record row came closest, and why it did not match."""
    best, why = None, "no record row on this site at all"
    for h in record:
        if not h.get("asset"):
            continue
        if D.site(h.get("asset")) != D.site(probe.get("asset")):
            continue
        shared = D.tokens(probe.get("what")) & D.tokens(h.get("what"))
        if best is None or len(shared) > best[1]:
            best = (h, len(shared))
        if not shared:
            why = f"same site, zero shared tokens: {h['source']}"
    if best:
        shared = D.tokens(probe.get("what")) & D.tokens(best[0].get("what"))
        why = f"{best[0]['source']} shares {len(shared)} tokens" + (
            f" ({', '.join(sorted(shared))[:80]})" if shared else "")
    return why


def main(argv):
    ap = argparse.ArgumentParser(prog="zt_corpus")
    ap.add_argument("--repo", required=True)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--include-candidates", action="store_true",
                    help="score the record against itself; the number is a tautology and must not be quoted")
    ap.add_argument("--verbose", action="store_true", help="print every caught variant too")
    a = ap.parse_args(argv)
    rng = random.Random(a.seed)

    cases = []
    for prog in sorted(os.listdir(os.path.join(a.repo, "programmes"))):
        fdir = os.path.join(a.repo, "programmes", prog, "findings")
        if not os.path.isdir(fdir):
            continue
        for name in sorted(os.listdir(fdir)):
            folder = os.path.join(fdir, name)
            if os.path.isfile(os.path.join(folder, "NOT-A-CANDIDATE.md")):
                continue
            c = D.candidate_row(folder)
            if c:
                c["_path"] = os.path.join(folder, "CANDIDATE.md")
                cases.append((prog, name, c))
    if not cases:
        print("no candidates to seed from: nothing to test")
        return 3

    hist = D.collect_history(a.repo)
    have, sub = D.submitted(a.repo)
    _rows = {r[0]: (r[5] if len(r) > 5 else "") for r in D.rows_from(os.path.join(a.repo, "submissions", "_SUBMITTED.md"))}
    for h in sub:
        h["file"] = _rows.get(h["source"].rsplit(" ", 1)[-1], "")
    record = hist if a.include_candidates else [h for h in hist if not h.get("is_candidate")]
    record = record + sub
    df, site_n = D.token_df(record)
    print("mode: " + ("RECORD + CANDIDATES (self-comparison, not a rate)" if a.include_candidates
                      else "RECORD ONLY (candidates excluded)"))
    print(f"record rows searched: {len(record)}  ({len(hist)} from claims and candidates, "
          f"{len(sub)} from submissions/_SUBMITTED.md)")
    print(f"candidates: {len(cases)}   transformations per candidate: 7   variants: {len(cases) * 7}")
    print()

    total = caught = 0
    misses, per_case, correct_clear = [], {}, []
    correct, incidental, noise = [0], [], []
    def same_finding(h, asset, klass, what):
        """Is this record row about THIS finding, or merely on the same site?

        Backing and the UNKNOWN-CLOSED verdict are the same question, so they are the same
        function: a row counts when it is on the candidate's site and shares its class or
        its wording.
        """
        return bool(h.get("asset")) and D.site(h.get("asset")) == D.site(asset) \
            and not h.get("is_candidate") \
            and ((h.get("class") or "").strip().lower() == klass.strip().lower()
                 or bool(D.tokens(h.get("what")) & D.tokens(what)))

    for prog, name, c in cases:
        # Is there a produced record for THIS finding at all? Until 2026-12-09 this asked only
        # whether the site had any submitted row (`D.site(c["asset"]) in sub_sites`), and that
        # was wrong: a record for the site is not a record for the finding. Superdrug carries
        # S-015 ("cross-application App ID manipulation", informative, withdrawn 2026-03-31)
        # and the candidate on that host is `session_not_invalidated` - a different bug on the
        # same host - so the site-level rule asserted a duplicate that does not exist and then
        # scored the guard's correct CLEAR as a miss, 0/7. Backing is now decided the same way
        # the duplicate verdict is: same site and same class or wording. Without such a row the
        # true answer is "not a duplicate" and a CLEAR is correct rather than a miss.
        backed = any(same_finding(h, c["asset"], c["class"], c["what"]) for h in record)
        per_case[(prog, name)] = [0, 0, backed]
        for label, asset, klass, what in variants(c["asset"], c["class"], c["what"], rng):
            total += 1
            per_case[(prog, name)][1] += 1
            probe = {"asset": asset, "class": klass, "what": what}
            hits = []
            for h in record:
                if h.get("path") and os.path.abspath(h["path"]) == os.path.abspath(c["_path"]):
                    continue
                ok, reason = D.similar(probe, h, None, df, site_n)
                if ok:
                    hits.append((h["source"], reason))
            same = any(same_finding(h, asset, klass, what) for h in record)
            verdict = "DUPLICATE" if hits else ("UNKNOWN-CLOSED" if same else "CLEAR")
            if not backed:
                correct_clear.append((prog, name, label, verdict))
                if verdict == "DUPLICATE":
                    per_case[(prog, name)][0] += 1
                continue
            if verdict == "DUPLICATE":
                caught += 1
                per_case[(prog, name)][0] += 1
                want = intended_rows(c["_path"], record, a.repo)
                got = [s for s, _ in hits]
                if any(w in got for w in want):
                    correct[0] += 1
                else:
                    incidental.append((prog, name, label, got, want))
                noise.append(len([g for g in got if g not in want]))
                if a.verbose:
                    print(f"  CAUGHT  {prog}/{name}  {label}  <- {hits[0][0]}  [{hits[0][1]}]")
            else:
                misses.append((prog, name, label, asset, klass, what, verdict,
                               hits, best_overlap(probe, record)))
    backed_total = sum(v[1] for v in per_case.values() if v[2])
    print(f"record-backed cases: {backed_total} variants (the only ones with a true answer of duplicate)")
    print(f"blocked {caught} of {backed_total}")
    print(f"  caught by the row that IS this finding: {correct[0]}")
    print(f"  caught only by some other row:         {len(incidental)}")
    if noise:
        print(f"  other rows named on each catch, avg:   {sum(noise)/len(noise):.1f}")
    print()
    for (prog, name), (cc, tt, backed) in per_case.items():
        tag = "record-backed" if backed else "no prior record, CLEAR is correct"
        print(f"  {prog}/{name}: {cc}/{tt}  [{tag}]")
    print()
    if correct_clear:
        answers = sorted({v for _, _, _, v in correct_clear})
        print(f"not counted: {len(correct_clear)} variants of {len(correct_clear)//7} candidates with no produced "
              f"record on their site, guard answered {', '.join(answers)} - correct answer")
        print()
    if misses:
        print(f"MISSES ({len(misses)}) - the guard answered CLEAR or UNKNOWN-CLOSED to a variant whose true answer is duplicate:")
        for prog, name, label, asset, klass, what, verdict, hits, near in misses:
            print(f"\n  {prog}/{name}  transformation={label}  guard said: {verdict}")
            print(f"    asset: {asset}")
            print(f"    class: {klass}")
            print(f"    text : {what}")
            print(f"    nearest record row: {near}")
    else:
        print("no misses")
    print()
    print("A rate over this few findings is not a rate. The count is the finding; quote the")
    print("per-case counts with it or quote nothing.")
    print(f"corpus-guard: blocked {caught} of {backed_total} record-backed variants; misses {len(misses)}")
    if backed_total == 0:
        print("::notice::not measured: no record-backed candidate variants")
        return 2
    return 1 if misses else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

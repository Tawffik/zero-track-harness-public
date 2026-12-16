#!/usr/bin/env python3
"""strong-bar - a weak programme cannot enter the day, and the refusal is a command.

    python3 scripts/strong-bar.py --repo . --day zoho      # allowed, or refused with the reason
    python3 scripts/strong-bar.py --repo . --check         # every target named in today's plan passes the bar
    python3 scripts/strong-bar.py --repo . --prove         # planted cases: one passes, one is refused

His words behind the bar, and the reason each condition is in it:

  * "حجات قويه فل سكوب بيدفع عليه" (2026-11-27, `01M8F9W95QJC9S3JW1J106TN8Q`) - strong, in scope, pays. A
    programme with no stated band is not known to pay, so it does not get a day.
  * "حجات محدش يعرفها ... صب دومين جديد اند بوينت جديده" (2026-12-01, `01M8SQXD9PM1G1NT5Z12S4ZZM4`) - a real
    surface to work. A programme with no in-scope host has nothing to hunt.
  * reachability, from `_shared/SCORING-METHOD.md` part 3: a programme that needs a card, a paid plan or identity
    documents we cannot produce scores 8 or below, and that part "acts as a gate". So a programme whose own scope
    text demands KYC or a card is refused unless a collaboration route is ready to receive the payout.
  * `submissions/BURNED.md` is a note, not a refusal: it lists findings and threads, and a programme named there
    for one closed report is not a programme that cannot be worked. Refusing on it would refuse zoho because of
    one duplicate claim, which is the kind of false refusal that gets a check switched off.

`programme-tier.py` makes the `tier:` line agree with the record; `radar/radar_board.py` ranks. Neither refuses
anything. This refuses, and it is the only one that does.

Exit: 0 allowed, 1 refused or --check found a refused target in today's plan, 2 cannot run.
"""

import argparse
import json
import os
import re
import sys

IDENTITY = re.compile(r"\bKYC\b|identity document|government id|tax identity|passport|proof of address", re.I)
CARD = re.compile(r"\bcredit card\b|paid plan|paid submission|purchase required", re.I)
NONE_BAND = re.compile(r"^(none|n/a|not specified|no bounty|unknown|-)?$", re.I)


def board(repo):
    path = os.path.join(repo, "radar", "board.json")
    if not os.path.isfile(path):
        return {}
    try:
        doc = json.loads(open(path, encoding="utf-8").read())
    except Exception:
        return {}
    return {r.get("slug"): r for r in doc.get("rows") or [] if r.get("slug")}


def scope_text(repo, slug):
    path = os.path.join(repo, "programmes", slug, "scope.json")
    if not os.path.isfile(path):
        return ""
    try:
        doc = json.loads(open(path, encoding="utf-8").read())
    except Exception:
        return ""
    return " ".join(doc.get("in_scope_text") or []) + " " + " ".join(doc.get("out_of_scope_text") or [])


def collaboration_ready(repo, slug):
    path = os.path.join(repo, "_shared", "COLLABORATION.json")
    if not os.path.isfile(path):
        return False
    try:
        doc = json.loads(open(path, encoding="utf-8").read())
    except Exception:
        return False
    for r in doc.get("routes") or []:
        if r.get("programme") == slug and r.get("collaborator") and r.get("his_word") \
                and (r.get("platform_rule") or "unread").lower() != "unread":
            return True
    return False


def burned(repo, slug):
    path = os.path.join(repo, "submissions", "BURNED.md")
    if not os.path.isfile(path):
        return False
    text = open(path, encoding="utf-8", errors="replace").read().lower()
    return bool(re.search(r"\b%s\b" % re.escape(slug.lower()), text))


def judge(repo, slug):
    """The reasons a programme may not enter the day. Empty means allowed."""
    rows = board(repo)
    row = rows.get(slug)
    reasons = []
    if row is None and not os.path.isdir(os.path.join(repo, "programmes", slug)):
        return ["%s is not a programme in this tree" % slug]
    if row is None:
        reasons.append("%s is not on the radar board, so nothing ranks it: a programme with no row is not strong, "
                       "it is unmeasured" % slug)
        band = ""
        hosts = None
    else:
        band = (row.get("band") or "").strip()
        hosts = row.get("hosts")
    if NONE_BAND.match(band or "") or (row or {}).get("band_class") == "no published band":
        reasons.append("%s states no payout band: it is not known to pay, and his rule is a strong target that pays"
                       % slug)
    if hosts is not None and hosts < 1:
        reasons.append("%s has no in-scope host on the board: there is no surface to hunt" % slug)
    text = scope_text(repo, slug)
    if IDENTITY.search(text) or CARD.search(text):
        if not collaboration_ready(repo, slug):
            reasons.append("%s needs a card or identity documents and no collaboration route is ready to receive "
                           "the payout, which is the gate in SCORING-METHOD part 3" % slug)
    return reasons


def notes(repo, slug):
    """Things a lane should know that do not refuse the day."""
    out = []
    if burned(repo, slug):
        out.append("%s is named in submissions/BURNED.md; check whether it is this programme or one finding there"
                   % slug)
    return out


def today_targets(repo):
    """The programme slugs today's plan names, read from the Today block of _shared/PLAN.md."""
    path = os.path.join(repo, "_shared", "PLAN.md")
    if not os.path.isfile(path):
        return []
    text = open(path, encoding="utf-8", errors="replace").read()
    block = text.split("## Part two")[-1] if "## Part two" in text else text[-4000:]
    # The Today block also carries "Record from before the set changed" - programmes named there are history,
    # not today's targets. Only what is named before that line is the day.
    block = re.split(r"\*\*Record from before", block)[0]
    known = [d for d in os.listdir(os.path.join(repo, "programmes"))
             if os.path.isdir(os.path.join(repo, "programmes", d))]
    found = []
    for slug in known:
        if re.search(r"`programmes/%s/|\b%s\b" % (re.escape(slug), re.escape(slug)), block, re.I):
            found.append(slug)
    return sorted(set(found))


def prove():
    import shutil
    import tempfile

    root = tempfile.mkdtemp(prefix="strong-bar-")
    os.makedirs(os.path.join(root, "radar"))
    os.makedirs(os.path.join(root, "submissions"))
    os.makedirs(os.path.join(root, "_shared"))
    for slug in ("strong", "nopay", "kyc", "burned"):
        os.makedirs(os.path.join(root, "programmes", slug))
        text = ["In scope: app.%s.example" % slug]
        if slug == "kyc":
            text.append("KYC is required before a reward is paid")
        json.dump({"programme": slug.title(), "in_scope_text": text, "in_scope_hosts": ["app.%s.example" % slug]},
                  open(os.path.join(root, "programmes", slug, "scope.json"), "w"))
    json.dump({"schema": "zt-radar-board/1", "rows": [
        {"slug": "strong", "band": "P1 $2,000 / P2 $750", "hosts": 3},
        {"slug": "nopay", "band": "", "band_class": "no published band", "hosts": 3},
        {"slug": "kyc", "band": "P1 $5,000", "hosts": 2},
        {"slug": "burned", "band": "P1 $1,000", "hosts": 2},
    ]}, open(os.path.join(root, "radar", "board.json"), "w"))
    open(os.path.join(root, "submissions", "BURNED.md"), "w").write("- burned: filed twice, closed\n")
    json.dump({"schema": "zt-collaboration/1", "routes": []},
              open(os.path.join(root, "_shared", "COLLABORATION.json"), "w"))
    cases = [
        ("a programme that pays with a real surface passes", judge(root, "strong"), []),
        ("a programme with no published band is refused", len(judge(root, "nopay")) > 0, True),
        ("a KYC programme with no route is refused", any("identity" in r or "card" in r for r in judge(root, "kyc")), True),
        ("a burned name is a note, not a refusal", judge(root, "burned"), []),
        ("a programme not in the tree is refused", len(judge(root, "nope")) > 0, True),
    ]
    json.dump({"schema": "zt-collaboration/1", "routes": [{"programme": "kyc", "collaborator": "a partner",
                                                           "his_word": "01M9ABC",
                                                           "platform_rule": "\"third parties may submit\"",
                                                           "status": "open"}]},
              open(os.path.join(root, "_shared", "COLLABORATION.json"), "w"))
    cases.append(("a KYC programme with a ready route passes", judge(root, "kyc"), []))
    shutil.rmtree(root, ignore_errors=True)
    bad = 0
    for name, got, want in cases:
        ok = got == want
        bad += 0 if ok else 1
        print("%-58s %s" % (name, "ok" if ok else "FAIL got %r want %r" % (got, want)))
    return 0 if bad == 0 else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="a weak programme cannot enter the day")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--day")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--prove", action="store_true")
    args = ap.parse_args(argv)
    if not os.path.isdir(os.path.join(args.repo, "programmes")):
        print("no programmes/ under %s" % args.repo)
        return 2
    if args.prove:
        return prove()
    if args.day:
        reasons = judge(args.repo, args.day)
        if reasons:
            print("REFUSED: %s may not enter the day" % args.day)
            for r in reasons:
                print("  - %s" % r)
            return 1
        print("allowed: %s passes the strong-only bar" % args.day)
        return 0
    targets = today_targets(args.repo)
    if not targets:
        print("ok: today's plan names no programme, so there is nothing to refuse")
        return 0
    refused = 0
    for slug in targets:
        reasons = judge(args.repo, slug)
        if reasons:
            refused += 1
            print("REFUSED: %s" % slug)
            for r in reasons:
                print("  - %s" % r)
        else:
            print("allowed: %s" % slug)
            for n in notes(args.repo, slug):
                print("  note: %s" % n)
    print("%d target(s) named today, %d refused" % (len(targets), refused))
    return 1 if refused else 0


if __name__ == "__main__":
    sys.exit(main())

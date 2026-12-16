#!/usr/bin/env python3
"""target-replace - a target he cannot enter is dropped and another takes its place, by rule.

His words, 2026-12-09 21:06:22 (`01M9E366TA79PEN98GZXTWZ5W6`): "لو في تارجت مش عارف تسجل فيه ... جربت
فيه كل الطرق ومش عارف تسجل فيه وتخش باكونتين خلاص شيل بقى التارجت ده وحط مكانه تارجت ثاني".

The rule this implements, in his order and with his condition:

  1. a drop needs **the routes that were tried**, named, and at least three of them. A target is not dropped
     because the first sign-up form was confusing; his sentence says every route was tried.
  2. a drop needs a **reason in one line** that a reader can check, and the date it was decided.
  3. the replacement is **the highest-ranked programme on the board that is not already dropped** - the same
     ordering rule the board already uses, so the swap is not a second opinion about targets.
  4. the swap is **recorded**, both as a machine row and as a page a person reads, because a target that
     disappears without a row is the defect this rule exists to stop.
  5. **before a target is chosen it passes the entry gate, and the gate asks two questions of two different
     documents** (his rule, 2026-12-13, after SimScale: the Intigriti page said entry needs nothing and the
     product's own sign-up then demanded a phone number at step two). The programme page describes the
     programme; the product describes what a tester must hand over to get an account.
       a. the **clause test**: does the programme's own brief kill our method in writing - the eligibility
          clause, the class refusal, an automation limit stated as a number if it is stated at all;
       b. the **signup test**: what the product's own registration form requires as a required field - phone
          number, ID, company, region - recorded as the list of fields actually seen on the form, never as a
          sentence saying entry is easy.
     A target passes only if both come back clean. A sign-up that demands something only he can supply is
     refused at the gate and never becomes a lane, and the required-field list is kept so the next person does
     not re-discover it. The verdict is computed from the two lists, not typed: a row cannot say `pass` over a
     phone field.

    python3 scripts/target-replace.py --repo . --next
    python3 scripts/target-replace.py --repo . --gate "SimScale"   # the entry gate's verdict for one target
    python3 scripts/target-replace.py --repo . --drop "Programme" --reason "..." \\
        --routes "email sign-up, Google, GitHub" --date 2026-12-12
    python3 scripts/target-replace.py --repo . --check      # exit 1 on a drop or a gate row that breaks the rule
    python3 scripts/target-replace.py --write      # regenerate radar/TARGET-GATE.md from the gate record
    python3 scripts/target-replace.py --prove      # planted cases: the drop rule and the entry gate
Exit: 0 ok, 1 a defect, 2 cannot run (no board, no record).
"""

import argparse
import json
import os
import sys
import tempfile

BOARD = os.path.join("radar", "BOARD.md")
RECORD = os.path.join("radar", "REPLACEMENTS.json")
PAGE = os.path.join("radar", "REPLACEMENTS.md")
GATE = os.path.join("radar", "TARGET-GATE.json")
GATEPAGE = os.path.join("radar", "TARGET-GATE.md")
MIN_ROUTES = 3

# What a lane cannot hand over for itself: only he can. His message of 2026-12-13 names phone, ID, company and
# region; the rest are the same field under another label, and a form that asks for any of them refuses the
# target rather than handing a lane a sign-up it cannot finish.
SELF_ONLY = {
    "phone": "phone", "phone number": "phone", "mobile": "phone", "mobile number": "phone",
    "telephone": "phone", "msisdn": "phone", "cell": "phone",
    "id": "id", "id number": "id", "national id": "id", "identity document": "id", "government id": "id",
    "document": "id", "passport": "id", "kyc": "id", "id document": "id",
    "company": "company", "company name": "company", "organisation": "company", "organization": "company",
    "vat": "company", "vat number": "company", "tax id": "company", "tax number": "company",
    "region": "region", "country": "region", "state": "region", "province": "region",
    "address": "region", "postal code": "region", "zip": "region",
}


def board_rows(repo):
    path = os.path.join(repo, BOARD)
    if not os.path.exists(path):
        return None
    rows, inq = [], False
    for line in open(path, encoding="utf-8"):
        if line.startswith("| # |"):
            inq = True
            continue
        if not inq or not line.startswith("|"):
            continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) < 9 or not c[0].isdigit():
            continue
        rows.append({"rank": int(c[0]), "can_submit": c[1], "programme": c[2], "platform": c[3]})
    return rows


def load(repo):
    p = os.path.join(repo, RECORD)
    if not os.path.exists(p):
        return {"drops": []}
    return json.load(open(p, encoding="utf-8"))


def key(name):
    """The board writes a programme as `Cloudinary (Bugcrowd)`; the gate record writes `Cloudinary`."""
    n = " ".join(str(name or "").strip().lower().split())
    return n.split(" (")[0]


def gate_of(doc, programme):
    if doc is None:
        return None
    for row in doc.get("targets") or []:
        if key(row.get("programme")) == key(programme):
            return row
    return None


def next_target(rows, dropped, gate_doc=None):
    """The first board row he could submit to today AND that passed the entry gate.

    A target with no gate row is not tested, and an untested target is not chosen: that is the whole of the
    rule of 2026-12-13. Returns (row or None, the rows passed over and why).
    """
    skipped = []
    for r in rows:
        if r["programme"] in dropped:
            continue
        if r["can_submit"] == "no":
            skipped.append((r["programme"], "the account state says he cannot submit today"))
            continue
        if gate_doc is None:
            skipped.append((r["programme"], "no entry gate record: %s is missing" % GATE))
            continue
        g = gate_of(gate_doc, r["programme"])
        if g is None:
            skipped.append((r["programme"], "not tested at the entry gate"))
            continue
        verdict, why = gate_verdict(g)
        if verdict != "pass":
            skipped.append((r["programme"], why))
            continue
        return r, skipped
    return None, skipped


def load_gate(repo):
    if not os.path.exists(os.path.join(repo, GATE)):
        return None
    try:
        return json.load(open(os.path.join(repo, GATE), encoding="utf-8"))
    except Exception:
        return None


def field_name(x):
    return " ".join(str(x or "").strip().lower().split())


def self_only(fields):
    hits = []
    for f in fields or []:
        cat = SELF_ONLY.get(field_name(f))
        if cat and cat not in hits:
            hits.append(cat)
    return hits


def gate_verdict(row):
    """The verdict is computed from the two records, never typed. Returns (verdict, why)."""
    clause = row.get("clause") or {}
    signup = row.get("signup") or {}
    if clause.get("verdict") == "killed":
        return "refused", "the programme's own brief kills the method: %s" % (
            (clause.get("quote") or "").strip() or "no line of it is quoted")
    if clause.get("verdict") != "clean":
        return "refused", "the clause test is not clean: %r" % clause.get("verdict")
    fields = signup.get("required_fields")
    if not isinstance(fields, list):
        return "refused", "the sign-up form's required fields are not a list"
    hits = self_only(fields)
    if hits:
        return "refused", "the product's own sign-up requires %s, which only he can supply" % ", ".join(hits)
    return "pass", ""


def gate_row_defects(row, repo):
    d = []
    name = row.get("programme") or ""
    if not name:
        return ["a gate row names no programme"]
    clause = row.get("clause")
    if not isinstance(clause, dict):
        d.append("%s: no clause test" % name)
    else:
        if clause.get("verdict") not in ("clean", "killed"):
            d.append("%s: clause verdict must be clean or killed, not %r" % (name, clause.get("verdict")))
        read_in = str(clause.get("read_in") or "").strip()
        if not read_in:
            d.append("%s: the clause test cites no file or page it was read in" % name)
        elif not read_in.startswith(("http://", "https://")):
            if not os.path.exists(os.path.join(repo, read_in)):
                d.append("%s: the clause test cites %r, which is not in the tree" % (name, read_in))
        if not str(clause.get("read_on") or "").strip():
            d.append("%s: the clause test carries no date" % name)
        if clause.get("verdict") == "killed" and not str(clause.get("quote") or "").strip():
            d.append("%s: the brief kills the method and no line of it is quoted" % name)
        lim = clause.get("automation_limit")
        if lim is not None and not str(lim).strip():
            d.append("%s: automation_limit is set and empty; write the number or null" % name)
    signup = row.get("signup")
    if not isinstance(signup, dict):
        d.append("%s: no signup test" % name)
    else:
        fields = signup.get("required_fields")
        if isinstance(fields, str):
            d.append("%s: the required fields are a sentence, not a list: %r" % (name, fields[:60]))
        elif not isinstance(fields, list):
            d.append("%s: no required-field list: the product's form was not read" % name)
        elif not fields:
            d.append("%s: the required-field list is empty: a form with no required fields was not read" % name)
        for f in (fields if isinstance(fields, list) else []):
            if len(field_name(f)) > 40:
                d.append("%s: %r is a sentence, not a field name" % (name, str(f)[:60]))
        if not str(signup.get("seen_on") or "").strip():
            d.append("%s: the signup test carries no date" % name)
    want, why = gate_verdict(row)
    if row.get("verdict") != want:
        d.append("%s: the row says %r but the two tests give %r (%s)" % (name, row.get("verdict"), want, why))
    return d


def gate_defects(doc, repo):
    if doc is None:
        return ["%s is missing: nothing says which target passed the entry gate" % GATE]
    out, seen = [], set()
    for row in doc.get("targets") or []:
        n = key(row.get("programme"))
        if n and n in seen:
            out.append("%s has two gate rows: one target, one verdict" % row.get("programme"))
        seen.add(n)
        out.extend(gate_row_defects(row, repo))
    return out


def gate_render(doc):
    rows = doc.get("targets") or []
    passed = [r for r in rows if gate_verdict(r)[0] == "pass"]
    out = ["# TARGET GATE - the two tests a target passes before it is chosen", "",
           "**His rule, 2026-12-13**, after SimScale: the programme's page said entry needs nothing - no phone, no KYC,",
           "no geography - and the product's own sign-up form then demanded a phone number as a required field at step",
           "two. The programme page describes the programme; the product describes what a tester must hand over to get",
           "an account. A target is therefore tested twice before it is chosen, and it passes only if both are clean.", "",
           "| test | the question | where the answer is read |",
           "| --- | --- | --- |",
           "| clause | does the programme's own brief kill our method in writing: the eligibility clause, the class refusal, an automation limit stated as a number | the programme's own brief |",
           "| signup | what does the product's own registration form require as a required field: phone, ID, company, region | the product's own form, as the list of fields actually seen |", "",
           "**%d target(s) tested, %d passed, %d refused.** The verdict is computed by `scripts/target-replace.py` from"
           % (len(rows), len(passed), len(rows) - len(passed)),
           "the two records and never typed: a row cannot say `pass` over a phone field, and `--check` fails when one",
           "tries. A refused target never becomes a lane, and its required-field list is kept so the next reader does",
           "not have to re-discover it.", "",
           "| programme | clause | automation limit | required fields seen | verdict | why | his word |",
           "| --- | --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        verdict, why = gate_verdict(r)
        c = r.get("clause") or {}
        s = r.get("signup") or {}
        f = s.get("required_fields")
        out.append("| %s | %s | %s | %s | **%s** | %s | %s |" % (
            r.get("programme") or "", c.get("verdict") or "not tested",
            c.get("automation_limit") or "-",
            ", ".join(f) if isinstance(f, list) and f else (str(f) if f else "not read"),
            verdict, why or "-", r.get("his_word") or "-"))
    if not rows:
        out.append("| - | - | - | - | - | no target has been through the gate yet | - |")
    rulings = doc.get("rulings") or []
    if rulings:
        out += ["", "**His rulings this record is read under.**", ""]
        for x in rulings:
            out.append("- `%s` (%s): %s" % (x.get("id") or "-", x.get("when") or "-", x.get("what") or "-"))
    out += ["", "**What this file is not.** It registers nothing, signs nothing up and names no collaborator. A",
            "`refused` row is not a lost programme: it says which of the two tests failed and what the next reader",
            "would otherwise have to find out for himself.", "",
            "**Sources.** `radar/TARGET-GATE.json` (the two tests per target), and the page or file each test names.", ""]
    return "\n".join(out)


def gate_write(repo, doc):
    if doc is None:
        return 1
    path = os.path.join(repo, GATEPAGE)
    text = gate_render(doc)
    old = open(path, encoding="utf-8").read() if os.path.isfile(path) else None
    if old != text:
        open(path, "w", encoding="utf-8").write(text)
        print("wrote %s" % GATEPAGE)
    return 0


def validate(drop):
    d = []
    routes = [x for x in (drop.get("routes") or []) if x.strip()]
    if len(routes) < MIN_ROUTES:
        d.append("%s: %d route(s) named, the rule needs %d" % (drop.get("programme"), len(routes), MIN_ROUTES))
    if not (drop.get("reason") or "").strip():
        d.append("%s: no reason" % drop.get("programme"))
    if not (drop.get("date") or "").strip():
        d.append("%s: no date" % drop.get("programme"))
    if not (drop.get("replacement") or "").strip():
        d.append("%s: no replacement named" % drop.get("programme"))
    return d


def write(repo, doc, rows):
    os.makedirs(os.path.join(repo, "radar"), exist_ok=True)
    json.dump(doc, open(os.path.join(repo, RECORD), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    out = ["# REPLACEMENTS - a target dropped, and the one that took its place", ""]
    out.append("His rule, 2026-12-09 21:06:22 (`01M9E366TA79PEN98GZXTWZ5W6`): a target he cannot enter after every")
    out.append("route is tried is dropped, and another takes its place. Generated by `scripts/target-replace.py`;")
    out.append("`--check` refuses a row that names fewer than three routes, no reason, no date or no replacement.")
    out.append("")
    out.append("| dropped | date | routes tried | reason | replacement |")
    out.append("| --- | --- | --- | --- | --- |")
    for d in doc["drops"]:
        out.append("| %s | %s | %s | %s | %s |" % (d["programme"], d["date"], ", ".join(d["routes"]),
                                                    d["reason"], d["replacement"]))
    if not doc["drops"]:
        out.append("| - | - | - | no drop recorded: no programme on the board has a recorded failed registration | - |")
    out.append("")
    return "\n".join(out) + "\n"


def prove():
    good = {"programme": "P", "date": "2026-12-12", "reason": "no route reaches a session",
            "routes": ["email sign-up", "Google", "GitHub"], "replacement": "Q"}
    cases = {
        "accepted": (good, 0),
        "two-routes": (dict(good, routes=["email sign-up", "Google"]), 1),
        "no-reason": (dict(good, reason=""), 1),
        "no-date": (dict(good, date=""), 1),
        "no-replacement": (dict(good, replacement=""), 1),
    }
    wrong = 0
    for label, (row, want) in cases.items():
        got = 1 if validate(row) else 0
        ok = got == want
        wrong += 0 if ok else 1
        print("drop %-14s expected %d defect(s), got %d %s" % (label, want, len(validate(row)), "OK" if ok else "WRONG"))

    # the entry gate: the SimScale shape first, because it is the case the rule was written for
    clean = {"programme": "Clean", "verdict": "pass",
             "clause": {"verdict": "clean", "read_in": "https://example.invalid/brief", "read_on": "2026-12-13",
                        "quote": "", "automation_limit": "5 requests/sec"},
             "signup": {"form_url": "https://example.invalid/register", "seen_on": "2026-12-13",
                        "required_fields": ["email", "password", "name"]}}
    simscale = {"programme": "SimScale", "verdict": "refused",
                "clause": {"verdict": "clean", "read_in": "https://example.invalid/brief", "read_on": "2026-12-13",
                           "quote": "", "automation_limit": "max. 2 requests/sec"},
                "signup": {"form_url": "https://example.invalid/register", "seen_on": "2026-12-13",
                           "required_fields": ["email", "password", "phone"]}}
    killed = {"programme": "Killed", "verdict": "refused",
              "clause": {"verdict": "killed", "read_in": "https://example.invalid/brief", "read_on": "2026-12-13",
                         "quote": "Automated scanners are out of scope", "automation_limit": None},
              "signup": {"form_url": "https://example.invalid/register", "seen_on": "2026-12-13",
                         "required_fields": ["email", "password"]}}
    sentence = {"programme": "Sentence", "verdict": "refused",
                "clause": {"verdict": "clean", "read_in": "https://example.invalid/brief", "read_on": "2026-12-13"},
                "signup": {"form_url": "https://example.invalid/register", "seen_on": "2026-12-13",
                           "required_fields": "entry is easy, nothing is required"}}
    typed_pass = dict(simscale, verdict="pass")
    gate_cases = [
        ("both tests clean", clean, 0),
        ("the SimScale shape: brief clean, signup wants a phone", simscale, 0),
        ("the brief kills the method", killed, 0),
        ("the required fields written as a sentence", sentence, 1),
        ("a row typed pass over a phone field", typed_pass, 1),
    ]
    for label, row, want in gate_cases:
        got = 1 if gate_row_defects(row, ".") else 0
        ok = got == want
        wrong += 0 if ok else 1
        print("gate %-46s expected %d defect(s), got %d %s"
              % (label, want, len(gate_row_defects(row, ".")), "OK" if ok else "WRONG"))
    verdicts = [("clean target passes", gate_verdict(clean)[0], "pass"),
                ("SimScale refused", gate_verdict(simscale)[0], "refused"),
                ("killed clause refused", gate_verdict(killed)[0], "refused")]
    for label, got, want in verdicts:
        ok = got == want
        wrong += 0 if ok else 1
        print("verdict %-43s got %r want %r %s" % (label, got, want, "OK" if ok else "WRONG"))
    # the record cannot vanish: a missing gate record is a defect, not an empty pass
    got = 1 if gate_defects(None, ".") else 0
    wrong += 0 if got == 1 else 1
    print("gate %-46s expected 1 defect(s), got %d %s"
          % ("no gate record at all", got, "OK" if got == 1 else "WRONG"))
    return wrong


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--next", action="store_true")
    ap.add_argument("--gate")
    ap.add_argument("--drop")
    ap.add_argument("--reason", default="")
    ap.add_argument("--routes", default="")
    ap.add_argument("--date", default="")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--prove", action="store_true")
    a = ap.parse_args()

    if a.prove:
        wrong = prove()
        print("planted cases: %d wrong" % wrong)
        return 1 if wrong else 0

    rows = board_rows(a.repo)
    if rows is None:
        print("CANNOT RUN: no radar/BOARD.md")
        return 2
    doc = load(a.repo)
    dropped = [d["programme"] for d in doc["drops"]]
    gate_doc = load_gate(a.repo)

    if a.gate:
        g = gate_of(gate_doc, a.gate)
        if g is None:
            print("%s: not tested at the entry gate%s" % (a.gate, "" if gate_doc is not None
                                                          else " (%s is missing)" % GATE))
            return 1
        verdict, why = gate_verdict(g)
        print("%s: %s%s" % (a.gate, verdict, " - " + why if why else ""))
        return 0 if verdict == "pass" else 1

    if a.write:
        if gate_doc is None:
            print("CANNOT RUN: %s is missing" % GATE)
            return 2
        gate_write(a.repo, gate_doc)
        print("gate: %d target(s) in the record" % len(gate_doc.get("targets") or []))
        return 0

    if a.next:
        n, skipped = next_target(rows, dropped, gate_doc)
        if n:
            print("next: %s (%s, rank %d)" % (n["programme"], n["platform"], n["rank"]))
        else:
            print("next: none (%d board row(s) passed over at the entry gate)" % len(skipped))
            for name, why in skipped[:5]:
                print("  passed over: %s - %s" % (name, why))
            if len(skipped) > 5:
                print("  ... %d more" % (len(skipped) - 5))
        return 0

    if a.drop:
        n, skipped = next_target(rows, dropped, gate_doc)
        drop = {"programme": a.drop, "date": a.date, "reason": a.reason,
                "routes": [x.strip() for x in a.routes.split(",") if x.strip()],
                "replacement": n["programme"] if n else ""}
        d = validate(drop)
        if d:
            for x in d:
                print("REFUSED: %s" % x)
            return 1
        doc["drops"].append(drop)
        open(os.path.join(a.repo, PAGE), "w", encoding="utf-8").write(write(a.repo, doc, rows))
        write(a.repo, doc, rows)
        print("dropped %s, replaced by %s" % (drop["programme"], drop["replacement"]))
        return 0

    defects = []
    for d in doc["drops"]:
        defects.extend(validate(d))
        if d["replacement"] and d["replacement"] not in [r["programme"] for r in rows]:
            defects.append("%s: replacement %r is not on the board" % (d["programme"], d["replacement"]))
    gate_out = gate_defects(gate_doc, a.repo)
    defects.extend(gate_out)
    for x in defects:
        print("DEFECT: %s" % x)
    print("%d drop(s), %d gate row(s), %d defect(s)"
          % (len(doc["drops"]), len((gate_doc or {}).get("targets") or []), len(defects)))
    return 1 if defects else 0


if __name__ == "__main__":
    sys.exit(main())


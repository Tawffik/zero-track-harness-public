#!/usr/bin/env python3
"""Prove the two hand-maintained scope files refuse what they should.

SCOPE-VERDICTS.json and SCOPE-PROSE.json are the only places a person writes scope facts by hand, so both are tested
where they are read: a verdict with a reason outside the closed vocabulary, a verdict naming a row the ledger does not
carry, and a prose entry whose quote does not contain the host it claims. Each must refuse; a valid entry must round-trip.

    python3 scripts/scope-verdict-selftest.py
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zt_harness as H  # noqa: E402
import zt_scope as S  # noqa: E402


def refuses(fn, *a):
    try:
        fn(*a)
    except SystemExit:
        return True
    return False


def main():
    bad = 0
    d = tempfile.mkdtemp(prefix="scope-verdicts-")
    names = {"row.test", "*.wild.test"}

    def write(name, obj):
        path = os.path.join(d, name)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(obj, fh)
        return path

    def case(label, cond):
        nonlocal bad
        print(("ok    " if cond else "FAIL  ") + label)
        bad += 0 if cond else 1

    write("SCOPE-VERDICTS.json", {"excluded": [{"name": "row.test", "reason": "apex-not-covered", "source": "s:1"}]})
    got = H.scope_verdicts(d, "demo", names)
    case("A a valid verdict compiles into one entry", len(got) == 1 and got[0]["name"] == "row.test")

    write("SCOPE-VERDICTS.json", {"excluded": [{"name": "row.test", "reason": "unresolved", "source": "s:1"}]})
    case("B a reason outside the closed vocabulary is refused", refuses(H.scope_verdicts, d, "demo", names))

    write("SCOPE-VERDICTS.json", {"excluded": [{"name": "absent.test", "reason": "contracts-only", "source": "s:1"}]})
    case("C a verdict for a row the ledger does not carry is refused", refuses(H.scope_verdicts, d, "demo", names))

    write("SCOPE-VERDICTS.json", {"excluded": [{"name": "row.test", "reason": "cross-filed-to:", "source": "s:1"}]})
    case("D cross-filed-to with no programme is refused", refuses(H.scope_verdicts, d, "demo", names))

    write("SCOPE-PROSE.json", {"prose": [{"host": "row.test", "source": "s:22", "kind": "stated",
                                          "quote": "the programme authorises row.test"}]})
    obj = {"in_scope_hosts": []}
    case("E a prose entry whose quote names the host is compiled in",
         len(S.apply_prose(d, obj)) == 1 and "row.test" in obj["in_scope_hosts"])

    write("SCOPE-PROSE.json", {"prose": [{"host": "row.test", "source": "s:22", "kind": "stated",
                                          "quote": "a sentence about something else entirely"}]})
    case("F a prose quote that does not contain the host is refused", refuses(S.apply_prose, d, {"in_scope_hosts": []}))

    # A published table row has to reach the scope object. `*.soundon.global` sat in tiktok's own table and never
    # arrived, because `.global` was not in the TLD set, so the gate called the programme's scope row unauthorised.
    table = ("# Demo - scope\n\nPlatform: HackerOne\nReference: https://hackerone.com/demo\nRead: 2026-12-09\n\n"
             "| Asset | Covers | Type | Tier | Band | Date |\n| --- | --- | --- | --- | --- | --- |\n"
             "| *.demo.global | *.demo.global | Wildcard | Tier 1 | critical | 2026-06-08 |\n")
    obj2, missing2 = S.parse(table, "demo")
    case("H a published table row with a .global wildcard reaches in_scope_hosts",
         "*.demo.global" in (obj2.get("in_scope_hosts") or []))

    table2 = table.replace(".global", ".zzzunknown")
    obj3, _ = S.parse(table2, "demo")
    case("I a row whose last label is not a known TLD is not read as a host",
         "*.demo.zzzunknown" not in (obj3.get("in_scope_hosts") or []))

    write("SCOPE-PROSE.json", {"prose": [{"host": "row.test", "source": "s:22",
                                          "quote": "do not reach the authenticated zone on row.test"}]})
    case("J a prose entry with no kind is refused",
         refuses(S.apply_prose, d, {"in_scope_hosts": []}))

    write("SCOPE-PROSE.json", {"prose": [{"host": "row.test", "source": "s:22", "kind": "implication",
                                          "quote": "do not reach the authenticated zone on row.test"}]})
    obj4 = {"in_scope_hosts": []}
    S.apply_prose(d, obj4)
    case("K an implication never enters the in-scope list and is recorded as an implication",
         "row.test" not in obj4["in_scope_hosts"]
         and obj4.get("in_scope_by_implication", [{}])[0].get("host") == "row.test")

    os.remove(os.path.join(d, "SCOPE-PROSE.json"))
    case("G with no prose file the object is untouched",
         S.apply_prose(d, {"in_scope_hosts": ["a.test"]}) == [])
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

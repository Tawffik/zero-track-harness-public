#!/usr/bin/env python3
"""cvss_test.py - the arithmetic checked against published scores.

Run: python3 scripts/cvss_test.py   (exit 0 when every case holds)

The first two cases are published CVSS v3.1 scores, not values this file produced and then
asserted: 9.8 is the canonical AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H vector, and 7.5 is
CVE-2014-0160 (Heartbleed), AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N. If the implementation drifts,
those two move.
"""

import sys

import cvss

CASES = [
    # (vector, published score, band)
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H", 9.8, "critical"),
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N", 7.5, "high"),
    # Boundary cases of the rating scale, computed by hand from the same equations.
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:N", 0.0, "none"),
    ("CVSS:3.1/AV:L/AC:H/PR:H/UI:R/S:U/C:L/I:N/A:N", 1.8, "low"),
    ("CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:L/I:N/A:N", 4.3, "medium"),
    # Scope changed: the changed-scope branch of the impact equation.
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N", 6.1, "medium"),
]

BAD = [
    "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H",          # missing A
    "CVSS:3.1/AV:X/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H",       # invalid AV value
    "high",                                                # a word, not a vector
    "",
]


def main():
    bad = 0
    for vector, want_score, want_band in CASES:
        got = cvss.score(vector)
        got_band = cvss.band(got)
        ok = abs(got - want_score) < 1e-9 and got_band == want_band
        print("%-4s %-52s score=%.1f (want %.1f) band=%s (want %s)"
              % ("ok" if ok else "FAIL", vector, got, want_score, got_band, want_band))
        bad += 0 if ok else 1
    for vector in BAD:
        try:
            cvss.score(vector)
            print("FAIL %r was accepted as a base vector" % vector)
            bad += 1
        except cvss.VectorError:
            print("ok   %r rejected" % vector)
    print("%d failure(s)" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

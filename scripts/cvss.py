#!/usr/bin/env python3
"""cvss.py - the CVSS v3.1 base score, as a pure function.

Severity in this estate has to be checkable. A word a model typed is a claim; a score computed from
a vector is arithmetic anyone can repeat, and a triager can disagree with a vector instead of with an
adjective. This module is the one implementation of that arithmetic: the report gate reads the
vector out of the report, computes the score here, and refuses a report whose stated severity is not
the band of that score.

Base metrics only. Temporal and environmental metrics are not scored here, and a vector that carries
them is scored on its base metrics, which is what CVSS itself says to do when they are absent.

Spec: FIRST CVSS v3.1 specification, section 7.1 (base equations) and section 5 (qualitative
severity rating scale).
"""

import math
import re

PREFIX = re.compile(r"^CVSS:3\.[01]/", re.I)

AV = {"N": 0.85, "A": 0.62, "L": 0.55, "P": 0.20}
AC = {"L": 0.77, "H": 0.44}
PR_UNCHANGED = {"N": 0.85, "L": 0.62, "H": 0.27}
PR_CHANGED = {"N": 0.85, "L": 0.68, "H": 0.50}
UI = {"N": 0.85, "R": 0.62}
CIA = {"H": 0.56, "L": 0.22, "N": 0.0}

BASE_METRICS = ("AV", "AC", "PR", "UI", "S", "C", "I", "A")
ALLOWED = {
    "AV": set(AV), "AC": set(AC), "PR": set(PR_UNCHANGED), "UI": set(UI),
    "S": {"U", "C"}, "C": set(CIA), "I": set(CIA), "A": set(CIA),
}

# The eight base metrics in the order the vector must carry them.
VECTOR_RE = re.compile(
    r"CVSS:3\.[01]/(?:[A-Z]{1,2}:[A-Z]{1,2}/){7}[A-Z]{1,2}:[A-Z]{1,2}", re.I)


class VectorError(ValueError):
    """The string is not a complete CVSS v3.1 base vector."""


def parse(vector):
    """Eight base metrics from a vector string. Raises VectorError on anything incomplete."""
    v = (vector or "").strip()
    if not PREFIX.match(v):
        raise VectorError("not a CVSS v3.x vector: %r" % vector)
    metrics = {}
    for part in v.split("/")[1:]:
        if ":" not in part:
            raise VectorError("malformed component %r in %r" % (part, vector))
        key, val = part.split(":", 1)
        key, val = key.upper(), val.upper()
        if key not in ALLOWED:
            continue  # temporal / environmental metrics are not part of the base score
        if val not in ALLOWED[key]:
            raise VectorError("%s=%s is not a valid value (want one of %s)"
                              % (key, val, ", ".join(sorted(ALLOWED[key]))))
        metrics[key] = val
    missing = [m for m in BASE_METRICS if m not in metrics]
    if missing:
        raise VectorError("vector is missing %s: %r" % (", ".join(missing), vector))
    return metrics


def score(vector):
    """The CVSS v3.1 base score for a vector string, rounded up to one decimal."""
    m = parse(vector)
    changed = m["S"] == "C"

    iss = 1 - (1 - CIA[m["C"]]) * (1 - CIA[m["I"]]) * (1 - CIA[m["A"]])
    if changed:
        impact = 7.52 * (iss - 0.029) - 3.25 * (iss - 0.02) ** 15
    else:
        impact = 6.42 * iss
    pr = (PR_CHANGED if changed else PR_UNCHANGED)[m["PR"]]
    exploitability = 8.22 * AV[m["AV"]] * AC[m["AC"]] * pr * UI[m["UI"]]

    if impact <= 0:
        return 0.0
    if changed:
        raw = min(1.08 * (impact + exploitability), 10)
    else:
        raw = min(impact + exploitability, 10)
    # Roundup as the spec defines it: the smallest one-decimal number >= the raw score.
    return math.ceil(round(raw * 10, 6)) / 10


def band(value):
    """The qualitative rating for a score: none / low / medium / high / critical."""
    if value <= 0:
        return "none"
    if value < 4.0:
        return "low"
    if value < 7.0:
        return "medium"
    if value < 9.0:
        return "high"
    return "critical"


def find_vectors(text):
    """Every complete CVSS v3.x base vector in a document, in order, de-duplicated."""
    seen, out = set(), []
    for m in VECTOR_RE.finditer(text or ""):
        v = m.group(0)
        if v.upper() not in seen:
            seen.add(v.upper())
            out.append(v)
    return out

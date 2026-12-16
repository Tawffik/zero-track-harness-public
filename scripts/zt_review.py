#!/usr/bin/env python3
"""zt_review - the review a candidate carries before it goes to him for a filing decision.

Ten of eleven filings answered adverse, three duplicates sat inside one function, and four of
five Patchstack rejections traced to one write-up defect. Finding is not the problem; the
writing and the not-knowing-what-we-already-filed is.

This builds ``REVIEW.md`` beside a draft, answering four questions, each with a citation into
the repo rather than an opinion:

  1. What class is this actually?          the queue row's class cell, and the candidate's own
                                           claim, cited by file and line
  2. Has this exact class been filed by us before, and where?
                                           every row in the filing record and the submitted
                                           register whose class matches, cited by row id
  3. What is the triager's first objection, and is the evidence already in the file?
                                           the weakest cell of the claim (a `no` bar, an
                                           unknown attacker_win), quoted
  4. Is a lower-severity version of the same defect already disclosed by someone else?
                                           the programme's own exclusion or disclosure
                                           register, cited by clause id

The reviewer is a separate agent from the author and its output is a document he reads beside
the draft, never a gate. This script fills what can be read mechanically and leaves a marked
gap wherever a person has to look; a gap that is filled with an opinion instead of a citation
is worse than a gap.

    python3 scripts/zt_review.py --repo . --report          # which candidates lack a review
    python3 scripts/zt_review.py --repo . --write           # write REVIEW.md where missing
    python3 scripts/zt_review.py --repo . --folder programmes/aiven/findings/x --write --force
"""

from __future__ import annotations

import argparse
import datetime as dt
import glob
import os
import re
import sys

QUEUE = "submissions/_QUEUE.md"
SUBMITTED = "submissions/_SUBMITTED.md"
FILING_GLOB = "submissions/FILING-RECORD-*.md"
GAP = "**GAP - the reviewer fills this with a citation, not an opinion.**"


def read(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


def rel(root, p):
    return os.path.relpath(p, root)


def candidates(root):
    return sorted(glob.glob(os.path.join(root, "programmes", "*", "findings", "*", "CANDIDATE.md")))


def queue_ids(root):
    """Every id the queue carries, so a draft's own id can be found without guessing its shape."""
    p = os.path.join(root, QUEUE)
    if not os.path.exists(p):
        return []
    ids = []
    for line in read(p).splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip().strip("`* ") for c in line.strip().strip("|").split("|")]
        if cells and re.match(r"^[A-Za-z]{1,4}[-_]?[A-Za-z]{0,4}[-_]?\d+$", cells[0]):
            ids.append(cells[0])
    return ids


def draft_rows(root):
    """(id, draft cell) for every queue row, reading the header so the column cannot shift."""
    p = os.path.join(root, QUEUE)
    if not os.path.exists(p):
        return []
    lines = read(p).splitlines()
    hdr = next((l for l in lines if l.startswith("|") and "class" in l and "state" in l), None)
    if not hdr:
        return []
    h = [c.strip().strip("`* ") for c in hdr.strip().strip("|").split("|")]
    if "draft" not in h:
        return []
    di = h.index("draft")
    out = []
    for line in lines:
        if not line.startswith("|"):
            continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) != len(h):
            continue
        out.append((c[0].strip("`* "), c[di].strip("`* ")))
    return out


def candidate_id(folder, root=None):
    """The queue id of the row that names this folder as its draft.

    Rule 62: the queue row carries the draft path, so the match between a draft and its row
    is a fact on disk. There is no fallback. A draft that no row names returns None, and a
    review of it leaves the class as a visible GAP rather than resolving to whatever the
    nearest string match produced. The head-search this replaces matched on two strings and
    cited the wrong row, and the wrong class, on a live candidate.
    """
    if not root:
        return None
    want = rel(root, folder)
    for cid, draft in draft_rows(root):
        if draft and draft.rstrip("/") == want.rstrip("/"):
            return cid
    return None


def queue_row(root, cand_id):
    """The queue row whose id cell is this draft's id, as a list of cells."""
    p = os.path.join(root, QUEUE)
    if not os.path.exists(p) or not cand_id:
        return None
    for line in read(p).splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) > 3 and cells[0].strip("`* ") == cand_id:
            return cells
    return None


def class_of(root, cand_id, folder):
    """(class, citation) - the queue row's class cell, else the candidate's own claim."""
    row = queue_row(root, cand_id)
    if row and len(row) > 3:
        return row[3], f"{QUEUE} row {row[0]}"
    p = os.path.join(folder, "CANDIDATE.md")
    for i, line in enumerate(read(p).splitlines(), 1):
        m = re.search(r"\bclass\b\s*[:|]\s*`?([a-z_ ]+)`?", line, re.I)
        if m:
            return m.group(1).strip(), f"{rel(root, p)}:{i}"
    return None, GAP


def prior_filings(root, klass):
    """Every filed row whose class matches, with its id and file."""
    hits = []
    for path in [SUBMITTED] + sorted(glob.glob(FILING_GLOB)):
        p = os.path.join(root, path)
        if not os.path.exists(p):
            continue
        for i, line in enumerate(read(p).splitlines(), 1):
            if not line.startswith("|") or klass.lower() not in line.lower():
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            hits.append((cells[0], path, i, line.strip()[:160]))
    return hits


def weakest_cell(root, folder):
    """The first objection a triager would raise, taken from the claim's own cells.

    The queue row carries the claim's bar and attacker_win columns, so it is read first: that
    is the register the gate already parsed, and a review that cites a different copy of the
    same claim is the second-copy defect again.
    """
    row = queue_row(root, candidate_id(folder, root))
    if row and len(row) > 7:
        for cell, label in ((row[6], "attacker_win"), (row[5], "bar")):
            if re.search(r"\b(no|unknown|unproven|draft)\b", cell, re.I):
                return f"{label}: {cell}", f"{QUEUE} row {row[0]}"
    p = os.path.join(folder, "CANDIDATE.md")
    for i, line in enumerate(read(p).splitlines(), 1):
        low = line.lower()
        if re.search(r"\b(bar|attacker[_ ]win)\b", low) and re.search(r"\b(no|unknown|unproven)\b", low):
            return line.strip()[:200], f"{rel(root, p)}:{i}"
    return None, GAP


def disclosures(root, slug, klass):
    """The programme's own register of exclusions and disclosed reports, if it keeps one."""
    for name in ("EXCLUSIONS.md", "DISCLOSED.md", "POLICY.md"):
        p = os.path.join(root, "programmes", slug, name)
        if not os.path.exists(p):
            continue
        for i, line in enumerate(read(p).splitlines(), 1):
            if klass.lower() in line.lower() and line.startswith("|"):
                return line.strip()[:200], f"programmes/{slug}/{name}:{i}"
    return None, GAP


def author_of(root, folder):
    """Who wrote the draft, so the reviewer can be shown to be someone else."""
    p = os.path.join(folder, "CANDIDATE.md")
    for i, line in enumerate(read(p).splitlines(), 1):
        m = re.search(r"^\s*(author|lane|written by)\s*[:|]\s*(.+)$", line, re.I)
        if m:
            return m.group(2).strip(), f"{rel(root, p)}:{i}"
    return None, None


def possible_row(root, folder):
    """A row that may be this draft's own, offered for a reader to check, never used as the class.

    A wrong row read as settled is exactly how a finding was declared dead off another
    finding's row. So this is prose under the gap: the row, the fields matched, and the word
    unverified. It never fills the class field and nothing downstream reads it.
    """
    p = os.path.join(root, "CANDIDATE.md")
    q = os.path.join(root, QUEUE)
    if not os.path.exists(q):
        return None
    head = "\n".join(read(os.path.join(folder, "CANDIDATE.md")).splitlines()[:20]).lower()
    hits = []
    for line in read(q).splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip().strip("`* ") for c in line.strip().strip("|").split("|")]
        if len(cells) < 4:
            continue
        matched = [f for f in (cells[2], cells[3]) if f and f.lower() in head]
        if len(matched) >= 2:
            hits.append((cells[0], matched))
    if len(hits) != 1:
        return None
    row, matched = hits[0]
    return (f"**Possible row, unverified:** `{row}` - matched on {' and '.join('`' + m + '`' for m in matched)} "
            f"in the head of the draft. Not used as the class; check it before you rely on it.")


def build(root, cand):
    folder = os.path.dirname(cand)
    slug = folder.split(os.sep)[-3]
    cand_id = candidate_id(folder, root)
    klass, klass_cite = class_of(root, cand_id, folder)
    priors = prior_filings(root, klass) if klass else []
    weak, weak_cite = weakest_cell(root, folder)
    disclosed, disc_cite = disclosures(root, slug, klass) if klass else (None, GAP)
    author, author_cite = author_of(root, folder)
    if not author:
        return None

    out = [
        f"# REVIEW - {os.path.basename(folder)}",
        "",
        "Beside the draft, for his filing decision. This is not a gate and it cannot block: it",
        "answers four questions, each with a citation, so the answer can be checked rather than",
        "believed. Where a citation could not be read from the repo it says GAP and says what to",
        "look at; an opinion in place of a citation is worse than a gap.",
        "",
        f"- **Draft:** `{rel(root, cand)}`",
        f"- **Author:** {author or 'not recorded in the draft'}" + (f" (`{author_cite}`)" if author_cite else ""),
        f"- **Reviewer:** _to be named by main, and it must not be the author above_",
        f"- **Written:** {dt.date.today().isoformat()}",
        "",
        "## 1. What class is this actually?",
        "",
        f"**Read from the record:** `{klass}`" if klass else f"**Read from the record:** {GAP}",
        f"**Citation:** `{klass_cite}`" if klass_cite != GAP else f"**Citation:** {GAP}",
        "",
    ]
    if not klass:
        guess = possible_row(root, folder)
        if guess:
            out += [guess, ""]
    out += [
        "## 2. Has this exact class been filed by us before, and where?",
        "",
    ]
    if priors:
        out += ["| Row | Where | The line |", "| --- | --- | --- |"]
        for rid, path, line_no, text in priors[:12]:
            out.append(f"| {rid} | `{path}:{line_no}` | {text} |")
    elif klass:
        out.append(f"**Read from the record:** no filed row in `{SUBMITTED}` or the filing record "
                   f"carries the class `{klass}`. That is the answer, and it is a citation.")
    else:
        out.append(GAP)

    out += ["", "## 3. What is the triager's first objection, and is the evidence already in the file?", ""]
    if weak:
        out += [f"**The weakest cell of the claim:** `{weak}`", f"**Citation:** `{weak_cite}`", "",
                "The objection writes itself from that cell. Whether the evidence in the folder answers it is "
                "the reviewer's job; name the file that does or say it is missing."]
    else:
        out += [GAP]

    out += ["", "## 4. Is a lower-severity version of the same defect already disclosed by someone else?", ""]
    if disclosed:
        out += [f"**The programme's own words:** `{disclosed}`", f"**Citation:** `{disc_cite}`"]
    else:
        out += [GAP, "",
                "Look in the programme's policy, its exclusions register and its disclosed reports; a "
                "lower-severity version of the same defect already answered is the usual reason a filing "
                "comes back adverse."]

    out += ["", "## The reviewer's verdict", "", GAP, "",
            "One line, and it cites: what to change, or that the draft is ready as it stands.", ""]
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", default=".")
    ap.add_argument("--folder", help="one candidate folder; default every candidate")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--force", action="store_true", help="overwrite an existing REVIEW.md")
    ap.add_argument("--report", action="store_true", help="list candidates with and without a review")
    a = ap.parse_args(argv)

    if a.folder:
        cands = [os.path.join(a.repo, a.folder, "CANDIDATE.md")]
    else:
        cands = candidates(a.repo)

    missing, present = [], []
    for cand in cands:
        if not os.path.exists(cand):
            print(f"no CANDIDATE.md at {cand}")
            return 1
        review = os.path.join(os.path.dirname(cand), "REVIEW.md")
        if os.path.exists(review) and not a.force:
            present.append(rel(a.repo, review))
            continue
        if a.write:
            body = build(a.repo, cand)
            if body is None:
                print(f"REFUSED {rel(a.repo, cand)}: the draft records no author, so a reviewer "
                      f"cannot be shown to be someone else. Add an `author:` line to the draft.")
                continue
            with open(review, "w", encoding="utf-8") as fh:
                fh.write(body)
            print(f"wrote {rel(a.repo, review)}")
        else:
            missing.append(rel(a.repo, cand))
    if a.report or not a.write:
        print(f"zt-review/1  candidates {len(cands)}  with a review {len(present)}  without {len(missing)}")
        for m in missing:
            print(f"  no review: {m}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

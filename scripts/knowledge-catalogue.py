#!/usr/bin/env python3
"""Generate the catalogue: every row in the knowledge tree, one line each, by the shape it holds.

A lane writing a finding has the shape in front of it and no way to find the row that matches it. This script reads the
row cells and writes `_knowledge/CATALOGUE.md`: one line per row, grouped by class family, carrying the row id as a lane
would write it, the programme or class file it belongs to, and the first sentence of the row's own `Primitive` cell.

Nothing is typed and nothing is invented. The description is the row's own words, cut at the first sentence; a row whose
`Primitive` cell is empty, a placeholder, or shorter than three words is printed as opaque with the reason, because an
index that guesses is worse than no index - a lane will cite the guess.

    python3 scripts/knowledge-catalogue.py --write     # write _knowledge/CATALOGUE.md
    python3 scripts/knowledge-catalogue.py --check     # exit 1 if the file no longer matches the tree
    python3 scripts/knowledge-catalogue.py --report    # counts only

Exit codes: 0 ok, 1 --check found a difference or the file is missing.
"""
import argparse
import glob
import os
import re
import subprocess
import sys

OUT = os.path.join("_knowledge", "CATALOGUE.md")
OUT_CAP = os.path.join("_knowledge", "CAPABILITIES.md")
PLACEHOLDERS = {"", "-", "--", "n/a", "na", "none", "unknown", "tbd", "no primitive", "?"}
# A sentence that names one of these is still the row's own words, but it is more likely to be an instance than a
# shape. The list is the estate's own programme names, so the test is mechanical and says nothing about quality.
PRODUCTS = ["mattermost", "superdrug", "shopify", "aiven", "wordpress", "spartacus", "hybris", "meddbase",
            "healthhero", "zava", "healthed", "litellm", "okx", "grafana", "asm ", "sap commerce"]
SENTENCE_END = re.compile(r"(?<=[a-z0-9`)\]])\.\s")
CAP = 240



# The second view: the surface a lane is looking at, rather than the family a row teaches. A row appears under every
# capability its own cells name, and the entry prints the word that put it there, so the join can be checked before it
# is cited. Nothing is inferred: a row that only seems to bear on a capability is not listed.
CAPABILITIES = [
    ("upload and file writes",
     r"\bupload|multipart|formdata|photo-?submi|file field|web shell|webshell|\.php\b"),
    ("file reads and path handling",
     r"path traversal|directory traversal|\.\./|file read|download route|arbitrary file|filesystem|\binclude\b|base directory|joined onto"),
    ("token handling",
     r"\btoken\b|\bjwt\b|bearer|access_token|api key|client key|refresh token|oauth|webhook key|posting credential"),
    ("object ownership",
     r"\bidor\b|ownership|\bowner\b|another user|second account|object id|cross-account|belongs to|membership check|reached by id"),
    ("caching",
     r"\bcache\b|cache key|\bhit\b|\bcdn\b|varnish|stored copy"),
    ("auth flows and sessions",
     r"\bsession\b|\blogin\b|log in|\bcookie\b|one-time|\botp\b|\bmfa\b|\bsso\b|\bsaml\b|password reset|sign-in|passphrase|default authentication"),
    ("authorisation rules and permissions",
     r"permission|\brole\b|\badmin\b|\bgrant\b|\bpolicy\b|\bscope\b|authoris|authoriz|caller's identity|identity from the request"),
    ("rendering and injection",
     r"\brender|template|\bxss\b|\bscript|\bhtml\b|json-ld|sanitis|sanitiz|entity encoding"),
    ("search, sort and listing parameters",
     r"\bsearch\b|\bsort\b|\bfilter\b|pagination|page size|query parameter"),
    ("admin and operator surfaces",
     r"console|backoffice|operator|system console|management endpoint|\badmin\b"),
    ("server-side fetch and egress",
     r"\bssrf\b|\bfetch\b|callback|listener|internal host|metadata endpoint|169\.254|egress"),
    ("business arithmetic and flows",
     r"coupon|\bpoints\b|refund|\bprice\b|discount|\bcart\b|voucher|checkout|ledger|invariant|sign of the number"),
    ("agent and model surfaces",
     r"prompt|tool call|\bmcp\b|assistant|\blanguage model\b|\bagent\b"),
    ("transport and desync",
     r"desync|smuggling|chunked|content-length|transfer-encoding"),
    ("race conditions and timing",
     r"\brace\b|raced|concurrent|double-spend|two-step|read-then-write|window between|credited repeatedly|written after"),
    ("mass assignment and field binding",
     r"mass assignment|fillable|\bbinds?\b|writable|extra field|allowlist of fields|whitelist"),
    ("open redirect and URL handling",
     r"redirect|returnurl|\bnext=|location header|callback url"),
    ("header injection and response splitting",
     r"crlf|response splitting|header injection|second header"),
    ("file parsing and document formats",
     r"\bparser|deserial|\bxml\b|\byaml\b|\bzip\b|\bpdf\b|image|exif|polyglot"),
    ("email, invitations and notifications",
     r"\bemail\b|invitation|invite|notification|\bmail\b|newsletter|activation code|scheme code"),
    ("scheduled jobs, queues and workers",
     r"\bcron\b|scheduler|\bworker\b|\bqueue\b|\bjob\b|background task"),
    ("query languages and statement injection",
     r"\bsql\b|\bquery string|order by|where clause|union select|\bprepare\b|placeholder|column name"),
    ("expression and template evaluation",
     r"\bexpression|\btemplate|\bssti\b|evaluator|\bbeanshell\b|spel"),
    ("CI pipelines and the build supply chain",
     r"\bworkflow|git history|\bpipeline|dependency|\bpackage|\bbuild\b|\bci\b|secret scanning"),
    ("recon and estate mapping",
     r"\brecon|estate map|wildcard|\bcertificate|subdomain|\bdns\b|sitemap|bundle|route list"),
    ("edge and gateway routing",
     r"\bgateway|allowlist|passthrough|\bproxy|\bedge\b|rewrite rule|routing"),
    ("unauthenticated reach and anonymous endpoints",
     r"unauthenticated|anonymous|no authentication|needs no authentication|without a session"),
    ("identity provider and SSO chains",
     r"identity provider|\bsaml\b|\boidc\b|\bopenid\b|assertion|sso"),
]

def cells(line):
    """Split a markdown table row on unescaped pipes."""
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    out, cur, i = [], "", 0
    while i < len(body):
        ch = body[i]
        if ch == "\\" and i + 1 < len(body) and body[i + 1] == "|":
            cur += "|"
            i += 2
            continue
        if ch == "|":
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
        i += 1
    out.append(cur.strip())
    return out


def tables(text):
    """Yield (header cells, [row cells]) for every table whose header names a Primitive and a Shape column."""
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.lstrip().startswith("|") and "Primitive" in line and "Shape" in line:
            header = cells(line)
            rows = []
            j = i + 1
            # skip the separator row
            if j < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[j]):
                j += 1
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                rows.append(cells(lines[j]))
                j += 1
            yield header, rows
            i = j
        else:
            i += 1


def column(header, *names):
    for n in names:
        for idx, h in enumerate(header):
            if h.strip().lower() == n.lower():
                return idx
    return None


def shape_sentence(primitive):
    """The row's own words, first sentence, whitespace collapsed, capped. Never rewritten."""
    text = re.sub(r"\s+", " ", primitive).strip()
    text = re.sub(r"\[A:.*?\]", "", text).strip()
    m = SENTENCE_END.search(text)
    if m:
        text = text[: m.end()].strip()
    if len(text) > CAP:
        text = text[:CAP].rsplit(" ", 1)[0] + "..."
    return text


def opaque_reason(primitive, klass):
    text = re.sub(r"\s+", " ", primitive).strip()
    if text.lower() in PLACEHOLDERS:
        return "no Primitive cell text" if text == "" else f"Primitive cell is the placeholder {text!r}"
    if text.lower() == re.sub(r"\s+", " ", klass).strip().lower():
        return "Primitive cell repeats the Class cell"
    if len(text.split()) < 3:
        return "Primitive cell is fewer than three words"
    return None


def capability_hits(r):
    """Every capability whose own terms appear in this row's cells, with the term that matched. No inference."""
    text = r["text"].lower()
    hits = []
    for name, pattern in CAPABILITIES:
        m = re.search(pattern, text)
        if m:
            hits.append((name, m.group(0).strip()))
    return hits


def collect(repo):
    rows = []
    patterns = [os.path.join(repo, "_knowledge", "*", "PRIMITIVES.md"),
                os.path.join(repo, "_knowledge", "clinical", "*", "PRIMITIVES.md"),
                os.path.join(repo, "_knowledge", "classes", "PRIMITIVES.md"),
                os.path.join(repo, "_knowledge", "classes", "knowledge", "*.md")]
    seen = set()
    for pattern in patterns:
        for path in sorted(glob.glob(pattern)):
            rel = os.path.relpath(path, repo)
            if rel in seen:
                continue
            seen.add(rel)
            if rel == os.path.join("_knowledge", "classes", "PRIMITIVES.md"):
                group = "class axis"
            elif rel.startswith(os.path.join("_knowledge", "classes", "knowledge")):
                group = os.path.basename(path)[:-3]
            else:
                group = os.path.basename(os.path.dirname(path))
                if group == "clinical":
                    continue
            text = open(path, encoding="utf-8", errors="replace").read()
            for header, body in tables(text):
                i_id = column(header, "ID", "Id", "id")
                i_prim = column(header, "Primitive")
                i_class = column(header, "Class")
                if i_id is None or i_prim is None:
                    continue
                for row in body:
                    if len(row) <= max(i_id, i_prim):
                        continue
                    rid = row[i_id].strip().strip("`")
                    if not rid or rid.lower() in ("id",) or set(rid) <= set("-: "):
                        continue
                    primitive = row[i_prim]
                    klass = row[i_class] if i_class is not None and i_class < len(row) else ""
                    reason = opaque_reason(primitive, klass)
                    sentence = "" if reason else shape_sentence(primitive)
                    family = re.split(r"[/,(]", klass.strip().lower())[0].strip() or "unclassified"
                    searchable = " ".join(
                        row[i] for i in (i_prim, i_class, column(header, "Precondition it needs"))
                        if i is not None and i < len(row))
                    rows.append({
                        "text": re.sub(r"\[A:.*?\]", "", searchable),
                        "id": rid,
                        "group": group,
                        "file": rel.replace(os.sep, "/"),
                        "class": re.sub(r"\s+", " ", klass).strip(),
                        "family": family,
                        "sentence": sentence,
                        "opaque": reason,
                        "names_product": bool(sentence) and any(p in sentence.lower() for p in PRODUCTS),
                    })
    return rows


def display_id(r):
    """The id as a lane would write it: `mattermost 85` on a stack, `C66` on the class axis, `IDOR-6 (IDOR-ADMIN)`."""
    if r["file"].startswith("_knowledge/classes/PRIMITIVES.md"):
        return r["id"]
    if r["file"].startswith("_knowledge/classes/knowledge/"):
        return f"{r['id']} ({r['group']})"
    return f"{r['group']} {r['id']}"


def render(rows):
    shaped = [r for r in rows if not r["opaque"]]
    opaque = [r for r in rows if r["opaque"]]
    products = [r for r in shaped if r["names_product"]]
    families = {}
    for r in rows:
        families.setdefault(r["family"], []).append(r)
    out = []
    out.append("# The catalogue - every row, one line each, grouped by the shape it holds")
    out.append("")
    out.append("Generated by `scripts/knowledge-catalogue.py --write` from the row cells, and `--check` proves the file")
    out.append("still matches the tree. Do not edit it by hand: edit the row, then regenerate. Read it when you already")
    out.append("hold a finding and need the row that matches it - start from the family the shape belongs to, not from the")
    out.append("programme you happen to be on.")
    out.append("")
    out.append(f"**{len(rows)} rows.** {len(shaped)} carry a shape sentence taken from their own `Primitive` cell and "
               f"{len(opaque)} are opaque and say why. {len(products)} of the {len(shaped)} shape sentences name a "
               f"product, which is where a row is more likely to describe an instance than a shape.")
    out.append("")
    out.append("A line reads `mattermost 85` for a stack row, `C66` for a class-axis row, and `IDOR-6 (IDOR-ADMIN)` for a "
               "row in a class file. The sentence after the dash is the row's own `Primitive` cell, cut at its first "
               "sentence and never rewritten; a row whose cell is empty or a placeholder prints as **opaque** with the "
               "reason, because a catalogue that guesses gets cited.")
    out.append("")
    out.append("Families, with the row count in each: " + ", ".join(
        f"`{f}` {len(families[f])}" for f in sorted(families)) + ".")
    out.append("")
    for family in sorted(families):
        out.append(f"## {family} ({len(families[family])} rows)")
        out.append("")
        for r in sorted(families[family], key=lambda r: (r["id"])):
            where = r["group"]
            if r["opaque"]:
                out.append(f"- `{display_id(r)}` - **opaque**: {r['opaque']}.")
            else:
                out.append(f"- `{display_id(r)}` - {r['sentence']}")
        out.append("")
    return "\n".join(out).rstrip("\n") + "\n"


def render_capabilities(rows):
    hits = {r["id"] + "@" + r["file"]: capability_hits(r) for r in rows}
    by_cap = {}
    for r in rows:
        for name, term in hits[r["id"] + "@" + r["file"]]:
            by_cap.setdefault(name, []).append((r, term))
    pairs = sum(len(v) for v in by_cap.values())
    multi = sum(1 for r in rows if len(hits[r["id"] + "@" + r["file"]]) > 1)
    none = [r for r in rows if not hits[r["id"] + "@" + r["file"]]]
    singles = sorted(n for n, v in by_cap.items() if len(v) == 1)
    out = []
    out.append("# The capability index - every row that bears on a surface a lane names")
    out.append("")
    out.append("Generated by `scripts/knowledge-catalogue.py --write` from the row cells, and `--check` proves it still")
    out.append("matches the tree. This is the second view over the same rows as `CATALOGUE.md`: the catalogue groups by the")
    out.append("family a row teaches, this one groups by the surface a lane is looking at, and a row appears under every")
    out.append("capability its own cells name. Nothing is inferred - the word that put a row here is printed beside it, so a")
    out.append("lane can check the join before it cites the row, and a row that only seems to fit is not listed.")
    out.append("")
    out.append("The vocabulary is the estate's own language and not a partition of the tree: these surfaces were chosen "
               "from the words")
    out.append("the rows use, so a surface nobody thought of is invisible here. The list was built by running the index, "
               "reading the")
    out.append("rows no capability reached, and adding the surfaces those rows named - `unauthenticated reach` and the "
               "caller-identity")
    out.append("term exist because `hybris-occ 13` and `mattermost 76` could not be reached without them - and that is "
               "the evidence that")
    out.append("the vocabulary came from the rows rather than from a guess. A reader who did not build this file can "
               "re-run it and")
    out.append("watch the counts move.")
    out.append("")
    out.append(f"**{len(by_cap)} capabilities over {len(rows)} rows, {pairs} row-capability pairs.** {multi} rows appear "
               f"under more than one capability, {len(none)} appear under none, and {len(singles)} capabilities carry a "
               f"single row, which is the honest measure of how thin that surface is.")
    out.append("")
    if none:
        out.append("Rows no capability reaches, listed so nobody reads this index as complete: "
                   + ", ".join(f"`{display_id(r)}`" for r in none) + ".")
    out.append("")
    out.append("Capabilities, with the row count in each: " + ", ".join(
        f"`{n}` {len(by_cap[n])}" for n in sorted(by_cap, key=lambda n: (-len(by_cap[n]), n))) + ".")
    out.append("")
    for name, _ in CAPABILITIES:
        if name not in by_cap:
            continue
        out.append(f"## {name} ({len(by_cap[name])} rows)")
        out.append("")
        for r, term in sorted(by_cap[name], key=lambda x: x[0]["id"]):
            out.append(f"- `{display_id(r)}` - {term}")
        out.append("")
    return "\n".join(out).rstrip("\n") + "\n"


ROW_LINE = re.compile(r"(?m)^- `([^`]+)` - ")


def row_ids(text):
    """The row ids a rendered catalogue lists, so a difference can be named rather than counted."""
    return ROW_LINE.findall(text)


def prove():
    """The catalogue's own refusal cases, in a temporary tree, before it judges this one.

    A gate whose green has never been seen to turn red is a green that means nothing, and this one was
    the last knowledge gate with no seeded case at all (`gate-loop.py` printed `UNPROVEN` beside it).
    Four cases, five checks: the control is two stages, because a broken `--write` and a broken `--check`
    are different failures and one of them would hide the other.

      1. the control, stage one (check): `--write` on a tree with no catalogue exits 0;
      2. the control, stage two (check): `--check` on that freshly written tree passes, so the refusals
         below are the defect and not a check that fails on everything;
      3. a row added to a `PRIMITIVES.md` and the catalogue not regenerated (case): refused;
      4. a row deleted from a `PRIMITIVES.md` and the catalogue not regenerated (case): refused, and the
         refusal names the row that is in the file and no longer in the tree, because a stale line sends
         a lane to a row that does not exist;
      5. a missing catalogue (case): refused rather than read as an empty one.

    Temp copies only: a self-test that can leave the real tree wrong if it is killed halfway is the
    failure it exists to catch.
    """
    import tempfile
    head = ("| ID | Primitive | Class | Precondition it needs | Shape, where the source gives one |\n"
            "| --- | --- | --- | --- | --- |\n")
    table = head + "| 1 | A seeded row that names the request a caller sends | idor | a route that takes an id | `GET /x/{id}` |\n"
    here = os.path.abspath(__file__)
    cases = []
    with tempfile.TemporaryDirectory() as tmp:
        demo = os.path.join(tmp, "_knowledge", "demo")
        os.makedirs(demo)
        rows_path = os.path.join(demo, "PRIMITIVES.md")
        with open(rows_path, "w", encoding="utf-8") as fh:
            fh.write(table)

        def run(*flags):
            p = subprocess.run([sys.executable, here, "--repo", tmp] + list(flags),
                               capture_output=True, text=True)
            return p.returncode, (p.stdout or "") + (p.stderr or "")

        rc, out = run("--write")
        cases.append(("control stage one: --write on a tree with no catalogue exits 0", rc == 0, out))
        rc, out = run("--check")
        cases.append(("control stage two: --check on the tree just written passes", rc == 0, out))
        with open(rows_path, "a", encoding="utf-8") as fh:
            fh.write("| 2 | A second seeded row, added and not regenerated | idor | a second route | `POST /y` |\n")
        rc, out = run("--check")
        cases.append(("a row added without --write is refused", rc == 1, out))
        # The other direction. The catalogue is regenerated over two rows, then the second row is taken out of the
        # source and the catalogue is left alone: the line it still carries names a row that no longer exists.
        rc, out = run("--write")
        if rc != 0:
            cases.append(("the deleted-row case could not be staged: --write over two rows failed", False, out))
        with open(rows_path, "w", encoding="utf-8") as fh:
            fh.write(table)
        rc, out = run("--check")
        cases.append(("a row deleted from the source is refused, and the refusal names it",
                      rc == 1 and "demo 2" in out and "not in the tree" in out, out))
        os.remove(os.path.join(tmp, OUT))
        rc, out = run("--check")
        cases.append(("a missing catalogue is refused, not read as empty", rc == 1, out))
    bad = [name for name, ok, _out in cases if not ok]
    if bad:
        print("catalogue/1  FAIL  %d of %d check(s) did not hold: %s" % (len(bad), len(cases), "; ".join(bad)))
        for name, ok, out in cases:
            if not ok:
                print("    %s\n      %s" % (name, out.strip().replace("\n", "\n      ")))
        return 1
    print("catalogue/1  PROVEN  %d check(s) over %d case(s): the control passes in both stages, a row added "
          "without --write is refused, a row deleted without --write is refused by name, and a missing catalogue "
          "is refused" % (len(cases), 4))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default=".")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    g.add_argument("--report", action="store_true")
    ap.add_argument("--prove", action="store_true",
                    help="run the catalogue's own refusal cases first, then the mode asked for")
    a = ap.parse_args()
    if a.prove:
        rc = prove()
        if rc or not (a.write or a.check or a.report):
            return rc
    rows = collect(a.repo)
    text = render(rows)
    cap_text = render_capabilities(rows)
    path = os.path.join(a.repo, OUT)
    cap_path = os.path.join(a.repo, OUT_CAP)
    shaped = sum(1 for r in rows if not r["opaque"])
    opaque = len(rows) - shaped
    products = sum(1 for r in rows if r["names_product"])
    if a.report:
        print(f"catalogue/1  rows:{len(rows)}  shape:{shaped}  opaque:{opaque}  names-a-product:{products}")
        caps = {}
        for r in rows:
            for name, _term in capability_hits(r):
                caps.setdefault(name, []).append(r["id"])
        pairs = sum(len(v) for v in caps.values())
        multi = sum(1 for r in rows if len(capability_hits(r)) > 1)
        singles = sorted(n for n, v in caps.items() if len(v) == 1)
        nohit = [r["id"] for r in rows if not capability_hits(r)]
        print(f"capabilities/1  capabilities:{len(caps)}  pairs:{pairs}  rows-in-more-than-one:{multi}  "
              f"rows-in-none:{len(nohit)}  single-row:{len(singles)}")
        if nohit:
            print("  rows in no capability: " + ", ".join(nohit))
        for n in sorted(caps, key=lambda n: (-len(caps[n]), n)):
            print(f"  {len(caps[n]):4d}  {n}")
        print("  single-row capabilities: " + (", ".join(singles) if singles else "none"))
        for r in rows:
            if r["opaque"]:
                print(f"  opaque  {r['id']:<10} {r['file']}  - {r['opaque']}")
        return 0
    if a.write:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        with open(cap_path, "w", encoding="utf-8") as fh:
            fh.write(cap_text)
        print(f"catalogue/1  wrote {OUT} and {OUT_CAP}  rows:{len(rows)}  shape:{shaped}  opaque:{opaque}  "
              f"names-a-product:{products}")
        return 0
    for p_, t_ in ((path, text), (cap_path, cap_text)):
        rel = os.path.relpath(p_, a.repo)
        if not os.path.exists(p_):
            print(f"catalogue/1  FAIL  {rel} does not exist; run --write")
            return 1
        onfile = open(p_, encoding="utf-8").read()
        if onfile == t_:
            continue
        if p_ == path:
            # A row that left the tree leaves a stale line behind, and a lane that cites it is sent to a row that no
            # longer exists. The rows are named, not counted: "no longer matches" tells a reader that something moved
            # and not what moved (ruling by main, 2026-12-09).
            in_file = row_ids(onfile)
            in_tree = set(row_ids(t_))
            gone = [i for i in in_file if i not in in_tree]
            new = [i for i in row_ids(t_) if i not in set(in_file)]
            if gone or new:
                parts = []
                if gone:
                    parts.append("%d row(s) in the file are not in the tree (%s)" % (len(gone), ", ".join(gone)))
                if new:
                    parts.append("%d row(s) in the tree are not in the file (%s)" % (len(new), ", ".join(new)))
                print(f"catalogue/1  FAIL  {rel} no longer matches the tree: " + "; ".join(parts) + "; run --write")
                return 1
        print(f"catalogue/1  FAIL  {rel} no longer matches the tree; run --write")
        return 1
    current = open(path, encoding="utf-8").read()
    if current == text:
        print(f"catalogue/1  OK  {OUT} matches the tree  rows:{len(rows)}  shape:{shaped}  opaque:{opaque}")
        return 0
    print(f"catalogue/1  FAIL  {OUT} no longer matches the tree; run --write. "
          f"file {len(current)} bytes, tree {len(text)} bytes")
    return 1


if __name__ == "__main__":
    sys.exit(main())

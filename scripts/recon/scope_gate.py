#!/usr/bin/env python3
"""scope-gate - fail closed: a request is made only for an asset the programme's own scope names.

Two sources, and the narrower one wins:
  1. programmes/<slug>/scope.md - the human record, read from the programme's own page, dated.
  2. BugBountyCI/scope/authoritative_scope.yaml - the machine authority, labelled
     legacy_label_copied_unverified in its own header.

Admission is the INTERSECTION. A host in neither source, or in either source's exclusions, is
refused. No implicit wildcards: "*.x.com" does not cover "x.com" and the reverse is not implied.
A named asset with a path ("https://cloudinary.com/console") admits that path prefix only.
"""
from __future__ import annotations
import argparse, json, os, re, sys

URL_RE = re.compile(r"https?://[^\s|)\],;\"'<>]+")
HOST_RE = re.compile(r"^[a-z0-9]([a-z0-9.-]*[a-z0-9])?\.[a-z]{2,}(:\d+)?$")
READ_RE = re.compile(r"[Ss]cope read:\s*([0-9]{4}-[0-9]{2}-[0-9]{2})")


def split_host(url_or_host):
    s = url_or_host.strip()
    rest = s.split("://", 1)[1] if "://" in s else s
    host = rest.split("/", 1)[0]
    path = "/" + rest.split("/", 1)[1] if "/" in rest else ""
    return host.lower(), path


def parse_scope_md(path):
    out = {"assets": [], "excluded": [], "read_date": "", "path": path}
    if not path or not os.path.exists(path):
        return out
    text = open(path, encoding="utf-8", errors="replace").read()
    m = READ_RE.search(text)
    if m:
        out["read_date"] = m.group(1)
    mode = None
    for line in text.splitlines():
        low = line.strip().lower()
        if low.startswith("#"):
            if "out of scope" in low or "not in scope" in low or "exclusion" in low:
                mode = "out"
            elif "in scope" in low or "assets" in low or "targets" in low:
                mode = "in"
            else:
                mode = None
            continue
        if mode is None:
            continue
        bucket = out["assets"] if mode == "in" else out["excluded"]
        for u in URL_RE.findall(line):
            h, p = split_host(u.rstrip(".,"))
            bucket.append({"host": h, "path": p})
        if line.strip().startswith(("|", "-", "*")) and not URL_RE.search(line):
            for tok in re.findall(r"[A-Za-z0-9][A-Za-z0-9.-]*\.[A-Za-z]{2,}(?::\d+)?", line):
                if HOST_RE.match(tok.lower()) and not tok.lower().endswith((".md", ".pdf", ".txt", ".json")):
                    bucket.append({"host": tok.lower(), "path": ""})
    for k in ("assets", "excluded"):
        seen, keep = set(), []
        for a in out[k]:
            key = (a["host"], a["path"])
            if key in seen:
                continue
            seen.add(key)
            keep.append(a)
        out[k] = keep
    return out


def parse_authority(path, slug):
    out = {"in_scope": [], "excluded": [], "live": None, "evidence": "", "id": "", "path": path}
    if not path or not os.path.exists(path):
        return out
    blocks, cur = [], []
    for line in open(path, encoding="utf-8", errors="replace"):
        if re.match(r"^\s*-\s+id:\s*", line):
            if cur:
                blocks.append(cur)
            cur = [line]
        elif cur:
            cur.append(line)
    if cur:
        blocks.append(cur)
    for b in blocks:
        body = "".join(b)
        pats = re.findall(r'pattern:\s*"([^"]+)"', body)
        labels = {p.lstrip("*.").split(".")[0] for p in pats}
        if slug not in labels:
            continue
        out["id"] = re.search(r"id:\s*([A-Za-z0-9._-]+)", body).group(1)
        m = re.search(r"live:\s*(true|false)", body)
        out["live"] = (m.group(1) == "true") if m else None
        m = re.search(r"evidence:\s*([A-Za-z0-9_]+)", body)
        out["evidence"] = m.group(1) if m else ""
        sec = None
        for line in b:
            s = line.strip()
            if s.startswith("in_scope:"):
                sec = "in"
            elif s.startswith(("excluded:", "out_of_scope:")):
                sec = "out"
            elif s.startswith(("non_host_assets:", "note:", "source:", "evidence:", "live:")):
                sec = None
            elif sec:
                for p in re.findall(r'pattern:\s*"([^"]+)"', s):
                    out["in_scope" if sec == "in" else "excluded"].append(p)
        break
    return out


def pattern_match(host, pattern):
    host = host.lower().split(":")[0]
    p = pattern.lower()
    if p.startswith("*."):
        return host.endswith("." + p[2:])
    return host == p


class Gate:
    def __init__(self, slug, scope_md, authority):
        self.slug = slug
        self.md = parse_scope_md(scope_md)
        self.auth = parse_authority(authority, slug)
        self.md_hosts = {(a["host"].split(":")[0], a["path"]) for a in self.md["assets"]}
        self.md_excl = {a["host"].split(":")[0] for a in self.md["excluded"]}

    def sources_present(self):
        return bool(self.md["assets"]), bool(self.auth["in_scope"])

    def admit(self, url_or_host):
        host, path = split_host(url_or_host)
        path = path or "/"
        bare = host.split(":")[0]
        md_present, auth_present = self.sources_present()
        if not md_present and not auth_present:
            return False, "no_scope: neither scope.md nor the authority names this programme", "none", None
        if bare in self.md_excl:
            return False, "excluded_by_scope_md: the programme's own page names this host out of scope", "scope.md", None
        for p in self.auth["excluded"]:
            if pattern_match(bare, p):
                return False, "excluded_by_authority: %s" % p, "authority", None
        prefix = None
        if md_present:
            hit = [(h, p) for (h, p) in self.md_hosts if h == bare]
            if not hit:
                return False, "not_in_scope_md: the programme's own page does not name this host", "scope.md", None
            paths = [p for (_h, p) in hit if p and p != "/"]
            if paths and path:
                if not any(path.startswith(p.rstrip("/") + "/") or path.rstrip("/") == p.rstrip("/") for p in paths):
                    return False, "path_outside_asset: %s is not under %s" % (path, ",".join(sorted(paths))), "scope.md", None
            prefix = sorted(paths)[0] if paths else None
        if auth_present and not any(pattern_match(bare, p) for p in self.auth["in_scope"]):
            return False, "not_in_authority: no in_scope pattern covers this host", "authority", None
        bound = "both" if (md_present and auth_present) else ("scope.md" if md_present else "authority")
        return True, "in_scope", bound, prefix

    def report(self):
        md_present, auth_present = self.sources_present()
        return "\n".join([
            "programme: %s" % self.slug,
            "scope.md: %s (read %s) - %d in-scope asset(s), %d exclusion(s)"
            % (self.md["path"], self.md["read_date"] or "undated", len(self.md["assets"]), len(self.md["excluded"])),
            "authority: id=%s live=%s evidence=%s - %d pattern(s), %d exclusion(s)"
            % (self.auth["id"] or "-", self.auth["live"], self.auth["evidence"] or "-",
               len(self.auth["in_scope"]), len(self.auth["excluded"])),
            "admission: intersection of the two, fail closed (%s)"
            % ("both sources present" if md_present and auth_present else "ONE SOURCE MISSING")])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--scope-md", default="")
    ap.add_argument("--authority", default="")
    ap.add_argument("--check", action="append", default=[])
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    g = Gate(a.slug, a.scope_md, a.authority)
    if a.list:
        print(g.report())
        print("in-scope assets (scope.md):")
        for x in g.md["assets"]:
            print("  %s%s" % (x["host"], x["path"] or ""))
        print("in-scope patterns (authority): %s" % ", ".join(g.auth["in_scope"]))
        print("exclusions: scope.md=%s authority=%s" % (sorted(g.md_excl) or "-", g.auth["excluded"] or "-"))
        return 0
    if not a.check:
        print(g.report())
        return 0
    rc = 0
    for t in a.check:
        ok, reason, bound, prefix = g.admit(t)
        if a.json:
            print(json.dumps({"target": t, "allowed": ok, "reason": reason, "bound_by": bound, "path_prefix": prefix}))
        else:
            print("%-6s %-45s %s" % ("ALLOW" if ok else "REFUSE", t, reason))
        if not ok:
            rc = 3
    return rc


if __name__ == "__main__":
    sys.exit(main())

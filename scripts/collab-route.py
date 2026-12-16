#!/usr/bin/env python3
"""collab-route - the collaboration route: a field and a rule, so a blocked payout does not lose the work.

    python3 scripts/collab-route.py --repo . --write     # regenerate _shared/COLLABORATION.md from the json
    python3 scripts/collab-route.py --repo . --check     # the page and the routes agree, and every route is complete
    python3 scripts/collab-route.py --repo . --prove     # planted cases

His ask, 2026-12-06 02:45 (`01M94CZS9G6M8NZMKAPYZTHPQ8`): if a platform demands something he does not have, a
friend or partner submits it as a collaboration rather than the programme being lost. Nothing in either
repository recorded a collaborator, a delegated submission, or a route for one.

What the rule is, and it is enforced here rather than described:

  * a route exists for a programme whose payout the estate cannot receive, and it names the blocker with the
    file it was read in;
  * a route with a named collaborator carries his word - the message id - because the submission goes under
    someone else's name and that is his to give, not a lane's;
  * a route with no collaborator says `why_not`, so an empty field is a statement rather than a blank;
  * the platform's own rule on a third party submitting is quoted, or marked `unread` - and an `unread` route
    is not a route a lane may use.

Exit: 0 the routes are complete and the page matches, 1 a route is incomplete or the page is stale.
"""

import argparse
import json
import os
import sys

ROUTES = os.path.join("_shared", "COLLABORATION.json")
PAGE = os.path.join("_shared", "COLLABORATION.md")


def load(repo):
    path = os.path.join(repo, ROUTES)
    if not os.path.isfile(path):
        return None
    try:
        return json.loads(open(path, encoding="utf-8").read())
    except Exception:
        return None


def defects(doc, repo="."):
    out = []
    if doc is None:
        return ["%s is missing or not json" % ROUTES]
    seen = set()
    for r in doc.get("routes") or []:
        p = r.get("programme") or ""
        if not p:
            out.append("a route names no programme")
            continue
        if p in seen:
            out.append("%s has two routes: one programme, one route" % p)
        seen.add(p)
        if r.get("status") not in ("open", "dropped"):
            out.append("%s: status must be open or dropped, not %r" % (p, r.get("status")))
        if r.get("status") == "dropped" and not r.get("why_not"):
            out.append("%s is dropped and says no reason" % p)
        if r.get("collaborator"):
            if not r.get("his_word"):
                out.append("%s names a collaborator (%s) with no word from him: a submission under someone "
                           "else's name is his to approve" % (p, r["collaborator"]))
            if (r.get("platform_rule") or "unread").strip().lower() == "unread":
                out.append("%s names a collaborator but the platform's rule on delegated submission is unread" % p)
        elif not r.get("why_not"):
            out.append("%s names no collaborator and no reason" % p)
        if not r.get("read_in") or not os.path.exists(os.path.join(repo, r["read_in"])):
            out.append("%s: the blocker cites %r, which is not in the tree" % (p, r.get("read_in")))
    return out


def render(repo, doc):
    routes = doc.get("routes") or []
    open_routes = [r for r in routes if r.get("status") == "open"]
    ready = [r for r in open_routes if r.get("collaborator") and r.get("his_word")
             and (r.get("platform_rule") or "unread").lower() != "unread"]
    md = ["# The collaboration route - a blocked payout does not lose the work", "",
          "**His ask.** 2026-12-06 02:45 (`%s`): if a platform demands something he does not have, a friend or "
          "partner submits it as a collaboration rather than the programme being lost." % doc.get("his_ask", ""), "",
          "**The rule, enforced by `scripts/collab-route.py --check`.** A route names the blocker with the file it "
          "was read in. A route with a collaborator carries his word (the message id) and the platform's own rule "
          "on a third party submitting, quoted; an `unread` platform rule is not a route a lane may use. A route "
          "with no collaborator says why, so an empty field is a statement rather than a blank.", "",
          "**Routes: %d open, %d ready to submit through a partner, %d dropped.**"
          % (len(open_routes), len(ready), len([r for r in routes if r.get("status") == "dropped"])), "",
          "| programme | what the estate cannot provide | collaborator | platform rule | his word | state |",
          "| --- | --- | --- | --- | --- | --- |"]
    for r in routes:
        md.append("| `%s` | %s | %s | %s | %s | %s |" % (
            r.get("programme"), (r.get("blocker") or "")[:150],
            r.get("collaborator") or "none named",
            (r.get("platform_rule") or "unread")[:60],
            r.get("his_word") or "none",
            r.get("status") + (" - " + r["why_not"] if r.get("why_not") else "")))
    md += ["", "**What this file is not.** It does not register an account, name a partner on his behalf, or send "
           "anything. A route becomes usable when he names the person and says yes, and when the platform's own "
           "rule has been read; until then the row is a record of what is blocked and what would unblock it.", "",
           "**Sources.** `_shared/COLLABORATION.json` (the routes), and the file each blocker quotes.", ""]
    return "\n".join(md)


def write(repo):
    doc = load(repo)
    if doc is None:
        return 1
    text = render(repo, doc)
    path = os.path.join(repo, PAGE)
    old = open(path, encoding="utf-8").read() if os.path.isfile(path) else None
    if old != text:
        open(path, "w", encoding="utf-8").write(text)
        print("wrote %s" % PAGE)
    return 0


def check(repo):
    doc = load(repo)
    out = defects(doc, repo)
    if doc is not None:
        text = render(repo, doc)
        path = os.path.join(repo, PAGE)
        if not os.path.isfile(path):
            out.append("%s is missing; run --write" % PAGE)
        elif open(path, encoding="utf-8").read() != text:
            out.append("%s is out of date with the routes; run --write" % PAGE)
    return out


def prove():
    import shutil
    import tempfile

    root = tempfile.mkdtemp(prefix="collab-route-")
    os.makedirs(os.path.join(root, "_shared"))
    os.makedirs(os.path.join(root, "programmes", "alpha"))
    open(os.path.join(root, "programmes", "alpha", "README.md"), "w").write("KYC required\n")
    base = {"schema": "zt-collaboration/1", "his_ask": "x", "routes": [{
        "programme": "alpha", "blocker": "KYC", "read_in": "programmes/alpha/README.md",
        "needs_collaborator": True, "collaborator": None, "platform_rule": "unread",
        "his_word": None, "status": "open", "why_not": "no partner named yet"}]}
    cases = []
    json.dump(base, open(os.path.join(root, "_shared", "COLLABORATION.json"), "w"))
    cases.append(("a route with no collaborator and a reason passes", defects(base, root), []))
    bad = json.loads(json.dumps(base))
    bad["routes"][0]["why_not"] = ""
    cases.append(("an empty field with no reason fails", len(defects(bad, root)) > 0, True))
    bad2 = json.loads(json.dumps(base))
    bad2["routes"][0]["collaborator"] = "a partner"
    cases.append(("a collaborator without his word fails", any("his word" in d or "approve" in d for d in defects(bad2, root)), True))
    bad3 = json.loads(json.dumps(base))
    bad3["routes"][0]["collaborator"] = "a partner"
    bad3["routes"][0]["his_word"] = "01M9ABC"
    cases.append(("a collaborator with his word but an unread platform rule fails",
                  any("unread" in d for d in defects(bad3, root)), True))
    good = json.loads(json.dumps(bad3))
    good["routes"][0]["platform_rule"] = "\"third parties may submit with the owner's consent\""
    cases.append(("a complete route passes", defects(good, root), []))
    json.dump(good, open(os.path.join(root, "_shared", "COLLABORATION.json"), "w"))
    write(root)
    cases.append(("the page matches after --write", check(root), []))
    open(os.path.join(root, "_shared", "COLLABORATION.md"), "a").write("edited\n")
    cases.append(("a hand-edited page fails", len(check(root)), 1))
    shutil.rmtree(root, ignore_errors=True)
    bad_n = 0
    for name, got, want in cases:
        ok = got == want
        bad_n += 0 if ok else 1
        print("%-58s %s" % (name, "ok" if ok else "FAIL got %r want %r" % (got, want)))
    return 0 if bad_n == 0 else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="the collaboration route")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--prove", action="store_true")
    args = ap.parse_args(argv)
    if not os.path.isdir(os.path.join(args.repo, "_shared")):
        print("no _shared/ under %s" % args.repo)
        return 2
    if args.prove:
        return prove()
    if args.write:
        write(args.repo)
    out = check(args.repo)
    for d in out:
        print("DEFECT %s" % d)
    if out:
        return 1
    print("ok: every route is complete and the page matches")
    return 0


if __name__ == "__main__":
    sys.exit(main())

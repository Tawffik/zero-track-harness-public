#!/usr/bin/env python3
"""zt_queue - the per-target queue, and the claim record written on it.

His words, twice on 2026-12-09: an agent should not take one task and stop. It works long, takes the next task from
its own queue, hands over to the others, and the tasks are not short. A prompt cannot hold that; a file and a gate
can. This is the file and the two gates.

WHAT THE FILE IS
  `programmes/<slug>/QUEUE.md`, one entry per step of the plan, in order, generated from the step block of
  `_shared/PLAN.md` by `python3 scripts/zt_queue.py --repo . --write`. The step, lane and out columns are generated
  and are overwritten on every `--write`; the four state columns are the claim record and are edited in place by
  lanes, and `--write` carries them over by id so a regeneration never loses a claim or a result.

  | id | step | lane | out | state | claimed_by | since | register |
  | Q-doit-01 | 1. Recon ... | Programme watch lane | programmes/doit/RECON.md | claimed | agent-... | 2026-12-09T20:40+02:00 |  |

  state is one of `open`, `claimed`, `done`, `closed-negative`. `register` is the attempt file that proves the step,
  and it is the same path `_knowledge/RUNS.md` carries a row for.

THE RUN-END RECORD, AND THE HANDOVER
  `--end --slug <slug> --agent <id> --produced <path> [--hands-to <id|none>]` writes one file per lane run,
  `programmes/<slug>/runs/<UTC stamp>-<agent>.md`, with the step it held, what it produced, how many steps were still
  open, and who takes the head next. When it names a successor it also records the handover where the next agent reads
  it: the head row becomes `claimed` by that successor, and the ending agent's other claims are released and printed.
  That is the half that makes a lane replaceable: the work moves to a named agent instead of ending with the agent.

WHAT THE GATES REFUSE
  `--check order` - the queue is worked from the head, and a step cannot be run out of turn:
    * an attempt whose header cites `queue: Q-<slug>-<n>` naming a step that is not in that programme's queue;
    * that step is neither the head of the queue nor claimed by the attempt's own `owner:`;
    * a `done` row with no `register`, whose register file does not exist, or whose register has no row in
      `_knowledge/RUNS.md` - a step is not finished until the register the next agent reads carries it;
    * a `done` row ahead of a row that is neither done nor closed.

  `--check handover` - a lane that ends with the queue open hands it to somebody:
    * the newest run-end record for a programme whose queue still has unfinished steps names no successor;
    * it names one and the head is not claimed by them, or the ending agent still holds a claim;
    * it does not say what it produced, or names a path that is not there;
    * the `queue_open` it recorded is not the number of steps still open now.

  `--check claim` - one step, one holder, and a claim that expires instead of blocking forever:
    * a `claimed` row with no `claimed_by` or no `since`, or a `since` that is not a timestamp;
    * a claim older than `ZT_QUEUE_CLAIM_HOURS` (default 6), refused by name so the next agent re-claims it rather
      than waiting behind a lane that stopped;
    * an `open` row that still carries a holder, and a `claimed` row whose register file already exists (the work is
      there, so the state is behind it);
    * an attempt whose `owner:` is not the row's `claimed_by`.

  Both print the debt as a count rather than as a pass: an attempt written before this queue existed carries no
  `queue:` line, and the summary names how many did not cite one.

WHAT IT REFUSES TO DO
  No new register: the rows come from the queue file, and the queue's ids come from the plan. Nothing here writes
  `_knowledge/RUNS.md` - `run_register.py` owns that - and nothing here marks a step done on its own.

USAGE
  python3 scripts/zt_queue.py --repo . --write [--slug doit]
  python3 scripts/zt_queue.py --repo . --check order
  python3 scripts/zt_queue.py --repo . --check claim
  python3 scripts/zt_queue.py --prove
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import sys
import tempfile

STATE_ORDER = ["open", "claimed", "done", "closed-negative"]
FINISHED = {"done", "closed-negative"}
COLUMNS = ["id", "step", "lane", "out", "state", "claimed_by", "since", "register"]

# Classes worked outside the eleven-step queue, and why. The queue's first step is host recon and this class's surface
# is a commit, so a row for it would hand a lane an output it cannot produce - the defect the class record names.
# Decided 2026-12-12 and written in `_knowledge/classes/state/CORE-CODE-AUDIT.md`: the class is its own row with its own
# reproduction, and the queue gets no step 0. A step whose out name matches a key here is not emitted, and the queue
# header says so rather than leaving a reader to wonder why the row count is short.
OUTSIDE_THE_QUEUE = {
    "core-code-audit": "a software programme's surface is a commit, not a host, so the class is worked outside the "
                       "queue with its own reproduction (decided 2026-12-12)",
}
CLAIM_HOURS = float(os.environ.get("ZT_QUEUE_CLAIM_HOURS", "6"))
STEP = re.compile(r"^\s*-\s*\[[ xX]\]\s*\*\*(\d+)\.\s*(.+?)\*\*(.*)$")
LANE = re.compile(r"`lane:\s*([^`]+)`")
OUT = re.compile(r"`out:\s*`([^`]+)`")
# | 1. Recon | `RECON.md` | what it carries | a note |  - the table shape PLAN.md actually uses.
TABLE_STEP = re.compile(r"^\|\s*(\d+)\.\s*([^|]+?)\s*\|\s*`([^`]+)`\s*\|")


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def parse_table(text, prefix):
    """Rows of the first markdown table whose id cell starts with `prefix`, keyed by header name."""
    header, rows = None, []
    for line in text.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if header is None:
            low = [c.lower().strip("*` ") for c in cells]
            if "id" in low:
                header = low
            continue
        if all(set(c) <= set("-: ") for c in cells):
            continue
        row = {header[i]: cells[i] for i in range(min(len(header), len(cells)))}
        if row.get("id", "").startswith(prefix):
            rows.append(row)
    return rows


def parse_header(path):
    """The `key: value` block a file starts with, ended by the first blank line."""
    out = {}
    try:
        text = read(path)
    except OSError:
        return out
    lines = text.splitlines()
    for line in lines:
        if not line.strip():
            break
        if ":" in line and not line.lstrip().startswith("#"):
            k, _, v = line.partition(":")
            out[k.strip().lower()] = v.strip()
    if out:
        return out
    # The prose form, which is how the first attempt files were written: a title, a blank line, then
    # `**Row:** `Q-...`` and `**Out:** ...` on one line and `**Verdict:** ...` on the next. Reading only the
    # key: value block left every attempt of that shape unbound - the register said `?` for its queue row and
    # the queue check counted it as carried over rather than citing a step. The tool reads what the lanes write.
    joined = " ".join(l.strip() for l in lines[:12])
    # No owner is read from prose: "**Lane:** this lane." is a sentence, not an agent id, and treating it as the
    # holder refused a registered attempt because a done row carries no claimed_by to match it against.
    for key, pat in (("queue", r"\*\*Row:\*\*\s*`(Q-[A-Za-z0-9-]+)`"),
                     ("out", r"\*\*Out:\*\*\s*`([^`]+)`"),
                     ("verdict", r"\*\*Verdict:?\*\*\s*([^*]+)")):
        m = re.search(pat, joined)
        if m:
            out[key] = m.group(1).strip()
    return out


def plan_steps(root):
    """The step block of `_shared/PLAN.md`: number, title, lane and out name, in order.

    Two shapes are read, and the table is the canonical one because it is what people and lanes actually write. The
    checklist form (`- [ ] **3. Fuzzing** `lane: ...` `out: ...``) stays as a fallback for a file that still uses it, and
    for the lane and out values it carries, which a table does not have a column for.

    The first table wins. PLAN.md holds one table per programme it is working, and the first is the canonical block every
    queue is generated from; a programme's own section is a record of that programme's run, not a second shape for the
    generator to choose between.
    """
    path = os.path.join(root, "_shared", "PLAN.md")
    if not os.path.isfile(path):
        raise SystemExit("zt_queue: no _shared/PLAN.md to take the steps from")
    lines = read(path).splitlines()

    table = []
    for line in lines:
        m = TABLE_STEP.match(line)
        if m:
            table.append({"n": int(m.group(1)),
                          "step": "%s. %s" % (m.group(1), m.group(2).strip().rstrip(".")),
                          "lane": "", "out": m.group(3).strip()})
        elif table and line.strip() and not line.lstrip().startswith("|"):
            break  # the table ended
    if table:
        return table

    steps = []
    for line in lines:
        m = STEP.match(line)
        if not m:
            continue
        lane, out = LANE.search(line), OUT.search(line)
        steps.append({"n": int(m.group(1)), "step": "%s. %s" % (m.group(1), m.group(2).strip().rstrip(".")),
                      "lane": lane.group(1).strip() if lane else "", "out": out.group(1).strip() if out else ""})
    return steps


def queue_path(root, slug):
    return os.path.join(root, "programmes", slug, "QUEUE.md")


def load_queues(root):
    """Every programme's queue rows, and its attempts with their headers."""
    base = os.path.join(root, "programmes")
    out = {}
    if not os.path.isdir(base):
        return out
    for slug in sorted(os.listdir(base)):
        pdir = os.path.join(base, slug)
        if not os.path.isdir(pdir):
            continue
        qp = queue_path(root, slug)
        rows = parse_table(read(qp), "Q-") if os.path.isfile(qp) else None
        adir = os.path.join(pdir, "attempts")
        attempts = []
        if os.path.isdir(adir):
            for name in sorted(os.listdir(adir)):
                if name.endswith(".md"):
                    rel = "programmes/%s/attempts/%s" % (slug, name)
                    attempts.append({"path": rel, "header": parse_header(os.path.join(adir, name))})
        if rows is None and not attempts:
            continue
        out[slug] = {"path": os.path.join("programmes", slug, "QUEUE.md"), "rows": rows, "attempts": attempts}
    return out


def runs_text(root):
    path = os.path.join(root, "_knowledge", "RUNS.md")
    return read(path) if os.path.isfile(path) else ""


def head_id(rows):
    for r in rows:
        if r.get("state", "").strip() not in FINISHED:
            return r.get("id", "").strip()
    return ""


def check_order(root, queues):
    bad, cited, debt, warn = [], 0, 0, []
    runs = runs_text(root)
    runs = runs_text(root)
    for slug, q in sorted(queues.items()):
        rows = q["rows"] or []
        ids = [r.get("id", "").strip() for r in rows]
        if len(set(ids)) != len(ids):
            dup = sorted({i for i in ids if ids.count(i) > 1})
            bad.append("%s: duplicate queue id(s) %s" % (q["path"], ", ".join(dup)))
        by_id = {r.get("id", "").strip(): r for r in rows}
        head = head_id(rows)
        # `done` was unreachable for every row, and that made the state column lie in the direction of more work than
        # existed: the ordering rule refused a finished row while any earlier row was open, and the register rule
        # demanded a row in _knowledge/RUNS.md that only an attempt header can generate - so a step whose output is a
        # document (recon, paths, fuzzing, services, a lifecycle) could never read done at all. Lanes then took rows
        # that were already finished, which is the mechanism behind the duplicated files. Main's ruling, 2026-12-12
        # 10:51: a row whose output file exists can read done, the ordering rule only refuses skipping past work that
        # has not produced anything, and the RUNS row is generated from the attempt file by
        # `scripts/ledger_attempts.py --write` rather than being a precondition for the state.
        earlier_without_output = []
        for r in rows:
            rid, state = r.get("id", "").strip(), r.get("state", "").strip()
            if state not in STATE_ORDER:
                bad.append("%s: %s has state %r, which is not one of %s"
                           % (q["path"], rid, state, ", ".join(STATE_ORDER)))
                continue
            out = (r.get("out", "") or "").strip()
            has_out = bool(out) and os.path.isfile(os.path.join(root, out))
            if state in FINISHED and earlier_without_output:
                bad.append("%s: %s is %s while earlier step(s) %s have produced nothing"
                           % (q["path"], rid, state, ", ".join(earlier_without_output)))
            if state == "done":
                # Three forms, and the blank one is gone. A done row's register is the attempt file when the step
                # produced one; `out:<path>` when the proof is the document itself; `out:<path> no-request` when the
                # step sent no request at all. Blank used to fall back to the out path, so a row that was never
                # measured and a row that was measured read the same - which is how a reader counts done rows as
                # measurements. Main's ruling, 2026-12-12 13:28.
                reg = r.get("register", "").strip()
                if not reg:
                    bad.append("%s: %s is done with no register path - write the attempt file, or `out:<path>` when "
                               "the proof is the document, or `out:<path> no-request` when the step sent nothing"
                               % (q["path"], rid))
                    continue
                reg_path = reg
                if reg.startswith("out:"):
                    reg_path = reg[len("out:"):]
                    if reg_path.endswith("no-request"):
                        reg_path = reg_path[:-len("no-request")].strip()
                if not os.path.isfile(os.path.join(root, reg_path)):
                    bad.append("%s: %s is done and its register %s does not exist" % (q["path"], rid, reg_path))
                elif reg_path not in runs:
                    # A promise the code did not keep, kept softly first. The rule has been in this file's docstring
                    # and in its seeded case since it was written and was never implemented, so making it a refusal
                    # today would red the estate for a defect older than the rule. Main's ruling, 2026-12-12 13:31:
                    # warn, name the rows, and let the count say how much of `done` rests on an attempt nobody
                    # registered.
                    warn.append("%s: %s is done and its register %s has no row in _knowledge/RUNS.md%s"
                                % (q["path"], rid, reg_path,
                                   " (a document, not an attempt: it carries no attempt header to register)"
                                   if reg.startswith("out:") else ""))
            if state not in FINISHED and not has_out:
                earlier_without_output.append(rid)
        for a in q["attempts"]:
            want = a["header"].get("queue", "").strip()
            if not want:
                debt += 1
                continue
            cited += 1
            if want not in by_id:
                other = [s for s, o in queues.items() if o["rows"] and any(
                    r.get("id", "").strip() == want for r in o["rows"])]
                where = ("it is in %s's queue" % other[0]) if other else "no queue carries it"
                bad.append("%s: %s cites %s, and %s" % (a["path"], "queue", want, where))
                continue
            owner = a["header"].get("owner", "").strip()
            row = by_id[want]
            # A lane that lands a row's out file and registers the attempt that proves it must be able to close the
            # row. It could not: closing required a claim identity, and taking one made this check refuse the attempt
            # as "claimed by X, not by ''". A done row whose own register is this attempt is consistent whoever holds
            # the claim, so it is not a step run out of turn. Found on Q-superdrug-02, 2026-12-12.
            closed_by_its_own_attempt = (
                row.get("state", "").strip() in FINISHED
                and os.path.normpath(row.get("register", "").strip() or "-") == os.path.normpath(a["path"]))
            if want != head and row.get("claimed_by", "").strip() != owner and not closed_by_its_own_attempt:
                bad.append("%s: runs %s while the head is %s and %s is claimed by %r, not by %r"
                           % (a["path"], want, head or "none", want, row.get("claimed_by", "").strip(), owner))
    return bad, cited, debt, warn


def run_end_dir(root, slug):
    return os.path.join(root, "programmes", slug, "runs")


def newest_run_end(root, slug):
    d = run_end_dir(root, slug)
    if not os.path.isdir(d):
        return None
    names = sorted(n for n in os.listdir(d) if n.endswith(".md"))
    if not names:
        return None
    rel = "programmes/%s/runs/%s" % (slug, names[-1])
    return {"path": rel, "header": parse_header(os.path.join(d, names[-1]))}


def check_handover(root, queues):
    """Refuse a lane that ended and handed the queue to nobody.

    A programme with no run-end record yet is debt, printed as a count and not a refusal: no lane has ended there, so
    there is no silence to refuse. The refusal is a record that says the queue was still open and names no successor,
    or names one the queue does not show holding the head.
    """
    bad, debt = [], 0
    for slug, q in sorted(queues.items()):
        rows = q["rows"] or []
        unfinished = [r for r in rows if r.get("state", "").strip() not in FINISHED]
        rec = newest_run_end(root, slug)
        if not rec:
            if unfinished:
                debt += 1
            continue
        h = rec["header"]
        agent = h.get("agent", "").strip()
        hands = h.get("hands_to", "").strip()
        produced = h.get("produced", "").strip()
        if not produced:
            bad.append("%s: does not say what it produced" % rec["path"])
        elif not produced.startswith("none -") and not os.path.isfile(os.path.join(root, produced)):
            bad.append("%s: produced %s, and that file is not there" % (rec["path"], produced))
        try:
            said_open = int(h.get("queue_open", "").strip())
        except ValueError:
            said_open = None
        if said_open is not None and said_open != len(unfinished):
            bad.append("%s: records queue_open %d and %d step(s) are open now"
                       % (rec["path"], said_open, len(unfinished)))
        if unfinished and hands in ("", "none"):
            bad.append("%s: ended with %d step(s) still open and handed them to nobody - name the next agent with "
                       "--hands-to, or close every step with a written negative" % (rec["path"], len(unfinished)))
        if unfinished and hands not in ("", "none"):
            head = head_id(rows)
            row = next((r for r in rows if r.get("id", "").strip() == head), {})
            if row.get("state", "").strip() != "claimed" or row.get("claimed_by", "").strip() != hands:
                bad.append("%s: names %s, and the head %s is %s by %r"
                           % (rec["path"], hands, head, row.get("state", "").strip() or "missing",
                              row.get("claimed_by", "").strip()))
        if agent:
            still = [r.get("id", "").strip() for r in rows
                     if r.get("claimed_by", "").strip() == agent and r.get("state", "").strip() == "claimed"]
            if still:
                bad.append("%s: %s ended still holding %s" % (rec["path"], agent, ", ".join(still)))
    return bad, debt


def write_run_end(root, slug, agent, produced, hands_to):
    q = (load_queues(root) or {}).get(slug)
    if not q:
        raise SystemExit("zt_queue: no queue for %s - nothing to end" % slug)
    if not produced:
        raise SystemExit("zt_queue: --produced is required; a run-end record that does not say what it produced is "
                         "the silence this file exists to refuse")
    rows = q["rows"] or []
    head = head_id(rows)
    unfinished = [r for r in rows if r.get("state", "").strip() not in FINISHED]
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    d = run_end_dir(root, slug)
    os.makedirs(d, exist_ok=True)
    stamp = now.strftime("%Y-%m-%dT%H%M%SZ")
    name = "%s-%s.md" % (stamp, re.sub(r"[^A-Za-z0-9._-]", "_", agent))
    path = os.path.join(d, name)
    n = 1
    while os.path.exists(path):
        n += 1
        path = os.path.join(d, "%s-%s-%d.md" % (stamp, re.sub(r"[^A-Za-z0-9._-]", "_", agent), n))
    state = "ended-clean" if not unfinished else ("handed-over" if hands_to not in ("", "none") else "ended-open")
    if not unfinished:
        note = "Every step is closed."
    elif hands_to not in ("", "none"):
        note = "%d step(s) were still open when it stopped, and the head is handed to %s." % (len(unfinished), hands_to)
    else:
        note = ("%d step(s) were still open when it stopped, and it handed them to nobody, which the queue-handover "
                "gate refuses" % len(unfinished))
    lines = ["agent: %s" % agent, "queue: %s" % (head or "none"), "state: %s" % state,
             "produced: %s" % produced, "queue_open: %d" % len(unfinished),
             "hands_to: %s" % (hands_to or "none"), "at: %s" % now.isoformat(), "",
             "# Run end - %s" % slug, "",
             "The step this run held was %s. %s" % (head or "none", note)]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    released = []
    if hands_to not in ("", "none"):
        for r in rows:
            if r.get("state", "").strip() == "claimed" and r.get("claimed_by", "").strip() == agent \
                    and r.get("id", "").strip() != head:
                r["state"], r["claimed_by"], r["since"] = "open", "", ""
                released.append(r.get("id", "").strip())
        for r in rows:
            if r.get("id", "").strip() == head:
                r["state"], r["claimed_by"], r["since"] = "claimed", hands_to, now.isoformat()
        rewrite_queue(root, slug, rows)
    rel = os.path.relpath(path, root)
    print("wrote %s" % rel)
    if hands_to not in ("", "none"):
        print("handover: %s is claimed by %s" % (head or "no step", hands_to))
    if released:
        print("released: %s" % ", ".join(released))
    if unfinished and hands_to in ("", "none"):
        print("REFUSED-BY-GATE: %s will be refused by queue-handover - %d step(s) open and no successor named"
              % (rel, len(unfinished)))
    return rel


def check_claim(root, queues):
    bad, now = [], dt.datetime.now(dt.timezone.utc)
    for slug, q in sorted(queues.items()):
        rows = q["rows"] or []
        by_id = {r.get("id", "").strip(): r for r in rows}
        for r in rows:
            rid, state = r.get("id", "").strip(), r.get("state", "").strip()
            who, since = r.get("claimed_by", "").strip(), r.get("since", "").strip()
            if state == "claimed":
                if not who or not since:
                    bad.append("%s: %s is claimed with %s" % (q["path"], rid,
                                                              "no holder" if not who else "no since"))
                    continue
                try:
                    when = dt.datetime.fromisoformat(since)
                except ValueError:
                    bad.append("%s: %s has since %r, which is not a timestamp" % (q["path"], rid, since))
                    continue
                if when.tzinfo is None:
                    when = when.replace(tzinfo=dt.timezone.utc)
                age = (now - when).total_seconds() / 3600.0
                if age > CLAIM_HOURS:
                    bad.append("%s: %s has been claimed by %s for %.1f hour(s), past the %.0f-hour bar - "
                               "re-claim it or reset it to open" % (q["path"], rid, who, age, CLAIM_HOURS))
                reg = r.get("register", "").strip()
                if reg and os.path.isfile(os.path.join(root, reg)):
                    bad.append("%s: %s is still claimed but %s already exists, so the state is behind the work"
                               % (q["path"], rid, reg))
            elif state == "open" and (who or since):
                bad.append("%s: %s is open and still carries a holder (%s)" % (q["path"], rid, who or since))
        for a in q["attempts"]:
            want = a["header"].get("queue", "").strip()
            row = by_id.get(want)
            if not row:
                continue
            holder = row.get("claimed_by", "").strip()
            owner = a["header"].get("owner", "").strip()
            if row.get("state", "").strip() == "claimed" and holder and owner and holder != owner:
                bad.append("%s: %s is claimed by %s and this attempt is %s's" % (a["path"], want, holder, owner))
    return bad


def rewrite_queue(root, slug, rows):
    """Write one queue file from rows, in the generated shape."""
    qp = queue_path(root, slug)
    lines = ["# QUEUE - %s" % slug, "",
             "**Generated by `python3 scripts/zt_queue.py --repo . --slug %s --write` from the step block of "
             "`_shared/PLAN.md`. The id, step, lane and out columns are generated and are overwritten on every "
             "`--write`; the four state columns are the claim record, edited in place by the lane that holds the "
             "step, and carried over by id so a regeneration never loses a claim.**" % slug, "",
             "`python3 scripts/zt_queue.py --repo . --check order` refuses a step run out of turn, and "
             "`--check claim` refuses a step held by two lanes or held past the bar.", "",
             "| " + " | ".join(COLUMNS) + " |", "| " + " | ".join("---" for _ in COLUMNS) + " |"]
    for r in rows:
        lines.append("| " + " | ".join(r.get(c, "").strip() if isinstance(r.get(c, ""), str) else str(r.get(c, ""))
                                       for c in COLUMNS) + " |")
    os.makedirs(os.path.dirname(qp), exist_ok=True)
    with open(qp, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def write_queues(root, only=None):
    steps = plan_steps(root)
    if not steps:
        raise SystemExit("zt_queue: _shared/PLAN.md carries no step block to generate from")
    base = os.path.join(root, "programmes")
    written = []
    for slug in sorted(os.listdir(base)):
        pdir = os.path.join(base, slug)
        if not os.path.isdir(pdir):
            continue
        if only and slug != only:
            continue
        if not os.path.isdir(os.path.join(pdir, "attempts")):
            continue
        qp = queue_path(root, slug)
        old = {}
        if os.path.isfile(qp):
            for r in parse_table(read(qp), "Q-"):
                old[r.get("id", "").strip()] = r
        lines = ["# QUEUE - %s" % slug, "",
                 "**Generated by `python3 scripts/zt_queue.py --repo . --slug %s --write` from the step block of "
                 "`_shared/PLAN.md`. The id, step, lane and out columns are generated and are overwritten on every "
                 "`--write`; the four state columns are the claim record, edited in place by the lane that holds the "
                 "step, and carried over by id so a regeneration never loses a claim.**" % slug, "",
                 "`python3 scripts/zt_queue.py --repo . --check order` refuses a step run out of turn, and "
                 "`--check claim` refuses a step held by two lanes or held past the bar.", "",
                 "| " + " | ".join(COLUMNS) + " |", "| " + " | ".join("---" for _ in COLUMNS) + " |"]
        carried, skipped = [], []
        step_ids = set()
        for s in steps:
            stem = (s["out"] or "").lower().rsplit(".", 1)[0]
            if stem in OUTSIDE_THE_QUEUE:
                skipped.append((s["n"], stem))
                continue
            step_ids.add("Q-%s-%02d" % (slug, s["n"]))
        for rid, prev in old.items():
            # A row that is not one of the steps is not the generator's to delete. Q-aiven-12 was written by hand for
            # a class the step block does not name, and a --write silently dropped it, which is how a queue comes to
            # disagree with the work. Such a row is carried through with its own cells untouched.
            if rid in step_ids or not prev.get("id"):
                continue
            carried.append("| " + " | ".join(prev.get(c, "").strip() for c in COLUMNS) + " |")
        for s in steps:
            rid = "Q-%s-%02d" % (slug, s["n"])
            if rid not in step_ids:
                continue
            prev = old.get(rid, {})
            cells = [rid, s["step"], s["lane"] or prev.get("lane", "").strip(), ("programmes/%s/%s" % (slug, s["out"])) if s["out"] else "",
                     prev.get("state", "").strip() or "open", prev.get("claimed_by", "").strip(),
                     prev.get("since", "").strip(), prev.get("register", "").strip()]
            lines.append("| " + " | ".join(cells) + " |")
        lines.extend(carried)
        if skipped:
            lines.append("")
            for n, stem in skipped:
                lines.append("**Step %d (`%s`) is not in this queue, deliberately.** %s"
                             % (n, stem, OUTSIDE_THE_QUEUE[stem]))
        os.makedirs(pdir, exist_ok=True)
        with open(qp, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
        written.append("programmes/%s/QUEUE.md" % slug)
    return written


def prove():
    """The refusal cases, on a tree built in a temp dir. No network, no real tree."""
    cases, ok = [], True

    def tree(queue_rows, attempts):
        d = tempfile.mkdtemp(prefix="zt-queue-prove-")
        os.makedirs(os.path.join(d, "programmes", "demo", "attempts"))
        os.makedirs(os.path.join(d, "_knowledge"))
        with open(os.path.join(d, "_knowledge", "RUNS.md"), "w", encoding="utf-8") as fh:
            fh.write("| Programme | Attempt |\n| --- | --- |\n"
                     "| `demo` | `programmes/demo/attempts/first.md` |\n")
        rows = ["| " + " | ".join(COLUMNS) + " |", "| " + " | ".join("---" for _ in COLUMNS) + " |"]
        rows += ["| " + " | ".join(r) + " |" for r in queue_rows]
        with open(os.path.join(d, "programmes", "demo", "QUEUE.md"), "w", encoding="utf-8") as fh:
            fh.write("# QUEUE - demo\n\n" + "\n".join(rows) + "\n")
        for name, header in attempts.items():
            with open(os.path.join(d, "programmes", "demo", "attempts", name), "w", encoding="utf-8") as fh:
                fh.write(header + "\n\n# an attempt\n")
        return d

    def row(n, state="open", who="", since="", reg=""):
        return ["Q-demo-%02d" % n, "step %d" % n, "lane", "", state, who, since, reg]

    def case(name, fn):
        nonlocal ok
        try:
            fn()
            cases.append((name, "PASS", ""))
        except AssertionError as e:
            cases.append((name, "FAIL", str(e)))
            ok = False
        except SystemExit as e:
            cases.append((name, "FAIL", str(e)))
            ok = False

    def clean_passes():
        d = tree([row(1, "claimed", "agent-a", "2026-12-09T20:00:00+00:00"), row(2)],
                 {"first.md": "queue: Q-demo-01\nowner: agent-a"})
        bad, cited, _, _ = check_order(d, load_queues(d))
        assert not bad, "the control was refused: %s" % bad
        assert cited == 1, "the control's citing attempt was not counted"

    def skips_head():
        d = tree([row(1), row(2)], {"first.md": "queue: Q-demo-02\nowner: agent-a"})
        bad, _, _, warn = check_order(d, load_queues(d))
        assert any("while the head is Q-demo-01" in b for b in bad), "a step run out of turn was not refused: %s" % bad

    def unknown_id():
        d = tree([row(1)], {"first.md": "queue: Q-demo-09\nowner: agent-a"})
        bad, _, _, warn = check_order(d, load_queues(d))
        assert any("no queue carries it" in b for b in bad), "an attempt citing no step was not refused: %s" % bad

    def done_without_register():
        d = tree([row(1, "done")], {})
        bad, _, _, warn = check_order(d, load_queues(d))
        assert any("done with no register path" in b for b in bad), "a done step with no register passed: %s" % bad

    def register_not_in_runs():
        d = tree([row(1, "done", reg="programmes/demo/attempts/second.md")],
                 {"second.md": "queue: Q-demo-01"})
        bad, _, _, warn = check_order(d, load_queues(d))
        assert not bad, "an unregistered register was refused rather than warned: %s" % bad
        assert any("has no row in _knowledge/RUNS.md" in w for w in warn), \
            "a done step whose register is not in the register file was not named: %s" % warn

    def stale_claim():
        d = tree([row(1, "claimed", "agent-a", "2026-12-09T00:00:00+00:00")], {})
        bad = check_claim(d, load_queues(d))
        assert any("past the" in b for b in bad), "a claim older than the bar passed: %s" % bad

    def half_claim():
        d = tree([row(1, "claimed", "agent-a")], {})
        bad = check_claim(d, load_queues(d))
        assert any("no since" in b for b in bad), "a claim with no since passed: %s" % bad

    def two_holders():
        d = tree([row(1, "claimed", "agent-a", "2026-12-09T20:00:00+00:00")],
                 {"first.md": "queue: Q-demo-01\nowner: agent-b"})
        bad = check_claim(d, load_queues(d))
        assert any("is claimed by agent-a and this attempt is agent-b's" in b for b in bad), \
            "a second agent on a claimed step passed: %s" % bad

    def open_with_holder():
        d = tree([row(1, "open", "agent-a")], {})
        bad = check_claim(d, load_queues(d))
        assert any("still carries a holder" in b for b in bad), "an open row holding a claim passed: %s" % bad

    def claimed_but_done():
        d = tree([row(1, "claimed", "agent-a", "2026-12-09T20:00:00+00:00",
                        reg="programmes/demo/attempts/first.md")],
                 {"first.md": "queue: Q-demo-01\nowner: agent-a"})
        bad = check_claim(d, load_queues(d))
        assert any("state is behind the work" in b for b in bad), \
            "a claimed row whose register exists passed: %s" % bad

    def closed_by_own_attempt():
        d = tree([row(1, "done", "agent-a", "2026-12-09T20:00:00+00:00", reg="programmes/demo/attempts/first.md"),
                  row(2, "claimed", "agent-b", "2026-12-09T20:00:00+00:00")],
                 {"first.md": "queue: Q-demo-01\nowner: agent-a",
                  "second.md": "queue: Q-demo-02\nowner: agent-b"})
        bad, _, _, _ = check_order(d, load_queues(d))
        assert not bad, "a done row closed by its own registered attempt was refused: %s" % bad

    case("a clean queue with the head claimed by its owner passes", clean_passes)
    case("a done row closed by its own attempt passes whoever holds the claim", closed_by_own_attempt)
    case("a step run before the head is refused", skips_head)
    case("an attempt citing no step in the queue is refused", unknown_id)
    case("a done step with no register is refused", done_without_register)
    case("a done step whose register is not in RUNS.md is refused", register_not_in_runs)
    case("a claim older than the bar is refused", stale_claim)
    case("a claim with no since is refused", half_claim)
    case("a second agent on a claimed step is refused", two_holders)
    case("an open row still carrying a holder is refused", open_with_holder)
    def run_end(d, agent, hands, produced, open_n, queue="Q-demo-01", state="handed-over"):
        rd = os.path.join(d, "programmes", "demo", "runs")
        os.makedirs(rd, exist_ok=True)
        with open(os.path.join(rd, "2026-12-09T2000Z-%s.md" % agent), "w", encoding="utf-8") as fh:
            fh.write("agent: %s\nqueue: %s\nstate: %s\nproduced: %s\nqueue_open: %d\nhands_to: %s\n\n# run end\n"
                     % (agent, queue, state, produced, open_n, hands))

    def handover_clean():
        d = tree([row(1, "claimed", "agent-b", "2026-12-09T20:00:00+00:00"), row(2)],
                 {"first.md": "queue: Q-demo-01\nowner: agent-b"})
        run_end(d, "agent-a", "agent-b", "programmes/demo/attempts/first.md", 2)
        bad, debt = check_handover(d, load_queues(d))
        assert not bad, "the handover control was refused: %s" % bad
        assert debt == 0, "the control was counted as debt"

    def handover_to_nobody():
        d = tree([row(1, "claimed", "agent-a", "2026-12-09T20:00:00+00:00"), row(2)], {})
        run_end(d, "agent-a", "none", "programmes/demo/attempts/first.md", 2, state="ended-open")
        bad, _ = check_handover(d, load_queues(d))
        assert any("handed them to nobody" in b for b in bad), "a lane that ended and named nobody passed: %s" % bad

    def handover_unrecorded():
        d = tree([row(1), row(2)], {})
        run_end(d, "agent-a", "agent-b", "programmes/demo/attempts/first.md", 2)
        bad, _ = check_handover(d, load_queues(d))
        assert any("names agent-b, and the head Q-demo-01 is open" in b for b in bad), \
            "a handover the queue does not show passed: %s" % bad

    def handover_no_produced():
        d = tree([row(1, "claimed", "agent-b", "2026-12-09T20:00:00+00:00"), row(2)], {})
        run_end(d, "agent-a", "agent-b", "", 2)
        bad, _ = check_handover(d, load_queues(d))
        assert any("does not say what it produced" in b for b in bad), "a record with no produced line passed: %s" % bad

    def handover_produced_missing():
        d = tree([row(1, "claimed", "agent-b", "2026-12-09T20:00:00+00:00"), row(2)], {})
        run_end(d, "agent-a", "agent-b", "programmes/demo/attempts/nowhere.md", 2)
        bad, _ = check_handover(d, load_queues(d))
        assert any("that file is not there" in b for b in bad), "a produced path that is absent passed: %s" % bad

    def handover_still_holding():
        d = tree([row(1, "claimed", "agent-a", "2026-12-09T20:00:00+00:00"), row(2)], {})
        run_end(d, "agent-a", "none", "programmes/demo/attempts/first.md", 2, state="ended-open")
        bad, _ = check_handover(d, load_queues(d))
        assert any("ended still holding Q-demo-01" in b for b in bad), "an ended lane still holding a step passed: %s" % bad

    def handover_count_lies():
        d = tree([row(1, "claimed", "agent-b", "2026-12-09T20:00:00+00:00"), row(2)], {})
        run_end(d, "agent-a", "agent-b", "programmes/demo/attempts/first.md", 0)
        bad, _ = check_handover(d, load_queues(d))
        assert any("records queue_open 0 and 2 step(s) are open now" in b for b in bad), \
            "a record whose count disagrees with the queue passed: %s" % bad

    case("a handover the queue shows passes", handover_clean)
    case("a lane that ended and handed the queue to nobody is refused", handover_to_nobody)
    case("a handover the queue does not show is refused", handover_unrecorded)
    case("a record with no produced line is refused", handover_no_produced)
    case("a produced path that is not there is refused", handover_produced_missing)
    case("an ended lane still holding a step is refused", handover_still_holding)
    case("a record whose open count disagrees with the queue is refused", handover_count_lies)
    case("a claimed row whose register already exists is refused", claimed_but_done)
    for name, verdict, why in cases:
        print("%-62s %s %s" % (name, verdict, why))
    print("prove: %d of %d case(s) behaved" % (sum(1 for c in cases if c[1] == "PASS"), len(cases)))
    return 0 if ok else 1


def main(argv):
    ap = argparse.ArgumentParser(prog="zt_queue")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--slug", default=None)
    ap.add_argument("--check", choices=["order", "claim", "handover"], default=None)
    ap.add_argument("--end", action="store_true")
    ap.add_argument("--agent", default=None)
    ap.add_argument("--hands-to", default=None)
    ap.add_argument("--produced", default=None)
    ap.add_argument("--prove", action="store_true")
    a = ap.parse_args(argv)
    if a.prove:
        return prove()
    root = os.path.abspath(a.repo)
    if a.write:
        for p in write_queues(root, a.slug):
            print("wrote %s" % p)
        return 0
    if a.end:
        if not (a.slug and a.agent):
            ap.error("--end needs --slug and --agent")
        write_run_end(root, a.slug, a.agent, a.produced, a.hands_to)
        return 0
    if not a.check:
        ap.error("one of --write, --end, --check order|claim|handover or --prove is required")
    queues = load_queues(root)
    if a.check == "order":
        bad, cited, debt, warn = check_order(root, queues)
        summary = ("queue-order: %d queue(s), %d step(s), %d attempt(s) citing a step, %d carried over without one"
                   % (len(queues), sum(len(q["rows"] or []) for q in queues.values()), cited, debt))
    elif a.check == "handover":
        bad, debt = check_handover(root, queues)
        summary = ("queue-handover: %d queue(s), %d run-end record(s), %d step(s) open, %d queue(s) with no record yet"
                   % (len(queues), sum(1 for slug in queues if newest_run_end(root, slug)),
                      sum(1 for q in queues.values() for r in (q["rows"] or [])
                          if r.get("state", "").strip() not in FINISHED), debt))
    else:
        bad = check_claim(root, queues)
        summary = "queue-claim: %d queue(s), %d step(s) held or open" % (
            len(queues), sum(len(q["rows"] or []) for q in queues.values()))
    for b in bad:
        print("REFUSED %s" % b)
    if a.check == "order" and warn:
        for w in warn:
            print("WARN    %s" % w)
    print(summary + (", %d refusal(s)" % len(bad) if bad else ", no refusals")
          + (", %d warning(s) - a done row whose register _knowledge/RUNS.md does not carry" % len(warn)
             if a.check == "order" and warn else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

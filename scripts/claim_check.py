#!/usr/bin/env python3
"""Claims carry their own check, and the verdict is computed when the page is read.

A claim is a row in CLAIMS.md: `id | cadence_hours | command`. Nothing in this file records the word "verified".
The only thing written is an append-only log of what a check returned, when, and with what first line of output, so a
claim cannot lie about itself.

The rule, as the owner put it on 2026-12-09: a claim carries the command and the timestamp of the read that
established it, a scheduled job re-runs it, and the scheduler's own last run is a claim under the same rule. A missing
command, a silent zero-exit command, or a stamp older than its interval makes the claim unverified.

So `verified` needs all five of these, and anything else is `unverified` with the reason named:
  1. a command on the row,
  2. a recorded run of that command - the record's own `cmd` compared with the row's, so a row that has changed its
     check is unverified until that check has run,
  3. exit 0,
  4. output - a command that prints nothing and exits 0 has established nothing, and is the shape a broken check
     takes when it stops being able to see what it was asked about,
  5. a stamp inside the claim's own cadence.

  record           run every claim's command and append the result to the log
  render           print each claim's state, computed now from the log, and exit 1 when any claim is not verified.
                   That is the same verdict `check` gives, and it is deliberate: harness.yml step gate_25 runs render,
                   records render_exit, and the last step fails the job on it, so this exit status is the run's claims
                   red. Until 2026-12-13 this line read "print each claim's state" and gave the exit-1 rule to check
                   alone, which is an invitation to "fix" render to exit 0 and quietly remove the red the harness
                   reads - staleness would then be invisible instead of the default it is meant to be.
  check            the same table and the same verdict, named for the question it answers
  scheduler-stamp  the scheduler's own last run, judged as a claim: exit 1 when the newest record that is not this
                   claim's own is older than --max-age-hours
  --selftest       prove every state without touching the repo

The scheduler claim is the one row that would otherwise always pass: it re-runs the log it is judged by. So its check
reads the log and ignores rows whose id is `claim-scheduler`, which makes it the last run of everything else.
"""
import argparse
import datetime as dt
import json
import os
import subprocess
import sys

LOG = os.path.join("_shared", "CHECKS.jsonl")
CLAIMS = "CLAIMS.md"
SCHEDULER_ID = "claim-scheduler"


def now():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def parse_ts(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def claims(path):
    out = []
    with open(path, encoding="utf-8") as fh:
        for ln in fh:
            ln = ln.strip()
            if not ln or ln.startswith("#") or ln.startswith("<!--"):
                continue
            parts = [p.strip() for p in ln.split("|", 2)]  # the command may itself pipe
            if len(parts) < 2 or not parts[1].replace(".", "", 1).isdigit():
                # a header row or prose: rows are the only lines with a number in the second cell
                continue
            out.append({"id": parts[0], "cadence": float(parts[1]),
                        "cmd": parts[2] if len(parts) > 2 else ""})
    return out


def last_records(log_path):
    last = {}
    if not os.path.exists(log_path):
        return last
    with open(log_path, encoding="utf-8") as fh:
        for ln in fh:
            ln = ln.strip()
            if not ln:
                continue
            try:
                rec = json.loads(ln)
            except json.JSONDecodeError:
                continue
            last[rec["id"]] = rec
    return last


def state(claim, rec, at):
    """(state, age_hours, why). Verified needs the command, a run, exit 0, output, and a stamp inside the cadence."""
    if not claim["cmd"].strip():
        return "unverified", None, "no command on the row"
    if rec is None:
        return "unverified", None, "never run"
    age = (at - parse_ts(rec["ts"])).total_seconds() / 3600.0
    if (rec.get("cmd") or "").strip() != claim["cmd"].strip():
        return "unverified", age, "the command changed since the last run"
    if rec.get("exit") != 0:
        return "unverified", age, "last exit %s" % rec.get("exit")
    if not (rec.get("first") or "").strip():
        return "unverified", age, "the command exited 0 and printed nothing"
    if age > claim["cadence"]:
        return "unverified", age, "stamp %.1fh old, cadence %gh" % (age, claim["cadence"])
    return "verified", age, "exit 0 with output, %.1fh old" % age


def record(repo, claims_path, log_path, at=None):
    at = at or now()
    rows = []
    with open(log_path, "a", encoding="utf-8") as log:
        for c in claims(claims_path):
            if not c["cmd"].strip():
                continue  # nothing to run: the row is already unverified, and a record would hide that
            p = subprocess.run(c["cmd"], shell=True, cwd=repo, capture_output=True, text=True)
            first = (p.stdout.strip().splitlines() or p.stderr.strip().splitlines() or [""])[0]
            rec = {"id": c["id"], "ts": at.isoformat().replace("+00:00", "Z"),
                   "exit": p.returncode, "first": first[:200], "cmd": c["cmd"]}
            log.write(json.dumps(rec) + "\n")
            log.flush()  # the scheduler claim reads this log inside the same run
            rows.append(rec)
    return rows


def scheduler_stamp(log_path, max_age_hours, at=None):
    """The scheduler's own last run as a claim: the newest record that is not this claim's own row."""
    at = at or now()
    last = last_records(log_path)
    others = [(rec["ts"], rid) for rid, rec in last.items() if rid != SCHEDULER_ID]
    if not others:
        print("scheduler-stamp: no run of any claim is recorded in %s" % log_path)
        return 1
    ts, rid = max(others, key=lambda t: parse_ts(t[0]))
    age = (at - parse_ts(ts)).total_seconds() / 3600.0
    if age > max_age_hours:
        print("scheduler-stamp: the newest run is %s at %s, %.1fh old, over the %gh the schedule promises"
              % (rid, ts, age, max_age_hours))
        return 1
    print("scheduler-stamp: the newest run is %s at %s, %.1fh old, inside the %gh the schedule promises"
          % (rid, ts, age, max_age_hours))
    return 0


def render(repo, claims_path, log_path, at=None):
    at = at or now()
    last = last_records(log_path)
    out = ["| claim | state | age | last exit | why | check |", "| --- | --- | --- | --- | --- | --- |"]
    bad = 0
    for c in claims(claims_path):
        st, age, why = state(c, last.get(c["id"]), at)
        if st != "verified":
            bad += 1
        age_s = "-" if age is None else "%.1fh" % age
        ex = "-" if last.get(c["id"]) is None else str(last[c["id"]].get("exit"))
        out.append("| %s | %s | %s | %s | %s | `%s` |" % (c["id"], st, age_s, ex, why, c["cmd"] or "(none)"))
    return "\n".join(out), bad


def selftest():
    import tempfile
    ok = True
    with tempfile.TemporaryDirectory(prefix="claim-selftest-") as tmp:
        cp = os.path.join(tmp, CLAIMS)
        lp = os.path.join(tmp, LOG)
        os.makedirs(os.path.dirname(lp), exist_ok=True)

        def write(cmd, cadence="24"):
            open(cp, "w", encoding="utf-8").write("c1 | %s | %s\n" % (cadence, cmd))

        def expect(want, why_wanted=None, at=None):
            nonlocal ok
            row = claims(cp)[0] if claims(cp) else {"id": "c1", "cadence": 24.0, "cmd": ""}
            st, _, why = state(row, last_records(lp).get("c1"), at or now())
            good = st == want and (why_wanted is None or why_wanted in why)
            ok = ok and good
            print("%s %-11s %s" % ("PASS" if good else "FAIL", want, why))

        write("echo ok")
        expect("unverified", "never run")
        record(tmp, cp, lp)
        expect("verified", "exit 0 with output")

        # a silent zero-exit command has established nothing
        write("true >/dev/null")
        record(tmp, cp, lp)
        expect("unverified", "printed nothing")

        # a row with no command at all
        write("")
        expect("unverified", "no command")

        # a command that refuses
        write("false")
        record(tmp, cp, lp)
        expect("unverified", "last exit 1")

        # a stamp older than the interval
        write("echo ok", cadence="1")
        record(tmp, cp, lp, at=now() - dt.timedelta(hours=3))
        expect("unverified", "stamp")

        # the scheduler's own last run is a claim under the same rule
        sched = os.path.join(tmp, "sched.log")
        open(sched, "w", encoding="utf-8").write(json.dumps(
            {"id": SCHEDULER_ID, "ts": now().isoformat().replace("+00:00", "Z"), "exit": 0, "first": "x"}) + "\n")
        first = scheduler_stamp(sched, 2)
        ok = ok and first == 1
        print("%s %-11s %s" % ("PASS" if first == 1 else "FAIL", "scheduler",
                               "no other run recorded is unverified"))
        open(sched, "a", encoding="utf-8").write(json.dumps(
            {"id": "other", "ts": (now() - dt.timedelta(hours=3)).isoformat().replace("+00:00", "Z"),
             "exit": 0, "first": "x"}) + "\n")
        second = scheduler_stamp(sched, 2)
        ok = ok and second == 1
        print("%s %-11s %s" % ("PASS" if second == 1 else "FAIL", "scheduler",
                               "a run three hours old is unverified against a two hour promise"))
        open(sched, "a", encoding="utf-8").write(json.dumps(
            {"id": "other", "ts": now().isoformat().replace("+00:00", "Z"), "exit": 0, "first": "x"}) + "\n")
        third = scheduler_stamp(sched, 2)
        ok = ok and third == 0
        print("%s %-11s %s" % ("PASS" if third == 0 else "FAIL", "scheduler",
                               "a run inside the promise is verified"))
    print("claim_check selftest: " + ("every state holds" if ok else "FAILED"))
    return 0 if ok else 1


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("verb", nargs="?", choices=["record", "render", "check", "scheduler-stamp"])
    ap.add_argument("--repo", default=".")
    ap.add_argument("--claims", default=None)
    ap.add_argument("--log", default=None)
    ap.add_argument("--max-age-hours", type=float, default=2.0)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    claims_path = a.claims or os.path.join(a.repo, CLAIMS)
    log_path = a.log or os.path.join(a.repo, LOG)
    if a.verb == "record":
        os.makedirs(os.path.dirname(log_path), exist_ok=True)
        for rec in record(a.repo, claims_path, log_path):
            print("recorded %s exit=%s %s" % (rec["id"], rec["exit"], rec["first"][:80]))
        return 0
    if a.verb in ("render", "check"):
        text, bad = render(a.repo, claims_path, log_path)
        print(text)
        return 0 if bad == 0 else 1
    if a.verb == "scheduler-stamp":
        return scheduler_stamp(log_path, a.max_age_hours)
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

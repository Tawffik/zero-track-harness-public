#!/usr/bin/env python3
"""
ZT proof gate, phase two.

A finding is proven by two runs that differ in exactly one variable: a control
run where the behaviour must be absent, and a test run where it must be present.
This gate runs both, records what happened, and computes the verdict. No model
decides whether a finding is real.

Two things the record now insists on, because a proof without them proved only
that stdout can differ:

  * `class` must be one of the estate's own class keys (`CLASS_KEYS`). An unknown
    class is refused, not folded into `unclassified` somewhere downstream.
  * `asset` must be named, and the test arm must actually open a connection to it.
    The arms run behind a recording proxy (`zt_trace`), and a proof whose runs
    never reached the declared asset is refused. A lab fixture declares
    `"lab_fixture": true` and a loopback or private address.

The candidate folder carries PROOF-MANIFEST.json:

  {
    "candidate": "wc-vendors-mvdp-unauth-order-write",
    "asset": "wc-vendors",
    "class": "authz",
    "variable": "the session cookie",
    "observable": "ACME_ORDER_42",
    "control": ["python3", "poc.py", "--anonymous"],
    "test":    ["python3", "poc.py", "--with-cookie"],
    "timeout_s": 60
  }

Usage:
  python3 zt_prove.py run --candidate <folder> [--out PROOF.json]
  python3 zt_prove.py check --candidate <folder>     # manifest and one-variable rule only

Exit codes: 0 proven, 2 not-proven, 3 inconclusive, 4 refused, 5 error.

A verdict of proven means the observable was printed, not that the arm ran to completion. When
`verdict_detail` reads proven-with-a-failed-step, `failed_steps` is required reading, not an optional
extra: it names the step that failed and its exit code, and it is why the proof is narrower than a
green run. `proven` is the verdict; `proven-clean` is the citation (rule 64).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zt_trace as T                                            # noqa: E402
import zt_harness as H                                          # noqa: E402

MANIFEST = "PROOF-MANIFEST.json"
PROOF = "PROOF.json"
REQUIRED = ("candidate", "asset", "class", "variable", "observable", "control", "test")
LOOPBACK = ("127.", "localhost", "::1", "10.", "192.168.", "172.16.", "172.17.", "172.18.", "172.19.",
            "172.2", "172.30.", "172.31.")


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()


def one_variable(control, test):
    """The two command lines must differ in exactly one variable. Anything else and
    the runs are not comparable, so the gate refuses - and says what it saw, so the
    refusal cannot be worked around by editing until it passes."""
    from collections import Counter
    c_only = list((Counter(control) - Counter(test)).elements())
    t_only = list((Counter(test) - Counter(control)).elements())
    if not c_only and not t_only:
        return False, "the two commands are identical: there is no variable under test", {}

    def name_flag(tokens, full):
        out = []
        for t in tokens:
            if t.startswith("-"):
                out.append(f"the flag {t}")
            else:
                i = full.index(t)
                if i > 0 and full[i - 1].startswith("-"):
                    out.append(f"the value of {full[i - 1]} ({t})")
                else:
                    out.append(f"the argument {t!r}")
        return out

    detail = {"control_only": c_only, "test_only": t_only}
    if len(c_only) == 1 and len(t_only) == 1:
        detail["variable"] = f"{name_flag(c_only, control)[0]} -> {name_flag(t_only, test)[0]}"
        return True, f"one variable differs: {detail['variable']}", detail

    parts = []
    if c_only:
        parts.append("control has " + ", ".join(name_flag(c_only, control)))
    if t_only:
        parts.append("test has " + ", ".join(name_flag(t_only, test)))
    detail["variable"] = None
    return False, (f"{len(c_only) + len(t_only)} arguments differ, not one: " + "; ".join(parts) +
                   ". Make the two runs differ in exactly one argument and declare it as `variable`."), detail


def norm(text):
    """Whitespace-insensitive comparison: one space must not decide a verdict."""
    return T.norm(text)


def network_guard():
    """Best effort: run under a network namespace when the host allows it."""
    exe = shutil.which("unshare")
    if exe:
        probe = subprocess.run([exe, "-n", "true"], capture_output=True)
        if probe.returncode == 0:
            return [exe, "-n"], True
    return [], False


def verdict_detail(verdict, runs):
    """(detail, failed steps) - what a citation of this verdict is entitled to say.

    "proven" asserts one thing: the observable was absent in the control run and printed by the test
    run. It does not assert that the arm ran to completion. A real arm can print its observable and
    then fail a later step - a POST that times out after the response was written, for instance - and
    that is still proven by this gate's rule. The detail makes the difference visible instead of
    leaving a reader to open stderr: proven-clean when every step of both runs exited zero,
    proven-with-a-failed-step when the observable was printed and a step then failed, with the
    failing step named.
    """
    failed = [{"run": name, "exit_code": run.get("exit_code"), "command": run.get("command")}
              for name, run in runs.items()
              if run.get("exit_code") not in (0, None)]
    if verdict == "proven":
        return ("proven-with-a-failed-step" if failed else "proven-clean"), failed
    return verdict, failed


def run_one(cmd, cwd, timeout_s, prefix, extra_env=None):
    env = {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
        "HOME": cwd,
        "TMPDIR": cwd,
        "LANG": "C.UTF-8",
        "PYTHONHASHSEED": "0",
        "ZT_PROOF": "1",
    }
    if extra_env:
        env.update(extra_env)
    started = time.time()
    try:
        p = subprocess.run(prefix + cmd, cwd=cwd, env=env, capture_output=True,
                           text=True, timeout=timeout_s)
        out, err, code, timed_out = p.stdout, p.stderr, p.returncode, False
    except subprocess.TimeoutExpired as e:
        out, err = (e.stdout or ""), (e.stderr or "")
        if isinstance(out, bytes):
            out = out.decode("utf-8", "replace")
        if isinstance(err, bytes):
            err = err.decode("utf-8", "replace")
        code, timed_out = None, True
    except FileNotFoundError as e:
        out, err, code, timed_out = "", str(e), None, False
    return {
        "command": cmd,
        "exit_code": code,
        "timed_out": timed_out,
        "stdout_sha256": sha(out),
        "stderr_sha256": sha(err),
        "stdout_tail": out[-1200:],
        "stderr_tail": err[-600:],
        "seconds": round(time.time() - started, 3),
        "_stdout": out,
    }


def check(candidate: str):
    path = os.path.join(candidate, MANIFEST)
    if not os.path.isfile(path):
        return None, f"no {MANIFEST} in {candidate}"
    try:
        m = json.load(open(path, encoding="utf-8"))
    except Exception as e:                                    # noqa: BLE001
        return None, f"{MANIFEST} is not valid JSON: {e}"
    missing = [k for k in REQUIRED if k not in m]
    if missing:
        return None, f"{MANIFEST} is missing {', '.join(missing)}"
    for k in ("control", "test"):
        if not isinstance(m[k], list) or not m[k]:
            return None, f"{k} must be a non-empty argument list"

    klass = str(m["class"]).strip().lower()
    if klass not in H.CLASS_KEYS:
        return None, (f"class {m['class']!r} is not one of the estate's class keys "
                      f"({', '.join(H.CLASS_KEYS)}): name the class in the vocabulary the ledger uses, "
                      f"or the finding lands in the grid as `unclassified` and nobody can see it")

    asset = str(m["asset"]).strip()
    host = T.asset_host(asset)
    if not host or any(c.isspace() for c in asset):
        return None, f"asset {m['asset']!r} does not name a host: give `host`, `host:port` or a URL"
    is_local = any(host.startswith(pfx) or host == pfx.rstrip(".") for pfx in LOOPBACK)
    if is_local and not m.get("lab_fixture"):
        return None, (f"asset {asset!r} is a loopback or private address: declare `\"lab_fixture\": true` so the "
                      f"record never reads a lab run as a live proof of a real target")
    if m.get("lab_fixture"):
        if not any(host.startswith(pfx) or host == pfx.rstrip(".") for pfx in LOOPBACK):
            return None, (f"asset {asset!r} is declared a lab fixture but is not a loopback or private address: "
                          f"a fixture flag is for 127.0.0.1, localhost, ::1 or an RFC1918 address, not for a "
                          f"live target")
    ok, why, detail = one_variable(m["control"], m["test"])
    m["_one_variable"] = {"ok": ok, "why": why, **detail}
    return m, None if ok else f"refused: {why}"


def _write(out_path, rec):
    """Always leave the last run's verdict on disk. A refusal that left the previous
    run's `proven` file in place would let a stale proof outlive the manifest that
    can no longer produce it."""
    if not out_path:
        return
    try:
        with open(out_path, "w", encoding="utf-8") as fh:
            json.dump(rec, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
    except OSError:
        pass


def prove(candidate: str, out_path: str | None = None):
    m, err = check(candidate)
    if m is None:
        rec = {"gate": "zt-proof/1", "candidate": os.path.basename(candidate.rstrip("/")),
               "verdict": "refused", "reason": err,
               "proven_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
        _write(out_path, rec)
        return 4, rec
    if err:
        rec = {"gate": "zt-proof/1", "candidate": m.get("candidate", ""), "verdict": "refused", "reason": err,
               "manifest": {k: m.get(k) for k in REQUIRED},
               "proven_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
        _write(out_path, rec)
        return 4, rec

    dupe = os.path.join(candidate, "DUPECHECK.md")
    if not os.path.isfile(dupe):
        rec = {"gate": "zt-proof/1", "candidate": m.get("candidate", ""), "verdict": "refused",
               "reason": "no DUPECHECK.md: a candidate is not a candidate until the duplicate gate has run",
               "proven_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
        _write(out_path, rec)
        return 4, rec

    prefix, enforced = network_guard()
    timeout_s = int(m.get("timeout_s", 60))
    proxy = T.RecordingProxy().start()
    proxy_env = {"http_proxy": proxy.url, "https_proxy": proxy.url, "HTTP_PROXY": proxy.url,
                 "HTTPS_PROXY": proxy.url, "ZT_PROOF_ASSET": str(m["asset"])}
    work = tempfile.mkdtemp(prefix="zt-proof-")
    try:
        for name in os.listdir(candidate):
            src = os.path.join(candidate, name)
            if name in (PROOF, MANIFEST):
                continue
            dst = os.path.join(work, name)
            if os.path.isdir(src):
                shutil.copytree(src, dst)
            else:
                shutil.copy2(src, dst)
        control = run_one(m["control"], work, timeout_s, prefix, proxy_env)
        hosts_control = proxy.seen()
        test = run_one(m["test"], work, timeout_s, prefix, proxy_env)
        hosts_test = proxy.seen()
    finally:
        proxy.stop()
        shutil.rmtree(work, ignore_errors=True)

    obs = m["observable"]
    in_control = norm(obs) in norm(control["_stdout"])
    in_test = norm(obs) in norm(test["_stdout"])
    if control["timed_out"] or test["timed_out"] or control["exit_code"] is None or test["exit_code"] is None:
        verdict, why = "error", "a run did not complete"
    elif not in_control and in_test:
        verdict, why = "proven", "the observable is absent in the control run and present in the test run"
    elif in_control and in_test:
        verdict, why = "not-proven", "the observable is present in both runs: a pre-existing condition, not a finding"
    elif not in_control and not in_test:
        verdict, why = "inconclusive", "the observable is absent from both runs"
    else:
        verdict, why = "error", "the observable appears only in the control run"

    asset = str(m["asset"])
    host = T.asset_host(asset)
    port = T.asset_port(asset)
    reached = [h for h in hosts_test if h == host]
    if port:
        reached = [h for h in hosts_test if h == host and any(
            p == port for hh, p in proxy.hosts if hh == host)]
    asset_reached = bool(reached)
    if verdict == "proven" and not asset_reached:
        verdict = "refused"
        why = (f"the test arm opened no connection to the declared asset {asset!r}: the hosts it did reach "
               f"were {hosts_test or 'none'}. A difference that was not produced by the asset is not a proof "
               f"of anything about it. (A PoC that ignores http_proxy/https_proxy is refused here rather than "
               f"waved through: if it cannot show where it went, it has not shown it went to the target.)")

    detail, failed = verdict_detail(verdict, {"control": control, "test": test})
    record = {
        "gate": "zt-proof/1",
        "candidate": m["candidate"],
        "asset": asset,
        "asset_host": host,
        "class": m.get("class", ""),
        "lab_fixture": bool(m.get("lab_fixture")),
        "asset_reached": asset_reached,
        "hosts_contacted": {"control": hosts_control, "test": hosts_test},
        "variable": m["variable"],
        "observable": obs,
        "one_variable": m["_one_variable"],
        "network_enforced": enforced,
        "isolation": {
            "network": "enforced" if enforced else "not-enforced",
            "why": ("the runs executed in their own network namespace"
                    if enforced else
                    "no network namespace was available on this host (no unshare), so both runs shared the "
                    "host network; a divergence produced by something outside the target is not excluded"),
        },
        "limitations": ([] if enforced else [
            "the two runs were not isolated from the network: an answer served by a cache, a proxy or the "
            "host's own resolver is not excluded by this record",
        ]),
        "citation_rule": ("a report citing this file carries the `limitations` list verbatim; a proof that "
                          "does not state what it could not enforce is read as stronger than it is. "
                          "`proven` means the observable was printed, not that the arm ran to completion: "
                          "cite `verdict_detail` before saying a run was green"),
        "verdict": verdict,
        "verdict_detail": detail,
        "failed_steps": failed,
        "why": why,
        "runs": {k: {kk: vv for kk, vv in v.items() if not kk.startswith("_")}
                 for k, v in (("control", control), ("test", test))},
        "proven_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            json.dump(record, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
    code = {"proven": 0, "not-proven": 2, "inconclusive": 3, "refused": 4, "error": 5}[verdict]
    return code, record


def main(argv):
    ap = argparse.ArgumentParser(prog="zt_prove")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run the two passes and write PROOF.json")
    r.add_argument("--candidate", required=True)
    r.add_argument("--out", default=None)
    c = sub.add_parser("check", help="validate the manifest and the one-variable rule only")
    c.add_argument("--candidate", required=True)
    a = ap.parse_args(argv)

    if a.cmd == "check":
        m, err = check(a.candidate)
        print(json.dumps({"ok": m is not None and err is None, "reason": err,
                          "one_variable": (m or {}).get("_one_variable")}, indent=2))
        return 0 if (m is not None and err is None) else 4

    code, rec = prove(a.candidate, a.out or os.path.join(a.candidate, PROOF))
    print(json.dumps({k: rec[k] for k in ("verdict", "verdict_detail", "failed_steps", "why", "reason",
                                          "limitations") if k in rec}, indent=2))
    if rec.get("verdict") not in ("proven",):
        print(json.dumps(rec, indent=2)[:2000], file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

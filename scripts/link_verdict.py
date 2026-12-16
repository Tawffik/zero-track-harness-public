#!/usr/bin/env python3
"""Run one check and persist its exact exit verdict and output fingerprints."""
import argparse, datetime, hashlib, json, os, subprocess, sys

def sha(text): return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()
def main(argv):
    ap=argparse.ArgumentParser()
    ap.add_argument("--link", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("command", nargs=argparse.REMAINDER)
    a=ap.parse_args(argv)
    cmd=a.command[1:] if a.command[:1]==["--"] else a.command
    if not cmd:
        print("link-verdict: command required", file=sys.stderr); return 2
    try:
        p=subprocess.run(cmd, capture_output=True, text=True)
        rc, stdout, stderr = p.returncode, p.stdout, p.stderr
    except OSError as exc:
        rc, stdout, stderr = 127, "", f"command could not start: {type(exc).__name__}: {exc}\n"
    sys.stdout.write(stdout); sys.stderr.write(stderr)
    lines=(stdout or stderr).strip().splitlines()
    status="PASS" if rc == 0 else (
        "NOT-MEASURED" if a.link == "dupe" and rc == 2 and "have no report to check" in stdout
        else "FAIL")
    payload={"schema":1,"link":a.link,"command":cmd,"status":status,"exit_code":rc,
             "summary":lines[-1][:300] if lines else "(no output)",
             "stdout_sha256":sha(stdout),"stderr_sha256":sha(stderr),
             "recorded_at":datetime.datetime.now(datetime.timezone.utc).isoformat()}
    os.makedirs(os.path.dirname(a.output) or ".", exist_ok=True)
    with open(a.output,"w",encoding="utf-8") as f: json.dump(payload,f,indent=2); f.write("\n")
    print(f"link-verdict: {a.link} {status} exit={rc} artifact={a.output}")
    return rc
if __name__=="__main__": raise SystemExit(main(sys.argv[1:]))

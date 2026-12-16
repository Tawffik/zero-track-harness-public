#!/usr/bin/env python3
"""Seeded control/refusal tests for each harness link verdict artifact and its wiring."""
import hashlib, json, os, subprocess, sys, tempfile
import link_verdict
HERE=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.dirname(HERE)
WRAPPER=os.path.join(HERE,"link_verdict.py")
LINKS=("queue","hunt","report","dupe")
def wiring():
    data=json.load(open(os.path.join(ROOT,"_shared","harness-links.json"),encoding="utf-8"))
    rows={x["id"]:x for x in data["links"]}
    for name in LINKS:
        row=rows.get(name,{})
        argv=row.get("argv",[])
        want=f"_shared/harness-verdicts/{name}.json"
        if argv[:3] != ["python3","scripts/link_verdict.py","--link"] or name not in argv or want not in argv:
            return False, f"{name} is not wired to its own verdict artifact"
        if row.get("artifacts") != [want]: return False, f"{name} does not declare {want}"
    return True, "all four chain entries declare the matching result file"
def run(link, rc, output="seeded verdict\n"):
    with tempfile.TemporaryDirectory(prefix="link-verdict-") as d:
        out=os.path.join(d,"result.json")
        code=("import sys; sys.stdout.write(%r); sys.exit(%d)"%(output,rc))
        p=subprocess.run([sys.executable,WRAPPER,"--link",link,"--output",out,"--",sys.executable,"-c",code],capture_output=True,text=True)
        try: data=json.load(open(out,encoding="utf-8"))
        except Exception as e: return False, f"missing/invalid artifact: {type(e).__name__}"
        want="PASS" if rc==0 else ("NOT-MEASURED" if link=="dupe" and rc==2 and "have no report to check" in output else "FAIL")
        ok=(p.returncode==rc and data.get("link")==link and data.get("status")==want and data.get("exit_code")==rc
            and data.get("summary")==output.strip().splitlines()[-1]
            and data.get("stdout_sha256")==hashlib.sha256(output.encode()).hexdigest())
        return ok, f"artifact={data.get('status')} exit={data.get('exit_code')}"
def main():
    bad=[]
    ok,detail=wiring(); print(f"{'PASS' if ok else 'FAIL'} wiring: {detail}")
    if not ok: bad.append(("wiring","control"))
    for link in LINKS:
        cases=((0,"control","seeded verdict\n"),(7,"refusal","seeded verdict\n"))
        if link=="dupe": cases+=((2,"not-measured","have no report to check\n"),)
        for rc,label,text in cases:
            ok,detail=run(link,rc,text)
            print(f"{'PASS' if ok else 'FAIL'} {link} {label}: {detail}")
            if not ok: bad.append((link,label))
    total=1+sum(3 if x=="dupe" else 2 for x in LINKS)
    print(f"link-verdict-selftest: {total-len(bad)}/{total} cases pass")
    return bool(bad)
if __name__=="__main__": raise SystemExit(main())

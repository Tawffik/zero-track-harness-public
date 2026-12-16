# recon-lane

One pipeline: **scope gate -> passive -> probe -> crawl -> JS mine -> PATHS with provenance -> wordlist feed**.

    scope_gate.py    fail closed admission; intersection of the programme's scope.md and the machine authority
    recon_run.py     the runner; every target request passes Gate.admit() before a socket opens
    js_bundle_miner.py  endpoints, parameters and GraphQL operation names out of a bundle
    finalise.py      separates answering surface from error-page noise, then diffs against the held set
    recon_gate.py    the check: provenance, lane tools, in-scope hosts, dated run page (5 planted refusals prove it)
    scope/           the scope.md for the run and a copy of BugBountyCI's authoritative_scope.yaml
    out/<slug>/      PATHS.tsv, FUZZ-TARGETS.txt, PARAMS.txt, wordlist/PATHS.txt, recon/<date>-<source>.md, RUN.json

Toolchain: `$HOME/recon/bin` (subfinder 2.17.0, httpx 1.13.0, katana 1.9.0, dnsx 1.3.1, amass 5.1.3, gau 2.2.4,
kiterunner 1.0.2, waybackurls 0.1.0, anew, unfurl), the same pins as `_shared/INSTALL-recon.md`.

Run:

    python3 recon_run.py --slug cloudinary --apex cloudinary.com \
      --scope-md scope/cloudinary-scope.md --authority scope/authoritative_scope.yaml \
      --out out/cloudinary --rate 1 --max-active 140 --max-js 14
    python3 scripts/recon/finalise.py out/cloudinary
    python3 recon_gate.py --slug cloudinary --scope-md scope/cloudinary-scope.md \
      --authority scope/authoritative_scope.yaml --paths out/cloudinary/PATHS.tsv \
      --fuzz out/cloudinary/FUZZ-TARGETS.txt --recon-dir out/cloudinary/recon

# The Action, run exactly as the workflow runs it

Generated 2026-12-06 02:10 EET. Every block is the command and its real output, run from the repo root.

## 1. The guard step: does the gate exist and import

```
$ cd <repo root> && bash -euo pipefail -c "<the guard step from harness.yml>"
### harness

690589542a0cfab9267e4949fd760f29ad72d57887334e28450d079a998a3986  scripts/zt_gate.py
4a2371e570f72cc568210cf5165d5f9c519bc54a7c9e4c14f7ead912ce1523a2  scripts/zt_harness.py
7720b33ceb89a46d6024bb76aff155da6da4eb24151e32bca5b7705394cc7de5  scripts/zt_prove.py
c41ebd86d7b342f0aeec89b5796d34ed10c3e3be206a5361cfa4707db45544e1  scripts/zt_validate.py
step exit=0
```

## 2. The gate, on the repo as it stands

```
$ python3 scripts/zt_gate.py --repo . --write
zt-gate/1 sha256:690589542a0cfab9  repo:/tmp/bt
programme          index state     cells  verdict  coverage
-----------------------------------------------------------------
cloudinary         dead             0/13     quiet  0.0%
mattermost         dead             0/13     quiet  0.0%
vercel             dead             8/247    quiet  3.2%
wordpress-plugins  blocked         12/442    quiet  2.7%

WARNINGS
  - cloudinary: no scope.md
  - cloudinary: the programme's scope page is stale (no read date in the file)
  - cloudinary: the programme's state is stale (no read date in the file)
  - mattermost: no scope.md
  - mattermost: the programme's scope page is stale (no read date in the file)
  - wordpress-plugins: candidate `unlimited-elements-stored-xss` has no DUPECHECK.md

FALSE CLOSURE - the index closes a target the ledger has not covered
  - cloudinary: The index calls this target `dead`. The ledger shows 0 of 13 cells with a verdict (0.0%). The target was closed on the surfaces a lane happened to walk, not on coverage. Quiet was read as exhausted.
  - mattermost: The index calls this target `dead`. The ledger shows 0 of 13 cells with a verdict (0.0%). The target was closed on the surfaces a lane happened to walk, not on coverage. Quiet was read as exhausted.
  - vercel: The index calls this target `dead`. The ledger shows 8 of 247 cells with a verdict (3.2%). The target was closed on the surfaces a lane happened to walk, not on coverage. Quiet was read as exhausted.

Fix one of two things: open the empty cells, or mark them terminal with a reason in STATE.md.
exit=1
```

This is the intended failure. The Action is red today because the index closes three targets the ledger has
not covered, one of them mine (vercel). Fixing the index rows is what turns it green; the gate has no other
opinion about the work.

## 3. The same gate, index corrected (dead -> parked)

```
$ python3 scripts/zt_gate.py --repo . --write
zt-gate/1 sha256:690589542a0cfab9  repo:/tmp/bt2
programme          index state     cells  verdict  coverage
-----------------------------------------------------------------
cloudinary         parked           0/13     quiet  0.0%
mattermost         parked           0/13     quiet  0.0%
vercel             parked           8/247    quiet  3.2%
wordpress-plugins  blocked         12/442    quiet  2.7%

WARNINGS
  - cloudinary: parked at 0.0% coverage - parked is a priority call, not a closure; the row's reason must say so
  - cloudinary: no scope.md
  - cloudinary: the programme's scope page is stale (no read date in the file)
  - cloudinary: the programme's state is stale (no read date in the file)
  - mattermost: parked at 0.0% coverage - parked is a priority call, not a closure; the row's reason must say so
  - mattermost: no scope.md
  - mattermost: the programme's scope page is stale (no read date in the file)
  - vercel: parked at 3.2% coverage - parked is a priority call, not a closure; the row's reason must say so
  - wordpress-plugins: candidate `unlimited-elements-stored-xss` has no DUPECHECK.md

CLEAN - no programme is closed ahead of its coverage.
exit=0
```

## 4. The commit step, run three times

```
run1: outputs unchanged
run2: outputs unchanged
run3: outputs unchanged
```

Three consecutive runs over an unchanged record, nothing to commit. (The first run of this session did
commit once, when the outputs had genuinely changed.) The first version of the compiler stamped the wall clock into
LEDGER.json, so every push would have committed a timestamp; `compiled_at` is now the newest input's mtime,
so an unchanged record produces byte-identical output.

## 5. The guards, failing on purpose

```
$ mv scripts/zt_gate.py /tmp/ && bash -euo pipefail -c "<the guard step>"
::error::scripts/zt_gate.py is missing or empty. Nothing was gated, so this run must not be green.
step exit=1

$ python3 scripts/zt_gate.py --repo /tmp/emptyrepo
::error::found no programme folders with a STATE.md under /tmp/emptyrepo/programmes: the checkout is wrong, not the estate
zt-gate/1 sha256:690589542a0cfab9  repo:/tmp/emptyrepo
exit=3
```

A workflow that cannot find its script fails here, in the first step, before anything is reported. It cannot
report a green run over an empty checkout.

## 6. What this does not prove

- No GitHub Actions run was triggered from here: this box has no route to the repo and no token. The
  commands above are the workflow's commands, run locally in a checkout with the same layout
  (`programmes/`, `scripts/`, `.github/workflows/harness.yml`), which is the part of the Action that can fail.
- The runner's Python is 3.12 and this box is 3.10. The scripts use nothing version-specific, and the
  guard step's import check runs on the runner itself before the gate does.
- The first real run will fail on the three false closures until the index rows are corrected. That is the
  gate working, not the workflow broken.

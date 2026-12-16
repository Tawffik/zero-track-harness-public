# GATES-WITHOUT-A-TOKEN-2026-12-12 - how to check the entry path when the box has no credential

**A register, not a start.** `AGENTS.md` is the entry point; this page is a procedure for a lane that cannot clone.

**What it is.** On 2026-12-12 this lane had to answer whether `scripts/one-entry.py` still holds at head, and the box
had no GitHub token: `git clone` on a private repository asks for a username, `~/.vault` and `ghcred.sh` are absent, and
the GitHub integration exposes no commit action. The check was still done, twice, and it found a red gate. This page is
the method, so the next lane without a token does not rediscover it.

**The rule it protects.** A gate that was proven once and not re-run after the day's commits is a gate nobody can trust.
Not being able to clone is a reason to check by another route, not a reason to skip the check.

## 1. What `scripts/one-entry.py` actually reads

It never reads the tree as a whole. It reads:

- `git ls-files '*.md'` - the list of tracked markdown files, used for the token scan and the count;
- the first 25 lines of fourteen front-door files: `AGENTS.md`, `BOOT.md`, `README.md`, `FINISH-LINES.md`,
  `STATE-NOW.md`, `_shared/READ-FIRST.md`, `_shared/NEXT.md`, `_shared/START-HERE.md`, `_knowledge/CONTRACT.md`,
  `_knowledge/LANES.md`, `_registry.md`, `WORKING-STANDARD.md`, `ESTATE.md`, `OWNER-CONTEXT.md`;
- the first 25 lines of the four documents named by `**Document one: ...**` lines in `_shared/START-HERE.md` -
  `_shared/OWNER-RULES.md`, `_shared/OPERATING-RULES.md`, `_shared/DAILY/<today>.md`, `_shared/LANE-BRIEF.md`;
- the first 30 lines of every tracked markdown file, for the `entry-point: yes` token.

So eighteen files plus the file list are the whole input. Fetch those, and the check runs unchanged.

## 2. The procedure, exactly as it was run

On the tools side, fetch the eighteen files to a directory that keeps their paths:

```
mkdir -p /tmp/head/_shared/DAILY /tmp/head/_knowledge
for p in AGENTS.md BOOT.md README.md FINISH-LINES.md STATE-NOW.md \
         _shared/READ-FIRST.md _shared/NEXT.md _shared/START-HERE.md \
         _knowledge/CONTRACT.md _knowledge/LANES.md _registry.md \
         WORKING-STANDARD.md ESTATE.md OWNER-CONTEXT.md \
         _shared/OWNER-RULES.md _shared/OPERATING-RULES.md \
         _shared/DAILY/<today>.md _shared/LANE-BRIEF.md; do
  tools github get-file-content --owner Tawffik --repo bounty-targets --path "$p" --json \
    | jq -r '.content' > "/tmp/head/$p"
done
tools github get-file-content --owner Tawffik --repo bounty-targets --path scripts/one-entry.py --json \
  | jq -r '.content' > /tmp/head/one-entry.py
```

Copy them into the workspace box (`tools workspace put --path` takes a comma-separated list), then run it as a git
repository, because the script refuses to run outside one:

```
cd /tmp/head && git init -q . && git add -A && git commit -qm head
python3 one-entry.py --repo /tmp/head ; echo "exit=$?"
```

That is the real script, unmodified, on the real content at head. What it is not is the real tree: `git ls-files` sees
eighteen markdown files instead of the two thousand nine hundred the repository holds, so the "tracked markdown
scanned" count is wrong and the token scan does not see files outside the eighteen. Say that when reporting, every
time.

## 3. What the run proves, and what it does not

It proves the three things the gate is for: the four Document lines are parsed and their targets checked; a missing
target is refused; a target that does not name `AGENTS.md` in its first 25 lines is refused. It also proves the token
is carried once, among the files it could see, and that no front-door file calls itself the start.

It does not prove anything about a file outside the eighteen, and it cannot see a second `entry-point: yes` planted in a
document the eighteen do not include.

## 4. The fixture set, for when the script changes

The gate's own behaviour is worth re-proving whenever `scripts/one-entry.py` changes - it did change on 2026-12-12, from
8,255 to 8,640 bytes, when the token check moved from "the string appears in the first thirty lines" to "a bare line
`^entry-point:\s*yes\s*$`", so that a document quoting the token no longer counts as claiming it.

Six trees, each a `git init` plus a commit, each a one-line change from the clean one:

| Tree | Change from clean | Observed |
| --- | --- | --- |
| clean | none | `CLEAN one entry point (AGENTS.md, ...)`, exit 0 |
| missing target | delete `_shared/DAILY/<today>.md` | `FAIL`, "is in the read order and is not in the tree", exit 1 |
| not naming the entry point | put `AGENTS.md` on line 27 of `_shared/LANE-BRIEF.md` | `FAIL`, "does not name AGENTS.md in its first 25 lines", exit 1 |
| second token | a file with a bare `entry-point: yes` | `FAIL`, "2 file(s) carry `entry-point: yes`", exit 1 |
| self-claim | `BOOT.md` opening "Read this file first" | `FAIL`, "the only file calling itself the start is BOOT.md:3", exit 1 |
| quoting the token | a file that says "one file carries `entry-point: yes`" | `CLEAN`, exit 0 - the behaviour the 8,640-byte change added |

A clean tree needs: `AGENTS.md` with a bare `entry-point: yes` line; `_shared/START-HERE.md` whose first 25 lines name
`AGENTS.md` and carry the four `**Document one: ...**` lines; and four targets that exist and each name `AGENTS.md` in
their first 25 lines. Absent front-door files are notes, not failures - a tree with only `AGENTS.md` still exits 0.

## 5. What this procedure found

At 11:48 on 2026-12-12, run against head: `FAIL 1 defect(s) - _shared/LANE-BRIEF.md is in the read order and does not
name AGENTS.md in its first 25 lines`. The file contained the string `AGENTS` zero times, at any line, and
`scripts/gate-loop.py:288` runs one-entry as a blocking gate, so the loop was red at head. The fix landed inside the
hour - `_shared/LANE-BRIEF.md` now opens at line 7 with "**The entry point is `AGENTS.md` at the repo root.**" - and the
12:04 re-run was `CLEAN`, exit 0.

A lane with a token would have found this by running the loop. A lane without one found it in twenty minutes, which is
the point of writing this down.

## 6. What would make this page unnecessary

The workspace box carrying the credential helper `agent-reference/README.md` describes
(`/home/sandbox/ghcred.sh`, reading the token from `/home/sandbox/.vault/...`). When a box has it, clone and run the
loop and ignore this page. Until then, this page is the difference between a check and a guess.

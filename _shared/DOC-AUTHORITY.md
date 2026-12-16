# The authority manifest

**What this file is.** One row per topic family, naming the file that is the authority and the versions that are
superseded, so a lane that finds a second copy knows to stop rather than pick one. It exists because five lifecycle
drafts were written inside 33 minutes on 2026-12-10 and three attack methods inside one minute, none marked as the one
to use, and a lane that finds a pile picks at random or writes a sixth.

**How a decision is made here.** By content, not by timestamp and not by size. The method is written under each family:
every version was read, the candidate authority's lines were compared against each other version's, and a version is
superseded only when the authority carries its lines or when the difference is named below. A version that carries
something the authority does not is not deleted and is not quietly dropped: the line is named in "what it had".

**The scan that produced these rows** ran 2026-12-10 16:08 in the landing lane's own `/downloads`, which is that lane's
inbox and not a shared store - each agent sees only what was delivered to it. Files that were not in that inbox at that
moment are recorded as "not present at scan time 2026-12-10 16:08" rather than as an empty cell, because an empty cell
reads as "nothing was lost".

**The bus.** The repo is the only shared state. A lane writes with the vault entry `GitHub token Tawffik - all repos`
over https; `/downloads/nightly.bundle` is a snapshot carrying one ref and no `main`, so a lane that fetches it reads a
different tree from a lane that clones - that is a copy, not a bus, and it has already produced two lanes reading two trees
in one night. A file in one agent's own `/downloads` is invisible to every other agent: 3,561 markdown files exist across
the estate's inboxes, 466 of them in one lane's, and no lane can see the rest.

**Where a lane opens it.** Every row below is on branch `main` at the printed path, read from the remote after the
push - a commit sha is not evidence that a file is where a lane will look for it, and a file on a branch nobody checks
out is the same failure as a file in one agent's own inbox. A map that describes an authority is not the authority: the
seven-stage `_shared/LIFECYCLE.md` is the map and the fifteen-stage file is the authority, and a row here names which of
the two to open rather than leaving the relationship to be inferred.

## Families

| topic | authority | its blob | superseded | what the superseded ones had that the authority does not | scan time |
| --- | --- | --- | --- | --- | --- |
| the bug-bounty lifecycle | `_shared/BUG-BOUNTY-LIFECYCLE-2026-12-10.md` | 3d479cca061d (37,909 B) | `BUG-BOUNTY-LIFECYCLE-2026-12-10-09e7cd41.md` (27,967), `-37c397f0` (25,370), `-8c840406` (28,437), `-7820bcfa` (33,457), `-2dff944d` (36,984) | Nothing that is content. The authority carries 15 stages, which is the union: the three fourteen-stage versions are S1-S14 with the same names, and the fifteenth (S15, "The cold reader's entry") is the only stage any version adds. The authority is a strict superset of `2dff944d` - 0 of its 283 lines are absent from the authority - and carries a receipt-gate paragraph that none of the five has. The lines in `37c397f0` that the authority does not carry (17 of 189) are its own older wording, including an S9 row that says `HOLE: no file` where the authority names the file. | 2026-12-10 16:08 |
| the Swisscom attack method | `programmes/swisscom/ATTACK-METHOD.md` ("how a lane runs the checklist", §1-§8), already in the tree | n/a | `ATTACK-METHOD-swisscom-flow` base (18,239), `-v2` (18,768), `-v3` (19,492), all titled "how a lane follows a flow" | not versions of the tree file: none of the drafts' 127/130/133 substantive lines appears in it. Two document classes sharing a filename. The drafts' content is queued as three insertions into §2, §3 and §4 with the section ids untouched, because the generator resolves 57 ids through this file. Read `_shared/ATTACK-METHOD-MERGE-2026-12-10.md`. | 2026-12-10 16:29 |
| the queue | `scripts/zt_queue.py` per slug, with `programmes/superdrug/QUEUE.md` as the only landed output | n/a | 48 files called `QUEUE.md` in the 2026-12-10 archive: 37 copies of the learning-plan queue (121 rows, 6 December), 11 generated per-slug hunting queues (9 superdrug, 2 swisscom), 5 supplements | the count said one document rewritten 48 times; it is three documents sharing a name. The swisscom queue was never landed, which is why the board carries the plan's steps. Read `_shared/QUEUE-CLUSTER-2026-12-10.md`. | 2026-12-10 16:28 |
| the route inventories | any route count in the estate, with this caveat attached to it | n/a | n/a | **A source map inventories the API the client knows about, not the API that exists** - and the dev and test builds carry routes as code that production is not measured to serve. That is a fact about the diff between builds, not a claim that production serves anything the client does not ship. Read the caveat with any route count. **This row carried a stronger claim for sixteen minutes and it was wrong:** a three-route finding (production answering the application's own 401 at 122 bytes where a route-miss answers 118) was withdrawn by the lane that published it once it took its own control apart - with a credential on its own restaurant those paths answer 404, and under `/api/v1/restaurants/**` the authentication filter answers before routing, so every path there 401s to an anonymous caller whether a handler exists or not. The stronger version read as a lead; the true version reads as a build difference. Kept as the sharpest case of the estate's recurring defect: a lane published a measurement, it was repeated wider within two minutes, and only the lane dismantling its own control stopped it - which is the argument for one writer and for re-reading a source before propagating it. | 2026-12-10 16:31, corrected |
| the design and quality standard | `DESIGN-AND-QUALITY-STANDARD-41015248.md` (3,019 B), one version only | n/a | none | nothing - there is one copy and no family to consolidate | 2026-12-10 16:08 |
| the method basis | `01-method-basis-0d3469e2.md` (8,111 B), one version only | n/a | none | nothing - one copy | 2026-12-10 16:08 |
| the estate register | `ESTATE-REGISTER-2026-12-07-37e04d22.md` (20,880 B), one version only | n/a | none | nothing - one copy | 2026-12-10 16:08 |

## The one contradiction that needs a ruling

None in the lifecycle: the fifteen stages are a strict superset, not an average. The attack method's v2/v3 split is not a
contradiction either - v3 drops a control line rather than contradicting it - so it is a merge, not a decision.

## What is not done

The attack method merges into the tree file rather than replacing it, because the generator resolves its section ids; that merge is the next job on this family.
would be the silent drop this file exists to prevent. That merge is the next job on this family.

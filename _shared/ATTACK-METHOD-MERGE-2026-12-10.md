# The attack-method family: three drafts, and they are not versions of the file in the tree

Read 2026-12-10 16:29 from `ATTACK-METHOD-swisscom-flow` base (18,239 B), `-v2` (18,768 B), `-v3` (19,492 B) and the
tree's `programmes/swisscom/ATTACK-METHOD.md` (15,859 B at the read).

**The finding.** The three drafts are titled **"Swisscom - how a lane follows a flow"**. The file in the tree is titled
**"Swisscom - how a lane runs the checklist"**, and it is the §1-§8 method that `PROFILE.json` points its `method_file` at
and through which the generator resolves 57 section ids. Line-for-line, **not one substantive line of any draft appears in
the tree file**: 127, 130 and 133 lines respectively, all absent. These are two document classes sharing a filename, not
three versions of one document - the same defect as the forty-eight `QUEUE.md` files, at a smaller scale.

So this is not a version merge and averaging it would have produced a fourth document of neither class. What it is:

| what | where it belongs |
| --- | --- |
| the drafts' **flow order** - which component to understand before which, and why recon precedes flow | §2 of the tree file already carries a run order with reasons; the drafts' ordering argument is a candidate for §2 only where it says something §2 does not |
| the drafts' **per-hop controls** - the byte counts and the client's own body as the comparison | §3, Controls, is where a control belongs; the 5,776-byte client body that v2 carries and v3 drops is exactly a §3 line |
| the drafts' **row answers** - which matrix rows a hop answers, including the stopped write shape | §4, Stop rules, and the plan's step rows; a draft that says "closed, stopped, permanently - do not run" is a stop rule |

**What was not done.** The three-way union was not written into the tree file tonight. Doing it needs the drafts read in
full against §2, §3 and §4, and a §1-§8 renumbering risk that has to be settled before anything lands: the generator
resolves 57 section ids through this file, so a merge that renumbers breaks the Swisscom plan on regeneration. The safe
order is §1-§8 unchanged, the drafts' content appended inside the existing sections, and the section ids left alone.

**What is true right now, and it is what a lane should act on.** The tree file is the authority and it is not missing
anything the drafts were needed for: the drafts never landed, no row was measured from them, and §1 and §2 now carry the
prerequisite states and run order for all six rows that had none. The three drafts are superseded as drafts. Their content
is queued as three specific insertions above, not as a merge of three versions.

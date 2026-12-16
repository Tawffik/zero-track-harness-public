# Target analysis - the base, and the per-target instance

His words, 2026-12-09 04:15:49, `audio-1fb91a3c.ogg`:

> «كل اللي احنا عايزينه باجز قوية تحلل كل المسارات، بتحلل كل حاجة بالتفصيل وتبني الخطة وتشوف الهيكل العام لأي تارجت تفهمه وتحلله وتشربه عشان تبدأ تبني أتاكس عليه وتبني حاجات أتاكس محدش يقدر يجيبها، ده هيخليك تبعد عن الدوبليكيت وتفهم كل التارجتس بالتفصيل وتجرب كل الباجز وكل الطرق الممكنة في التارجت ده تكون مناسبة للتارجت وتجرب كل الادفانسد بايباس أو كل الادفانسد تكنيك اللي تناسب التارجت ويكون الفكرة نفسها بيدفعوا عليه كتير في السكوب»

And at 04:19, `82402838`: the lifecycle plan is a fixed base, and a per-target methodology is derived from it rather than built fresh each time. We were at recon flow, synth, attacks, and we keep developing that rather than starting again.

## The base is one document, and it already exists

`_knowledge/METHOD.md` is the fixed base: seven stages in order (S0 authorisation and scope, S1 the duplicate floor, S2 estate recon, S3 endpoint inventory, S4 identity and permission map, S5 the endpoint sweep, S6 the chain), what each consumes and produces, what makes it done, which stage a finding may be filed from, and the stop rules. The stage detail lives in the playbooks the base links to - `playbooks/recon.md` for the recon order and the sources, `playbooks/osint.md`, `playbooks/class-techniques.md` - so the base is a document and not a directory.

**The layer above the base is `_shared/METHOD-LAYER.md`.** The base says what the stages are; that file says how
much of the budget each type of target puts into each phase, and it is what a per-target instance is derived
*from* when the target has a type. Read the two together: the base for the order, the method layer for the split,
this file for what the instance has to carry.

**This file is not a second methodology.** It does not restate the stages. It says two things the base does not: what a shared-level analysis is, and what a per-target instance has to carry so that "derived" is checkable rather than a claim.

## The per-target instance

One per programme: `programmes/<slug>/TARGET-ANALYSIS.md`, the same path the gate reads and the same name the convention already used. It is derived from the base, and derived means it answers, for this target:

- **Which stages apply**, by the base's own names (S0 to S6), and for any that does not apply, the reason in one line. A stage that does not apply to this type of target is the base's own section, not a licence to skip silently.
- **What each applicable stage produces here**: the artifact, named as a file or a row set, with the base's "done when" turned into this target's actual check.
- **What is different about this target and why**: the surface that makes a class real here, the trust boundary that sits one hop further, the part of the estate that behaves unlike its neighbours.
- **The join**: which of these things trust each other, and through what. The chain nobody else has comes from the join, not from any single stage, so it is not a summary of the stages above it.
- **The duplicate check**, dated: the shape searched for, the corpus searched, the result.
- **The class fit**: under `## Classes the target supports`, one row per class in `_knowledge/classes/knowledge/INDEX.md`
  answering three things - does this target carry that surface (name the model node, or a plain no), does the scope allow
  it (cite the grant), and what does the class pay (the index's external column, never our own record) - with a verdict of
  run, excluded or no surface. `programmes/doit/CLASS-FIT.md` is the first instance and rule 87 is the rule. The gate does
  not check this column set yet, so it is written-only.

A file that repeats the base is not an instance. If the base's sentence appears here unchanged, the derivation did not happen, and the gate treats a restated base the same way it treats a missing file.

## What the gate checks

`python3 scripts/target-analysis.py --repo . --strict` reads the instance for every programme that has an attempt file, and refuses:

- a programme with an attempt file and no instance, unless it is named debt in `scripts/target_analysis_allow.txt`;
- an instance missing any of the thirteen required sections: the seven the base's stages produce per target (`## Structure`, `## Data flow`, `## Objects and identities`, `## Classes the target supports`, `## Advanced techniques`, `## Duplicate check`, `## Attack plan`) and the six recon artifacts (`## Hidden endpoints`, `## Assets`, `## Fuzzing`, `## Data layer`, `## OSINT`, `## The join`);
- a section with a heading and nothing under it, because a heading is not a section;
- a recon section that does not name its artifact, because a phase with no artifact does not pass;
- a `## Duplicate check` with no dated line, because that section is the artifact and not the title.

The thirteen sections are what "derived" looks like when it is written down: the base says what each stage is, and the instance says what it produced here. Where the base already answers a question for every target, the instance links to it instead of repeating it.

It does not judge whether an analysis is right. That is what the report and the review are for.

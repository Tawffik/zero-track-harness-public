# The research skill

**How a lane searches, analyses, compares, evaluates and chooses. Read it in your first hour, before your first search.**

Version 0.1, 6 December 2026. Written from the owner's voice note and from what our own lanes have actually done, not from
a summary of anyone else's method.

Source: his voice note, Telegram `66065465`, 6 Dec 2026 02:42 EET (transcribed):

> "لازم برضه يبقى عندكم في الذاكرة الدائمة النهائية دي مهارة البحث، إزاي أبحث بشكل صح وأحلل وأقارن وأقيّم وأختار. مش هخش كده وخلاص أبحث في أي حاجة وخلاص. مش كل الحاجات المشهورة قوية. لازم يبقى عندي مهارة البحث، أقيّم وأقارن، ويبقى فيه مقياس لكل حاجة. ومش كل حاجة يتقال عليها وحشة وحشة ومش كل حاجة حلوة حلوة، وآخد المناسب ليا وآخد اللي هيطوّر مني وماكبّش. لازم يبقى عندي مهارة البحث الإبداعية مش المقررة والبصمجية."

In English, as he means it: research is a skill, not "go and search anything". How to search, analyse, compare,
evaluate, choose. Not everything famous is strong. There is a metric for everything. Not everything labelled bad is bad,
not everything labelled good is good. Take what suits us and develops us, and do not get stuck. Creative research, not
prescribed and mechanical.

Two rules about this document itself, the same two `_shared/THINKING-MODEL.md` sets for its own claims. Every rule here
either names a source in the repo or says it is a judgement. And it is version 0.1 because no lane has run it end to end
yet: the first lane that does should change it, and nothing here survives evidence that contradicts it.

---

## 0. What this is, and what it is not

This is not a licence to search. A search is a test of a sentence you already wrote down. If you cannot say the sentence,
the search will return forty pages and no decision, which is the failure mode he named: `ماكبّش`, do not get stuck.

It is also not a second method beside the ones we have. `_shared/THINKING-MODEL.md` says what a lane is trying to find
out (the six moves: choose, map, choose what to test, notice, prove, stop). `hunt-method-layer` v1.2 says the order of
stages. This file says how a lane judges what it finds on the way, and how it decides to keep or drop a thing. The three
read together, in that order.

It carries no facts about targets. Facts live in the programme records and in `programmes/_INDEX.md`, and this file
points at them rather than restating them.

---

## 1. The question comes first

Before any search, write one sentence with three parts:

1. **The object.** A named asset, endpoint, plugin, repo, tool or source. Not a topic.
2. **The claim being tested.** What you believe about that object, in a form that can be false.
3. **The falsifier.** The one observation that would make the claim false, and how cheap it is to get.

A row that cannot be written in that shape is not a research task yet. It is a mood. Examples of the shape, from our own
record:

| Sentence | Where it came from |
| --- | --- |
| "`GET /api/v2/sd/configurations/group` answers 200 with no `Authorization` header, while the estate's own OpenAPI declares OAuth2 on that operation." | `programmes/superdrug/02-findings/F9-configuration-disclosure.md` |
| "`POST /api/v2/sd/customers/loyalty/search` is not described on any public page, so nothing public can tell us whether it has been reported." | `programmes/superdrug/findings/S04-loyalty-search/DUPECHECK.md` |
| "Across ten in-scope API targets, an operation whose spec declares a credential and whose behaviour does not require it is rare enough to be worth one sweep." | `_shared/spec-vs-behaviour-sweep-2026-12-06.md` |

Note what the third one produced: **no target showed a declared-and-unenforced operation**. Ten targets, one table, a
negative result, and that is a result. A lane that runs a sweep and finds nothing has answered its sentence. A lane that
runs a sweep and cannot say what would have counted as yes has not.

---

## 2. The metric: one scale, already accepted

We have one scoring scale, and it is in the harness, not in anyone's head. Use it. Do not invent a second one: two lanes
scoring the same object on two different scales is how a record stops being comparable to itself.

The scale is in `scripts/zt_harness.py`: `tier_weight`, `class_weight`, `DIM_WEIGHT`, and the line the ledger prints
beside every ranking, `"score = asset tier weight x class weight / cost. Judgement, not a measurement."` Keep that label
on it wherever you use it. The numbers are a way of making two lanes agree, not a way of proving a target is good.

### 2.1 The four axes, and what fills each one

| Axis | The number, as the harness already computes it | Evidence that fills it | Strong value | Weak value |
| --- | --- | --- | --- | --- |
| **Reach** - what the object can reach that pays | `tier_weight`: platform or Tier 1 = `3.0`; Tier 2 = `2.0`; "from notes" or queue = `1.5`; anything unlabelled = `1.0`; a plugin's install band `N` = `1.0 + min(2.0, log10(max(N,10000)/10000))` | the programme's own scope page, with the date it was read; the plugin census line for the asset | a Tier 1 e-commerce API, or a plugin in the highest install band | an asset the record calls "from notes", or a library that owns no service surface |
| **Fit** - whether the class suits this target | `class_weight`: `1.5` if the class already produced a closed surface in this programme; `x2.0` if the class is one the programme pays for; `x0.4` for `disclosure`, `logic`, `crypto`, `race` on a non-platform asset | the scope page's focus areas, quoted; the programme's own out-of-scope list; our ledger's closed surfaces | a paying class on a platform asset, in a programme that has closed that class before | a service class aimed at a library, or a class the scope page excludes in its own words |
| **Cost** - what it takes to get a verdict | the cell's cost, `+2` for a platform cell that needs an account and deployments we own | the access note on the cell, the scope page, the duplicate check | one unauthenticated request, public, no account | needs an account we own and a deployment; needs a version we cannot see; needs a lab we do not have |
| **Lead** - the cheapest test that discriminates | `+2.0` when the cell sits on an asset where a surface is already marked untested | the surfaces table and the anomaly pairs in the ledger | the same object, a second door, no account needed | a cell that repeats one already closed, with nothing new to discriminate |

Score is `reach x fit / cost + lead`. Rank by it. Then, and this is the part a table cannot do for you, look at the top
three rows and ask which one you could finish today.

### 2.2 The same four numbers, applied to things that are not cells

A target, a plugin, a tool, a repo, a source: all of them get the same four axes, and the axes keep their meaning. What
changes is where the evidence comes from.

| Object | Reach | Fit | Cost | Lead |
| --- | --- | --- | --- | --- |
| **A target / programme** | payout band and tier, from `_shared/MONEY-MAP.md` and the scope page | the priority classes the scope names | what access the first real test needs | is it new surface, or crowded (`OWNER-RULES` 0) |
| **A plugin or package** | install band, from the census | does its code own a service surface, or is it a library | one download, static read, no account | has anyone published a class on it this year |
| **A tool we might use** | what it can reach that our current tools cannot | does it answer a question we already have open in a programme record | setup hours, plus the maintenance it will need | does it remove a known gap from `_shared/FAILURE-LOG.md` |
| **A repo or source** | does it carry primary evidence (vendor advisory, changelog, spec, commit) or a retelling | does it answer the sentence in front of you | the minutes to read it | does it disagree with something we already believe |

Two rules for the table, both learned the hard way:

- **A number you cannot fill is `unknown`, and the missing input is written next to it.** Never a zero. The gate and the
  compiler already work this way: a programme whose grid cannot be read carries no percentage, because a placeholder
  crossed with the standard classes is not a measurement. `_shared/FAILURE-LOG.md` has the row where mattermost's five
  negative verdicts compiled to "0 of 169".
- **A metric for everything means a number per row, not an adjective per paragraph.** Rule 10 is the same instruction:
  numbers and sources, never "done". If the output of a research pass is prose with "strong" and "promising" in it, the
  pass is not finished.

### 2.3 When the object is a pair, not a thing

Two doors to the same object are scored on the flow-pair dimensions, weighted as the harness already weights them:
ownership `5`, reverification `4`, scope `3`, authn `2` (`DIM_WEIGHT` in `scripts/zt_harness.py`). The weight says how
much of the object's truth is at stake in that difference. An ownership difference outranks an authn difference, so a
lane with an hour spends it there first. The pair rule itself is `THINKING-MODEL.md`: no anomaly without a pair.

---

## 3. Inherited labels: a lead, not a fact

Most of what a lane "knows" about an object arrived as a label from someone else: a blog post, a README, a listicle, a
tool's own marketing, a forum answer. He named both directions of the error. **Famous is not strong. Labelled bad is not
bad.** A label is a lead. It becomes a fact only when a primary source says it, and the primary source is named in the
same breath.

| Label | What it claims | The check that settles it | Evidence that counts | What does not count |
| --- | --- | --- | --- | --- |
| "famous", "popular", "widely used" | a lot of people depend on it | dependents and install band; who actually deploys it; whether the platform itself ships it | the package registry's dependents count, the plugin census, the vendor's own docs | stars, a listicle, a conference mention |
| "dead", "abandoned" | nobody maintains it | last commit against last release against last advisory; open issues with no answer; whether the vendor still lists it | the repo's own history, the registry's release dates, the vendor's support matrix | a post from two years ago saying it died |
| "patched", "fixed", "not exploitable any more" | the fix shipped and the target has it | find the fix: the commit, the changelog line, the advisory's affected-version range, the vendor note. Then check which version the target runs | the advisory with its affected versions; the changelog; the diff | the word "patched" in a summary |
| "the standard", "the default" | it is what everyone uses, so it is the right choice | what the platform we are working against actually uses; what the biggest deployers run; the vendor's own integration docs | the platform's documentation and its own client code | a comparison article, a "top ten" list |
| "bad", "weak", "not worth it" | it will not produce anything | the same four axes in section 2, filled from evidence; an undocumented surface is not a bad surface, it is an unlabelled one | the object's own behaviour, the programme's scope, our own measurements | reputation, one bad write-up, someone else's failure on a different scope |

Two examples from our own record, because they cut in opposite directions:

- **Fame worked against us.** F9's class is a famous product class: SAP Commerce Cloud, CVE-2026-24321, vendor note 3687771,
  affected versions named. That fame is exactly why the candidate is dead. A triager closes it on the CVE without reading
  our report. The label "well-known product" did not tell us it was a good target; the check on the operation's shape in
  the estate's own spec plus the advisory's affected-version list told us it was a bad one. Recorded in
  `programmes/superdrug/findings/F9-configuration-disclosure/KNOWN-CLASS.md`.
- **Nobody saying anything is not the same as nothing there.** S04's endpoint, `POST /api/v2/sd/customers/loyalty/search`,
  is described on no public page we could find. It is not famous, not praised, not documented. That absence is the reason
  it is worth a look, and it is also why the duplicate risk is invisible rather than low: the programme publishes no
  per-programme disclosure list, so a duplicate check can rule things in and never out
  (`programmes/superdrug/findings/S04-loyalty-search/DUPECHECK.md`).

The operating rule: **two sources, one of them primary, before a label steers a decision.** Primary means the vendor's
advisory, the changelog, the commit, the spec, the programme's own page read on a date we can write down. A label that
would cost us money if it were wrong gets checked even when it is flattering.

---

## 4. Stopping: the one-line drop record

He named getting stuck as the failure, so a lane has to be able to stop. Stopping is only safe if the stop is written,
because an unwritten stop is a question the next lane researches again. Kettle's own line, quoted in
`_shared/THINKING-MODEL.md`: the hardest part of research is knowing when to bail and when to push on.

### 4.1 The record, four fields, one line each

| Field | What goes in it |
| --- | --- |
| **What** | the object, named so it can be found again: the endpoint, the plugin and version, the repo and commit |
| **Why** | one line. Not a paragraph, not a story about how much work it was |
| **What settled it** | the fact that decided it, with the date and where it lives: an advisory, a measurement, a scope line |
| **What would reopen it** | the fact that would make it live again, named specifically, or `nothing we can reach` |

### 4.2 Where the line goes

- **A candidate dropped inside a programme:** the dropped table in `programmes/<slug>/STATE.md`, one line per object.
- **A class dropped for good:** a `KNOWN-CLASS.md` beside the finding it kills, in the shape F9 uses: what we measured,
  why it is dead, and the only facts that would reopen it. This is the file that stops a lane re-walking a dead class.
- **A drop that exposes a gap in our method or our harness rather than in the target:** a row in
  `_shared/FAILURE-LOG.md`, in that file's own five columns, with `NO GUARD` written plainly if no guard exists. The
  failure log is where a stop becomes a permanent guard; a drop that reveals a repeatable mistake belongs there, not in a
  chat message.

### 4.3 The three rules that make stopping cheap

1. **A drop is written, not remembered.** If you cannot write the line, you have not finished deciding. A candidate kept
   alive with no next test is the stuck state he named.
2. **The same question is not researched twice.** Before any search, grep the record for the object and for the question:
   `KNOWN-CLASS.md` files, the `STATE.md` dropped tables, `_shared/FAILURE-LOG.md`, `programmes/_INDEX.md`. If a row exists
   and nothing has changed since its date, you are done, and the answer is the row. `_shared/FAILURE-LOG.md` carries the
   row where ground was walked twice and the guard is still only partial: the duplicate check exists per candidate, and
   the gate warns when it is missing rather than failing.
3. **A drop is not a failure and a kept candidate is not a success.** The measure is money (rule 2) and what would be
   accepted (rule 3), not how many candidates survived the week. F9 died in twelve minutes of reading an advisory and a
   spec, and that is a good outcome: it freed the hour that S04 needed.

The stop test, in one question: **name the next test and what its result would change.** If you can name both, push on.
If you can name the test but not what it would change, the test is busywork. If you can name neither, drop it and write
the line before you move.

---

## 5. Creative angles: five moves, each with our own example

He asked for creative research, not prescribed and mechanical. Creative here does not mean unstructured: it means
choosing a question nobody in the crowd is asking. Five moves, all of them cheap, all of them already used in this repo.

**1. Invert the question.** Instead of "is this endpoint protected?", ask "what does this system promise about itself
that its behaviour does not keep?" The second question has a written answer somewhere, which makes it testable in bulk.
*Our example:* `_shared/spec-vs-behaviour-sweep-2026-12-06.md`. Ten in-scope API targets, each spec read and compared to
its behaviour. Superdrug declares a uniform OAuth2 requirement on all 413 operations and serves three of them without a
token, two of which are public content. Aiven varies its declaration across 521 operations, 27 of them with no `security`
key at all, and enforces the other 12 we tested. The sweep found no finding and settled a question the whole estate was
guessing at.

**2. Take the surface nobody documents.** Documentation is a map of where everyone else has already looked. The
undocumented endpoint, the unlisted parameter, the operation the spec calls `deprecated`, the internal hostname that
appears in a response: these are where the crowd is not, which is rule 0. *Our example:* S04. The endpoint is on the
public OCC spec and described on no public page; the duplicate check had to conclude "no match found, high confidence
nothing is public, low confidence nothing has been filed", because the programme publishes nothing.

**3. Compare two versions.** Two versions of a spec, of a response, of the same brand's estate, of a page before and
after a release. The difference is the finding, and the comparison is free. *Our example:* F9. The response publishes the
internal production origin and 19 `.local` hostnames while the OpenAPI for that same operation declares OAuth2; and
`api.savers.co.uk`'s spec is byte-identical to Superdrug's, which killed an entire line of question at once: there is one
estate behind two brands, so a finding on one is a duplicate risk on the other.

**4. Read the fix instead of the bug.** A vendor's fix tells you what the bug was, which version has it, and whether the
class is already known, usually in less time than probing takes. It also tells you when to stop, which is worth more than
the finding. *Our example:* F9's verdict. We did not hunt the bug. We read CVE-2026-24321 and SAP note 3687771, matched
the affected versions (HY_COM 2205, COM_CLOUD 2211, 2211-JDK21) against the operation's stock OCC shape in the estate's
own spec, and closed the candidate as a known product class with the two facts that would reopen it written down.

**5. Pair two doors to the same object.** Not "what does this endpoint do", but "what does this endpoint do that the
other door to the same data does not". The pair is the unit, the weight comes from `DIM_WEIGHT`, and an ownership
difference is worth five of an authn difference. *Our example:* Aiven's 27 operations with no `security` key against the
12 declared ones that answered 401: the pair told us the declaration is meaningful there, which is a different answer
from Superdrug's uniform declaration, and the difference is what the sweep table records.

A sixth move that is really a discipline: **keep a chain**. When one observation leads to the next, write the chain down
as it happens (`_shared/METHOD-ADDITIONS-2026-12-06.md`, entry E). A chain nobody recorded is a story, and a story cannot
be replayed, which rule 17 requires.

---

## 6. A lane's first hour

Eight steps. The first table exists at thirty minutes, the first test at sixty.

1. **Read, in this order:** `_shared/OWNER-RULES.md` rules 00, 3, 7, 10, 15, 17, 18; this file; the programme's `SCOPE.md`
   with its read date; `programmes/<slug>/STATE.md` and `EXHAUSTION.md`. Ten minutes, no searching yet.
2. **Write the sentence** from section 1: object, claim, falsifier. If you cannot, you are not ready to search and the
   honest move is to say which of the three parts is missing.
3. **List the objects** that could answer it. Everything in scope that touches the claim, plus anything the record already
   marks untested.
4. **Score the list** in the section 2 table. Fill what the evidence fills, write `unknown` where it does not, and name
   the missing input next to each `unknown`.
5. **Pick one row.** The top of the ranking, unless a lower row is finishable today and the top one is not; say which you
   picked and why in one line.
6. **Duplicate check before the first request** (rule 7). Template: `_shared/templates/DUPECHECK.md`. Record the searches
   you ran, in order, and what came back. A search that returns nothing is a result and gets written down.
7. **Run the test.** Record the pair: control, test, and the read-back. One mutation per experiment; if you changed two
   things, you learned nothing about which one mattered.
8. **Before you move:** a drop line for every row you did not take, one line each, in the place section 4.2 names. That
   line is what lets the next lane start where you stopped instead of at the beginning.

---

## 7. What mechanical research looks like

So a lane can recognise it in itself, since it is easier to spot from outside:

- searching before the sentence is written;
- a payload list treated as a method, with no hypothesis about this system;
- choosing a tool because it is the standard, without asking what question it answers that we have open;
- a label used as a conclusion, in either direction, without a primary source;
- a scan that produces forty rows and no decision, and is called coverage;
- keeping a candidate alive because it was expensive, rather than because a test remains;
- writing a paragraph where a number belongs, and a story where a drop line belongs.

None of these is laziness. Every one of them feels like work while it is happening, which is why the record has to carry
the number, the date and the source: the record is what tells you afterwards whether the hour bought anything.

---

## 8. Where this plugs in

| File | What it owns |
| --- | --- |
| `_shared/OWNER-RULES.md` | his standing rules; rule 19 points here, and rules 0, 3, 7, 10, 15, 17 and 18 are the ones this file applies |
| `_shared/THINKING-MODEL.md` | the six moves and the pair rule; this file judges what those moves find |
| `_shared/METHOD-ADDITIONS-2026-12-06.md` | the technique additions (desync, protocol ruler, discovery chains, evals, monitoring) |
| `_shared/FAILURE-LOG.md` | every breakage and its guard; where a drop becomes a permanent guard |
| `_shared/spec-vs-behaviour-sweep-2026-12-06.md` | the worked example of the inverted question |
| `_shared/TARGET-SPINE.md` | the ten targets; the reach axis reads its payout bands |
| `_shared/MONEY-MAP.md` | what the programmes actually pay, and the priority order |
| `programmes/<slug>/findings/<name>/KNOWN-CLASS.md` | a class dropped for good, with what would reopen it |
| `programmes/<slug>/STATE.md` | the dropped table, one line per object |
| `scripts/zt_harness.py` | the one scoring scale: `tier_weight`, `class_weight`, `DIM_WEIGHT`, `ranking_note` |
| `playbooks/` | the per-class method for the work itself, once the question is chosen |

**One thing to carry out of this file, if you remember nothing else:** write the sentence, fill the table, take the
cheapest test that can change your mind, and write the line for what you dropped. Everything else here is detail.

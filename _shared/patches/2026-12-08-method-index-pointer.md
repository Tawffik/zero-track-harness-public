# Patch: the sweep is pointed at the class files, 2026-12-08

One line in `METHOD.md` S5. The class files, the index and the measure page are reachable from `_knowledge/README.md`
and from nowhere in the method: `grep` over `METHOD.md` finds one mention of `_knowledge/classes/`, at line 346, and it
names the directory "the library" in a sentence whose point is that a library is not knowledge. So the falsifier for a
class sits in a file that no stage sends a lane to, which is the defect the forwarded-host work started from, one level
up.

It goes in S5's **Check**, not in **How**: the check is the line that says a sweep producing only notes has not been
connected, and the index is what turns a note into a verdict. Anchoring here also keeps this patch off the anchor the
forwarded-host patch uses (`**How.** ... class order per type in section 2`), so the two can land in either order.

Read at HEAD on 2026-12-08, 23:00 EET. Not applied by the lane that wrote it.

```
file:      _knowledge/METHOD.md
anchor:    lead, and a sweep that produces only notes has not been connected.
replace:   the same sentence, then the pointer below, then **How.** unchanged.
why:       rule 61 asks an attempt to name the primitive it uses. The primitive row says the technique exists; the class
           file says how to end it on a route, what evidence counts, and what closes it without a report. A lane that
           reaches S5 without the second half writes the attempt after it has spent the request, which is the order this
           tree exists to reverse.
```

The sentence to insert after "has not been connected.":

> Before the sweep sends its first request, load `_knowledge/classes/knowledge/INDEX.md`: one row per class, with the
> first test, the stack rows that reach it and the paid record, and behind it the nine class files that carry the falsifier
> and the anchored requests. An attempt that names a primitive and no class file is rule 61's loop left open.

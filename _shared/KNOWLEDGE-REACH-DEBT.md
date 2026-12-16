# Knowledge reach debt - stack rows no class file reaches

`scripts/knowledge-return.py` is the return edge: an attempt's verdict lands in the class row its
`primitive:` reaches. When no section 4 reach table in `_knowledge/classes/knowledge/` names the stack row,
the return edge refuses the attempt, because the class files are keyed by published technique and a row
with no reach entry has no home. Two attempts in this tree refuse for exactly that reason, and this file is
where one of them is named instead of being refused on every run.

**Closed to new entries.** A row is on this list because the class file it needs cannot be built from the
row's own source: `hybris-occ 14`'s Shape cell says the public record gives the class and no request, so a
class file built on it would carry a falsifier with nothing behind it. A row not on this list is still
refused, so an unreached row today is a finding and an unreached row tomorrow is a red run.

**KR-01 stays, by the owner's decision of 2026-12-09.** Its Shape cell is not to be edited to make the number go
away and the line is not to be deleted: the row's own source carries no request, so the only thing that closes it is
a measurement or a capture, and the condition is written in the line itself.

**The count has to reach zero.** Delete a line when its stack row gets a reach entry. A line whose row a
class file reaches is refused, so the list cannot outlive the gap it records, and the header count is
checked against the list on every run.

Open: 1 row(s) (KR-01), as of 2026-12-09.

| id | stack row | since | why no class file reaches it |
| --- | --- | --- | --- |
| KR-01 | hybris-occ 14 | 2026-12-09 | the row is "leak PII into logs and referrers through request URLs". Its own Shape cell quotes the public source and then says "No request": the record gives the class and no request shape, so a class file built on it would carry a falsifier with nothing behind it. Recorded as counted debt rather than dressed up as a reach entry. **Owner:** the class-knowledge lane, which owns `_knowledge/classes/knowledge/` and is the lane that would write the class file. **Closes when:** a lane measures `hybris-occ 14` on a live target, or a capture prints the request the row's source does not. The sibling row `hybris-occ 13` (sensitive data on endpoints that need no authentication) is deliberately not on this list: it gets a class file for unauthenticated reach, which the class-file owner is writing |

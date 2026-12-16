# The skill-receipt debt, named and bounded

**The rule.** From 2026-12-11 every attempt must carry a receipt naming the class skill or technique skill it loaded,
or `skill: none - <why no class covers this>`. It exists because a library nobody opens is a library nobody needs.

**The debt it found when it landed.** Attempts written before that date cannot carry a receipt for a rule that did not
exist, and attempts written after it without one are a real gap. Main ruled on 2026-12-16 that the first is
grandfathered by the rule's own start date (the check already reads the date, not the absence) and that the second is
named and bounded here rather than paid off by hand: adding sixty receipts by hand would manufacture the thing the
receipt exists to prove.

- count: 60
- bound-until: 2026-12-31

**What the check does with this.** Under the bound and before the date, `scripts/skill-load.py --check` prints the debt
and exits 0, saying in its own words that nothing was measured clean and the number may not grow. Over the bound, or
past the date, it refuses: a bound that cannot expire is an exemption wearing a number.

**How it shrinks.** Each new attempt carries its receipt, so the count of refused attempts only falls when an old one
is given the receipt it should have had, or when an attempt is moved to `sessions/` because it was never an estate
attempt at all (see `_shared/ATTEMPT-VS-SESSION.md`).

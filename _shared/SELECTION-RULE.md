# SELECTION-RULE.md - the gates a target passes before a lane opens

A lane does not open a target because the target looks promising, and it does not open one because a lane is free. It
opens one that passes these gates, in this order, and it names the gate it passed in its first report. The gates are
written down so a refusal can be repeated instead of re-argued: the second WordPress lane in one day was opened against a
rule that already existed, and the rule was not in this file.

G-1 and G0 are written. The rest are named here and not written, which is a gap in this file and not a licence to
invent them.

## G-1 - the target's duplicate history in his own platform accounts, read before any work starts

This gate comes before G0 because it does not depend on a rule. It depends on a page only he can see.

**Duplicate records on Bugcrowd and HackerOne are private to the reporter.** The report a duplicate points at, its title,
its date and the reason it was closed are visible in his own account and nowhere else. No public search substitutes:
disclosed reports, repository issues, release notes and search engines cannot show a closed duplicate that was never
published. A public-only duplicate check therefore passes findings that are already dead, and it passes them with
confidence, which is worse than not checking.

What the gate is: before any work starts, open the programme in his own account, read the reports already submitted and
their states, and write down what each duplicate mark names - the title, the date and the asset. A finding whose class and
asset already appear there is not work, however sound the code reading is.

**Klaw, 2026-12-11.** A cross-tenant account-creation finding was built, reproduced and written up before anyone opened
the account. His own Bugcrowd account holds two submissions on the same asset, 2026-12-10 at 06:34 and again at 12:14,
both marked duplicate within three to four minutes, closed against "Klaw Privilege Escalation with permission
ADD_EDIT_DELETE_USERS" and "Klaw Cluster API Privilege Escalation through testClusterApiConnection", both submitted
22 March 2024 on `github.com/Aiven-Open`, both VRT Privilege Escalation. The finding was real. The surface had been
reported comprehensively twenty months earlier, and the guard the package turns on is the same guard those reports named.

**What that failure is, in his words on 2026-12-11:** every finding in the screenshots he sent was a real vulnerability
and every one was already known. That is a target-selection failure, not a hunting failure. The hunting was sound and the
choosing was not, and the two want different fixes: a hunting failure is answered by hunting harder, and this one is not.

**What the gate does not say.** It does not say a class closed once is closed forever on every asset, and it does not
say a duplicate mark is always right. It says the history is read first and written down, so that choosing a target is a
decision made against the platform's own record instead of against a reading of the code.

## G0 - no numbered owner rule refuses it

A target is refused before any other gate if a numbered rule in `_shared/OWNER-RULES.md` names it. The rule is the
owner's, so the gate is not a judgement: the lane reads the rules, finds the number, and stops.

**Refused by rule 55: WordPress.** `_shared/OWNER-RULES.md` rule 55: "WordPress is not a target. No lane proposes it"
(his message, 2026-12-07 02:52 EET, Telegram `70991793`). No lane proposes WordPress again, and a proposal that names it
is refused at G0 without reading its scope, its exclusions or its money.

Refused under this gate on 2026-12-07: the WordPress plugin lane approved at 15:46 and stopped at 15:48, and the
3,097-target pool entry that ranked sixth in the money queue. The band, the census and the exclusion register stay in the
record as material. Material is not a target.

## G1 and after - named, not written

- **G1 - the programme's own scope text names the asset, quoted.** See `_knowledge/METHOD.md`, "An asset is in scope when
  the programme's own scope text names it". A repository in scope is not the product it ships.
- **G2 - the classes that pay are alive on its exclusions.** See `_knowledge/EXCLUSIONS-AUDIT.md`: a register that holds a
  fraction of its page cannot answer this, and the page is read first.
- **G3 - the surface a reading can reach produces the finding.** A target whose only reachable surface needs a live hunt
  inside a parked window is not a target: OKX died of that on 2026-12-07.
- **G4 - D-15 answers in one line.** Does this end in money, and if not, what would.

Written 2026-12-07 by the lifecycle lane at main's instruction (15:48), after rule 55 refused a lane he had approved
fifteen minutes earlier.

## Rule 57 and the class library do not contradict each other

Rule 57 (`_shared/OWNER-RULES.md`) names the classes that pay: account takeover; authentication or authorization bypass;
IDOR that reaches another person's data or another account's money; SSRF into cloud metadata; price or payment
manipulation. SQLi, RCE, SSTI, LFI and RFI are not on that list, and the class library carries rows for them anyway
(`_knowledge/classes/PRIMITIVES.md`, C53-C60, added 2026-12-07 because he named those classes at 12:51 and asked for them
to be recorded).

Two of those rows say in their own text that they do not end in money on this estate. **C58** (RFI) needs PHP with
`allow_url_include`, a flag off by default since 5.2 and deprecated as of 7.4, against a pool that is Java, Go, Python,
Ruby or Node. **C60** (shell injection) needs a feature that shells out with the caller's value inside a quoted argument,
and neither the pool's CMS nor the Mattermost plugin runtime is recorded as calling a shell. The other six make no claim
either way.

That is not a contradiction to smooth over. The library records what is true about a shape and how to tell it apart from
a scanner's payload; rule 57 decides what is worth working; where a row says it does not end in money, the two agree that
it is not work.

What a lane does with it: a class row is a map of a shape and an oracle, not an instruction to hunt it. A lane choosing
work asks G2 of the target and G4 of the row, and a row whose own text says it does not end in money is a row to read, not
a row to work.

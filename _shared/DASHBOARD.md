# The dashboard - where it is, what it reads, and how it stays true

**Built 2026-12-12.** The panel is a published page, not a plan: it exists, it renders, and it reads the
estate's own files rather than numbers typed into it.

| what | where | proof |
| --- | --- | --- |
| the page | https://files.instinct.com/6raasjl0acdq | **HTTP 200, re-read 2026-12-12 08:07 EET** by `scripts/dashboard-check.py --repo . --check --live` (exit 0); the first read was generation 9 at 07:0x |
| its source | `Tawffik/dashboard-control-panel`, branch `initial-import` | commit `8e783a8`, "panel: the numbers come from the estate's own files, read-on" |
| what it reads | `_shared/LEDGER-COUNT.json`, `zt:estate/LANES-STATUS.json`, `radar/SCREEN-2026-12-12.json`, `_shared/AHEAD.md` | the panel's own "الأرقام دي جاية من الملفات دي" section names each one |
| how it refreshes | the source repo's build, republished when a number moves | a stale panel is a build that was not run, not a second source of truth |

**The rule it follows.** One number per fact: the panel does not compute a count the estate already keeps. It
reads the file that owns it and shows it with the file's date, so a reader can tell a fresh number from an old
one. If a number on the panel disagrees with the file it names, the file is right and the panel is stale.

**What it is not.** It is not a second record, it does not accept input, and it is not published anywhere a
stranger can read without the link.

`python3 scripts/dashboard-check.py --repo . --check` refuses this page if the record loses its URL, its
commit, or the files it names; `--live` fetches the URL and reports the status code, which needs a network and
is therefore opt-in rather than part of the tree check.

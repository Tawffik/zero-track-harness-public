# Radar lane: weakest point, named 2026-12-06 02:43 EET

Gap: silence was ambiguous. "Nothing new" and "the poller is blind" printed the same (nothing),
and the lane's rule is to say nothing when nothing changed. A mirror reformat, a blocked page, lost
sandbox state or missed hourly wakes would all have looked like a quiet night, and the owner's
whole edge is the first hours.

Closed (poll.py health checks, tested by injecting each fault):
- MISSED RUNS: previous poll more than 3h ago -> warns in the next report.
- STATE LOST: fewer stored source states than before -> warns that the gap is not visible.
- FORMAT CHANGE: extracted text shrank more than half -> warns detection may be blind.
- BLOCKED PAGE: reported on failure 1, 3 and 24 in a row, not once forever.
- Also removed false diffs found on the first real run (mirror browser-name and date-stamp lines).

Not closed, and why:
- The wake itself dying cannot be seen from inside; only the next successful run notices the gap.
  Main sees it as no hourly health line, but nothing alerts. Needs a main-side check.
- HackerOne structured scope (GraphQL) is Cloudflare-blocked; GitLab, Wordfence and Superdrug assets
  remain on mirrors with lag not yet measured.

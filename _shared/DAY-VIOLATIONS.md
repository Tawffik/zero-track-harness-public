# DAY-VIOLATIONS.md - attempt files worked on a day whose plan named other targets

One row per file, so a violation is recorded rather than invisible. These are not targets and they are not closes: the
day's plan named two targets, and the work below was done on a programme the plan did not name.

`scripts/day-scope.py` reads this file. A plan that names its two targets passes; an attempt file outside them must
appear here or the gate refuses. The rule keeps its meaning and a violation in the tree stops freezing every commit.

| programme | file | date | why it is a violation |
| --- | --- | --- | --- |
| vinted | `programmes/vinted/attempts/2026-12-12-anonymous-surface.md` (and 2 more of that date) | 2026-12-12 | worked on a day whose plan named Cloudinary and Aiven |
| soundcloud | `programmes/soundcloud/sessions/2026-12-12-soundcloud-dob-not-exposed.md` (and 1 more) | 2026-12-12 | worked on a day whose plan named Cloudinary and Aiven |
| doctolib | `programmes/doctolib/sessions/2026-12-12-doctolib-surface-and-transport.md` | 2026-12-12 | worked on a day whose plan named Cloudinary and Aiven |
| reddit | `programmes/reddit/sessions/2026-12-12-private-profile-listing-cross-account.md` | 2026-12-12 | worked on a day whose plan named Cloudinary and Aiven |
| tiktok | `programmes/tiktok/sessions/2026-12-12-unauth-surface-hand-pass.md` | 2026-12-12 | worked on a day whose plan named Cloudinary and Aiven |

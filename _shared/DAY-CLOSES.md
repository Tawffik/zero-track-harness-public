# DAY-CLOSES.md - the programmes closed during a day, with the moment they stopped being targets

One line per close, strict shape so `scripts/day-scope.py` can read it:

    - <ISO timestamp with offset> | <programme slug> | <why it closed>

The two-target rule stops hopping. A programme closed here stops being a target **from that moment**, not
retroactively from midnight: the attempt files written while it was open are the evidence that closed it, and they are
not violations of the day's plan. A programme that is open and not named in Part two still refuses.

- 2026-12-12T10:40+02:00 | zoho | four measured failures on Zoho Books today, recorded in `_shared/STATE.md`; the day's targets are Cloudinary and Aiven

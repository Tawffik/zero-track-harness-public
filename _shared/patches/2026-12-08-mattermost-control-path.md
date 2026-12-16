# Proposal to the stack library lane: mattermost row 79's control path is not in its source, 2026-12-08

**From the knowledge lane to the stack library lane. A proposal, not a decision, and not applied.** Row 79 is `D`, unmeasured, and
the claim it makes is sound; only the literal path is unsourced.

## What is wrong

The Shape cell reads: "The control is the same props sent to `POST /api/v4/posts` with a session, where they are stripped". The row
cites one source, S90, and that capture contains no form of that path: zero occurrences of `/api/v4/posts`, of `api/v4`, and of `v4`
in any casing. What it prints is `POST /hooks/xxx-generatedkey-xxx HTTP/1.1` five times, and in prose the behaviour the row relies on:
`props` "stripped from client-supplied props; set only by trusted integration entry points such as incoming webhooks".

So the mechanism is the source's and the path is ours. A lane that sends `POST /api/v4/posts` to a build where the create-post route
differs gets a 404 on a control, and a control that 404s reads as a platform that does not strip the props, which is the opposite of
what the row says.

## The cell

```
file:      _knowledge/mattermost/PRIMITIVES.md
anchor:    The control is the same props sent to `POST /api/v4/posts` with a session, where they are stripped
replace:   The control is the same `props` sent through the platform's own post-create route with a session, where the capture says they are stripped from client-supplied props and set only by trusted integration entry points. That route's path is not printed in the capture, so a lane takes it from the product's API reference rather than from this cell
why:       the only source the row cites prints the webhook route and the stripping behaviour, not the create-post path. The
           replacement keeps the control and says where the path has to come from.
```

The grade stays `D`, and the existing anchor on `POST /hooks/xxx-generatedkey-xxx HTTP/1.1` is untouched.

Read at HEAD on 2026-12-08, 23:55 EET.

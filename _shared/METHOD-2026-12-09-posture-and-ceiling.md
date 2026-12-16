# Method note, 2026-12-09: the posture paragraph, and pricing a target before digging

Two things from the Doctolib/Connect work that belong to every future target, not to one record.

## 1. The control is the finding

A status code is not a measurement. `401` on a list of routes proves nothing on its own, because a route that does not exist can also refuse you, and a proxy can answer for a host that is not listening. What turns "we got 401" into "there is an authorisation decision here" is a control path that does not exist, requested the same way, returning something else.

The shape to reuse, for every target's posture paragraph:

1. Name the set of routes from the client, not from guessing: read the application bundle or the API documentation, extract the distinct paths, and state the count and where they came from.
2. Send one unauthenticated request per route, paced, with the programme's required user-agent string if it has one.
3. Send the same request to a path that certainly does not exist, as the control.
4. Report the distribution: how many answered 401, how many 405, how many 404, and what the control answered.
5. State the conclusion in one sentence that the numbers support, and no more.

Worked example, this target: 30 paths extracted from a 3.49 MB bundle; 19 read routes returned 401 with an identical 44-byte body; 20 write routes returned 405; 2 returned 404; the control returned 404. Conclusion: the API exposes nothing to an unauthenticated client, and the 401s are authorisation decisions rather than route misses.

Two refinements worth carrying:

- A 405 on a write route is a method gate, not an authorisation decision. Do not count it as evidence that the route is protected, only that it exists and takes a different verb.
- The same rule applies to 403: a 403 can mean "no such route" on some stacks. Check the control before reading a 403 as protection.

## 2. Price the target before digging, and say the ceiling out loud

Before spending a day, establish what the target can actually pay, and state it plainly even when it argues against the target.

Worked example: the programme lists `*.siilo.com` at Medium (4,000 high / 20,000 critical) and `*.doctolib.(fr|de|it|com|net)` at Low (1,500 / 5,000). The application turned out not to be served from any siilo.com host: the web messenger is on connect-web.doctolib.com, the admin console on connect-admin.doctolib.com, and the siilo.com names redirect. So the Medium ceiling is only reachable on a siilo.com host, and the realistic one is the API host prod-nl-web.siilo.com. That sentence was worth more than the recon that followed it, because it decides whether the day is well spent.

The discipline: for each candidate asset, write down which grid row the finding would actually be reported against, not which row the target name suggests. Then say whether the work is still worth it.

## 3. Two shapes of "no", and neither is a finding

Both of these were learned the hard way on 2026-12-09, one in the morning and one in the evening, and they are the same mistake pointing in opposite directions.

**A blanket refusal is not protection.** The Doctolib push hosts answered 401 to the root and 401 to a path that certainly does not exist, with the same body and the same size. The refusal sits upstream of routing, so it tells us nothing about which routes exist or how they are protected. Counting it as "protected" in a posture table would invent an authorisation decision that was never observed.

**A root 404 is not an absent surface.** The PlayerAuctions API family answers 404 at the root, and an API root that 404s says only that the root is not a route. Reading it as "nothing here" would close a surface that was never measured.

The rule that covers both: the control decides what a status means, and where there is no distinguishable control answer, the honest record is "gate present, shape of the gate measured, surface behind it unmeasured". PlayerAuctions' seller-api is the second worked example: root, a control path and three plausible routes all answer `400 {"code":10001,"message":"Missing X-PA-TIMESTAMP header"}`, so the host requires a signed request before it routes anything, and route enumeration from an anonymous position is impossible rather than merely unsuccessful.

Third, a practical one: a 429 is our egress being throttled, not a gate. When fifty-five hosts are asked in a row and three answer 429, the correct response is to slow down, and those three are unmeasured, not refused.

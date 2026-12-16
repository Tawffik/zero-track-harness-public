# Patch: C35's payload is not in its source, and the shape is a header, 2026-12-08

Found while checking whether the five `D` rows with no stated reason were graded correctly. This one is not a reason
problem. The row's Shape cell states:

> `{"__proto__":{"twoFactorVerified":true}}` in the body of the protected route

The source it cites, X20, contains `twoFactorVerified` **zero times** and `X-2FA-Code: __proto__` **ten times**. The
technique in the writeup is a header value, not a JSON body: the code keeps pending codes in `const pendingCodes = {}` and
checks `if (pendingCodes[code])`, so the key `__proto__` resolves through `[[Get]]` to `Object.prototype` and the check
passes with no code ever issued.

I checked the live page as well as the stored capture, at the URL in the capture's own head
(https://whoareme.com/blog/cspt-account-takeover-2fa-bypass/, fetched 2026-12-08), because a capture can lose a code block
and that would have made this a capture defect rather than a row defect. The live page also has `twoFactorVerified` zero
times. The row's payload was not taken from its source.

**Why this matters more than a count.** A lane that trusts the cell sends a JSON body at the protected route. That body
does nothing to this check, so the lane sees a 400 or an unrelated 200, closes the class as a false negative, and records
that the prototype-chain 2FA bypass does not work on the target. The estate's own rule for this file is that where a source
gives no request shape the cell says so instead of inventing one; this cell did the opposite, and the invented part is the
part a lane sends.

The grade stays `D`, and the reason it is `D` is now in the Source cell: the capture prints the header value, the 200 and
the code, and no request line. Flipping it to `F` fails L5, because a header value is neither a method with a path nor a
payload the lint recognises. That is a limit of the lint's payload test, not of the row: a lane can send
`X-2FA-Code: __proto__` today. Whether header-only shapes should be `F` is a change to the lint's test and belongs to the
audit lane, not to this patch.

Read at HEAD on 2026-12-08, 23:20 EET. Not applied by the lane that wrote it.

```
file:      _knowledge/classes/PRIMITIVES.md
anchor:    `{"__proto__":{"twoFactorVerified":true}}` in the body of the protected route; `[[Get]]` walks the chain and the check passes. In the published chain a client-side path traversal is what reaches the route at all
replace:   the header shape below, with two anchors on fragments the capture prints verbatim.
why:       the payload in the cell is in no source the row cites, and the shape it describes is a different attack from the
           one the writeup documents.
```

```
file:      _knowledge/classes/PRIMITIVES.md
anchor:    | X20 O 2026-04-16 |
replace:   | X20 O 2026-04-16 - no request line in the capture: the source prints the header value, the 200 and the code that makes it work, and the route is reached through the CSPT chain |
why:       the grade was right and the reason was missing; five of the twenty-four D rows are in that state.
```

The replacement Shape cell:

> `X-2FA-Code: __proto__` on the route that verifies the second factor. The server keeps pending codes in
> `const pendingCodes = {}` and checks `if (pendingCodes[code])`, so the key `__proto__` resolves through `[[Get]]` to
> `Object.prototype` and the check passes with no code ever issued: the response is 200 with a session token. In the
> published chain a client-side path traversal is what reaches the route at all. The capture prints the header value, the
> 200 and the code that makes it work, and no request line, so this row is a header and a response rather than a sendable
> request [A: X20 "X-2FA-Code: __proto__" captures/x20-cspt-prototype-2fa.md] [A: X20 "Bypass X-2FA-Code: __proto__ → 200
> OK, accessToken issued." captures/x20-cspt-prototype-2fa.md]

Checked in a checkout with the real lint and the real capture for X20: anchors 128, resolving 96, L1 to L9 zero.

**The general check this suggests.** A row can cite a capture, pass L4 because one fragment is verbatim, and still state a
payload the capture never contained. The lint cannot see it: L4 checks the fragments the row chose. The only cheap test is
to take the payload a Shape cell states and grep the cited capture for it, which is what found this one. That is a job for
the audit lane, not a patch, and it is worth naming as a defect class rather than a one-off.

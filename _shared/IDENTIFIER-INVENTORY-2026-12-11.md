# What each repository holds of his, by identifier

Written 2026-12-11 by the words lane, at main's instruction: if any of these repositories ever goes public, this
is the list of what goes with it. It records identifiers only - handles, addresses, phone numbers. No credential
value appears here and none should ever be added.

**How it was produced.** Every blob reachable in every ref of each repository (heads, tags, `refs/pull/*/head`,
and unreachable objects), not the working tree. Each blob was matched against his known handles, his phone in
both forms, and the address shapes he uses. Addresses that are clearly placeholders in a doc (`YOURHANDLE@`,
`username+foobar@`) are counted separately from addresses that are his, and the Bugcrowd handle is matched as a
standalone token so that the HackerOne handle's own prefix does not count as it.

| Repository | Visibility | His handles | Phone | Addresses that are his |
| --- | --- | --- | --- | --- |
| `bounty-targets` | private, created 2026-12-05 | 4 | 2 | 22 |
| `agent-reference` | private, created 2026-11-29 | 4 | 1 | 5 |
| `owner-words` | private, created 2026-12-09 | 3 | 0 | 4 |
| `room` | private, created 2026-12-11 | 0 | 0 | 0 |
| `VulnRadar` | PUBLIC since 2026-09-20 | 0 | 0 | 0 |
| `BugBountyCI` | PUBLIC since 2026-12-08 | 1 | 0 | 1 |

## Per repository

### `bounty-targets`

Visibility: private, created 2026-12-05.

- HackerOne handle `tawfiksolimantawfik`, and the display name `0xtefa` beside it.
- Bugcrowd handle `tawfiksoliman`.
- Intigriti handle `0xtefasoliman`.
- Phone, in both forms he has written: `+201097482158`, `201097482158`.
- HackerOne alias addresses (4): `tawfiksolimantawfik+guest@wearehackerone.com`, `tawfiksolimantawfik+makeb@wearehackerone.com`, `tawfiksolimantawfik+org2@wearehackerone.com`, `tawfiksolimantawfik@wearehackerone.com`.
- Placeholders in the same shape, not his (6): `+x@wearehackerone.com`, `YOURHANDLE@wearehackerone.com`, `attacker@wearehackerone.com`, `h1username@wearehackerone.com`, `mail-forwarder@wearehackerone.com`, `username+foobar@wearehackerone.com`.
- Bugcrowd alias addresses (4): `+provmap3@bugcrowdninja.com`, `tawfiksoliman+account2@bugcrowdninja.com`, `tawfiksoliman+provmap@bugcrowdninja.com`, `tawfiksoliman@bugcrowdninja.com`.
- Placeholders in the same shape, not his (2): `forward-bot@bugcrowdninja.com`, `yourusername+account2@bugcrowdninja.com`.
- Gmail addresses (5): `tawfiksoleman77+h1cust1@gmail.com`, `tawfiksoleman77+h1cust2@gmail.com`, `tawfiksoleman77+h1staff@gmail.com`, `tawfiksoleman77+h1t2@gmail.com`, `tawfiksoleman77@gmail.com`.
- the second Gmail account and its aliases (9): `kerollussoleman2+chess@gmail.com`, `kerollussoleman2+hubstaff2@gmail.com`, `kerollussoleman2+hubstaff@gmail.com`, `kerollussoleman2+make2@gmail.com`, `kerollussoleman2+mc2@gmail.com`, `kerollussoleman2+nosuchaccount-hubstaff@gmail.com`, `kerollussoleman2.sc1@gmail.com`, `kerollussoleman2.sc2@gmail.com`, `kerollussoleman2@gmail.com`.

### `agent-reference`

Visibility: private, created 2026-11-29.

- HackerOne handle `tawfiksolimantawfik`, and the display name `0xtefa` beside it.
- Bugcrowd handle `tawfiksoliman`.
- Intigriti handle `0xtefasoliman`.
- Phone, in both forms he has written: `+201097482158`.
- HackerOne alias addresses (1): `tawfiksolimantawfik@wearehackerone.com`.
- Bugcrowd alias addresses (1): `tawfiksoliman@bugcrowdninja.com`.
- Gmail addresses (1): `tawfiksoleman77@gmail.com`.
- the second Gmail account and its aliases (2): `kerollussoleman2+make2@gmail.com`, `kerollussoleman2@gmail.com`.

### `owner-words`

Visibility: private, created 2026-12-09.

- Bugcrowd handle `tawfiksoliman`.
- Intigriti handle `0xtefasoliman`.
- Bugcrowd alias addresses (2): `tawfiksoliman+account2@bugcrowdninja.com`, `tawfiksoliman@bugcrowdninja.com`.
- Gmail addresses (1): `tawfiksoleman77@gmail.com`.
- the second Gmail account and its aliases (1): `kerollussoleman2@gmail.com`.

### `room`

Visibility: private, created 2026-12-11.

Holds none of his identifiers: no handle, no phone, no address of his appears in any ref.

### `VulnRadar`

Visibility: PUBLIC since 2026-09-20.

Holds none of his identifiers: no handle, no phone, no address of his appears in any ref.

### `BugBountyCI`

Visibility: PUBLIC since 2026-12-08.

- HackerOne handle `tawfiksolimantawfik`, and the display name `0xtefa` beside it.
- HackerOne alias addresses (1): `tawfiksolimantawfik@wearehackerone.com`.
- Placeholders in the same shape, not his (1): `handle@wearehackerone.com`.

## What this means for a public repository

`VulnRadar` is the only one of the six that is public, and it holds none of his identifiers. `BugBountyCI` is also
public and holds his HackerOne handle and one alias address, both of which are already in its public history and
cannot be removed by deleting the file. The other four are private, so for them this is an inventory rather than
a disclosure - but any of them made public would carry everything listed against it above.

The HackerOne handle and the address on it are his to decide about. Main put that question to him on 2026-12-11
and nothing here acts on it.

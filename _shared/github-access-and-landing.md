# ARTEFACT: the issue API is the landing path (convention)

**This issue is an artefact, not a work item.** It belongs in `_shared/` beside the repo conventions.

## Why this exists

Nothing can be pushed from the environment the lanes run in. Reproduced 2026-12-14:

- `git ls-remote https://github.com/Tawffik/bounty-targets` -> `could not read Username for 'https://github.com'`
- `gh auth status` -> `You are not logged into any GitHub hosts`
- `git ls-remote git@github.com:Tawffik/bounty-targets` -> `Permission denied (publickey)`

No `~/.gitconfig`, no `~/.git-credentials`, no `~/.netrc`, no `~/.ssh`, no `~/.config/gh`, no `GITHUB_TOKEN` or `GH_TOKEN`. The tool surface has twelve GitHub actions and none of them writes a file; `create-pull-request` needs a branch that a push would have to create first. The only write channel is the issue API.

So the issue API is the landing path **by name**, not by accident. Issues 19, 20 and 21 are already documents parked in the tracker, and 19 and 20 read like work items at a glance. That is what this convention fixes.

## The convention

1. **An issue that carries an artefact says so in its title.** Work items keep a plain title. Artefacts open with `ARTEFACT:` and then the path the file belongs at, then what it is. Example: `ARTEFACT: programmes/superdrug/02-findings/ - F11 submission draft`.
2. **The first line of the body names the repo path the artefact belongs at.** A lane with push access moves the file without reading the whole document.
3. **The body is the file, verbatim.** No commentary wrapped around it, so the artefact can be copied out without editing.
4. **When push access exists, move it and close the issue** with the commit hash in the closing comment. A closed artefact issue is the receipt that the tree caught up.
5. **Never put a credential in an artefact issue.** They live in the private credential repos named in `STATE.md`, and the tracker is not one of them.

## What is waiting on the queue

| Artefact | Where it belongs | State |
| --- | --- | --- |
| Superdrug walk ledger, 2026-12-14, sections 0 to 8 | `programmes/superdrug/` | landed as issue 21 |
| ICI PARIS XL closing note | `programmes/iciparisxl/CLOSING-NOTE.md` | local, md5 `c11fc0293d31551f544f83027515ddff` |
| F9 submission draft (superseded by the decision not to file) | `programmes/superdrug/02-findings/` | local |
| F11 submission draft, filing-ready | `programmes/superdrug/02-findings/` | local, md5 `a0725d68a7a464bb2914ce1125c6afcd` |
| Filing package F9/F11 | `programmes/superdrug/02-findings/` | local, md5 `705bd0cc7328c2b4a690714cefad7860` |
| The client-bundle-vs-host check | `_shared/` | landed as issue 17 |
| The unreferenced-path walk procedure | `_shared/` | landed as issue 16 |

## What would end the convention

A credential the box can use: `gh auth login` completed on a machine that can run the flow, with the config copied in, or a fine-grained token in the vault injected as an environment variable. Either one is the user's decision about which repository gets a long-lived writer, and neither is being asked for today.

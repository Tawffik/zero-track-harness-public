# Commits an agent wrote under his GitHub account, 2026-12-11

Written 2026-12-11 11:30 EET, so that whoever reads `git log` next is not surprised by his name on work he did not write.

Four commits landed today through the GitHub web editor. Each one is authored `Tawffik
<150173255+Tawffik@users.noreply.github.com>` and committed by `GitHub <noreply@github.com>`:

| commit | time | what it did |
| --- | --- | --- |
| `82a14eeba` | 11:24 | `record-claims`: a record that names another file is checked against it |
| `d021eff85` | 11:25 | his words: the three gates this page called suspended were restored five minutes later |
| `8a91f1710` | 11:25 | his words: the pointer carries a route to the moving half and its count |
| `10d7bfea3` | 11:26 | daily: the error log's home is a repository, not a lane's downloads directory |

**The work is his in the sense that it was done for him, and the name on it is his because the write path was the
signed-in web session.** A lane with no push credential has that route and no other. Nothing here is a claim about who
authorised the change: the authorisation was main's, on his instruction, as with every other commit in this tree.

**Why it is worth a line.** Two reasons, and the second is the one that bites.

1. A later lane reading `git log` sees his name on four commits he did not write, which is exactly the kind of
   quiet inaccuracy this estate has been caught by before.
2. A web-editor commit bypasses the whole push path: no branch, no review, no pre-push hook, no `message-claim`, no
   gate loop. Whatever the hook would have refused went out unchecked. That is not a hypothetical: `record-claims`,
   the subject of the first of these four commits, was a command nothing called, and its own commits could not have
   been checked by it.

**How to tell one apart.** The committer is `GitHub <noreply@github.com>` and the author is him. A commit he or a lane
pushed from a real clone has the same person as author and committer.

**State when this was written.** These four are the only commits today with that committer, out of 207. No other lane
was mid-edit in the web interface as far as the record shows: every branch on the remote is one the estate opened, and
there is no open pull request. The standing rule for a lane that finds itself without a credential is to hand the file
to a lane that has one, rather than to write it through the browser.

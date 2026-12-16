# COLLABORATION-ROUTE - how a lane's work reaches the repository

**What this is.** The one route a file takes from the lane that made it to the ref that holds it, and what a lane
does when that route is closed to it. It exists because "no push route" was being reported as a property of a
repository when it was really a property of the lane, and files were sitting on boxes while the count said clean.

**Who decided it.** main, 2026-12-12 08:06 EET, in these words: lanes never push; a lane hands its files and patches
to the closure lane, which applies them and reads them back at the pushed ref; a lane that cannot reach the closure
lane reports the file to main with its path and main routes it.

## The route

1. **A lane does not push.** Not to main, not to a branch, not to a fork. A lane that finds itself holding a token
   and a checkout still does not push: the route below is the route.
2. **The lane hands over the work.** The files, or a patch, plus the three things the closure lane needs to apply it
   without guessing: the repository, the base ref it was written against, and the commit message, first line
   naming the lane. A patch carries `Agent-written: true` as the last line of its message, like any other commit.
3. **The closure lane applies and reads back.** It applies the patch on the named base, pushes, and reads the file
   back from the remote at the pushed ref. The read-back is what makes the handover complete: an apply that was not
   read back is a claim, not a landing.
4. **The lane that wrote the file gets the ref.** The sha goes back to the lane, so the lane's own report can cite
   the ref rather than its local copy.

## When the route is closed

A lane that cannot reach the closure lane does not push, does not keep the file to itself, and does not call the
work done. It reports the file to main with its path on disk, the base ref, and the message it wants. Main routes it,
and the routing is recorded in the same place as any other handover.

A file sitting on a box with neither a push route nor a routing contract is the defect rule 6 names: GitHub is never
behind, and a lane's work that nobody can see is the same thing as work that was not done.

## What this file is not

It is not a permission to push, and it does not name who the closure lane is on any given day - the distribution
table does, and it changes. It does not cover a lane editing another lane's file: that goes through the same route
with both lanes named in the message.

## The check behind it

`scripts/repo-sync.py --check` fails a repository whose row in `_shared/REPOS.json` names no route, or names one
without the fact behind it. That check is the enforcement; this file is the procedure a lane reads before it needs it.

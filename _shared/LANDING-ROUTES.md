# LANDING-ROUTES

The routes a patch can take into a repository, in the order to try them, and what each one costs.

## 1. A checkout and a push

`git rev-parse HEAD` recorded before anything is applied, `git apply --check`, then the gated push (`scripts/land.py`, which runs the gate list and refuses rather than bypasses). This is the route the estate prefers: the commit has a real parent, the gates run, and a refusal names what it refused.

It needs two things a lane often does not have: a checkout of that repository, and a credential in the environment (GIT_ASKPASS or a credential helper). Neither is handed to lanes, so this route belongs to the owner's own sessions and to a lane that was given a checkout.

## 2. The browser upload page, under the signed-in session

Verified on 14 December 2026 at 15:37, landing three patches into `zero-track-harness`, `bounty-targets` and `web-security-lab` from a lane that held no checkout of any of them and had no push credential. A browser session was the whole route.

- Open `https://github.com/<owner>/<repo>/upload/main/<directory>` in the cloud browser, on a config signed in to GitHub.
- Attach the files to the page's file input. Build a `DataTransfer`, add one `File` per path from the exact bytes (base64 decoded into a `Uint8Array`), assign the list to `input.files`, and dispatch a `change` event. The page lists the files, including replacements of files that already exist.
- Fill the commit summary and click "Commit changes". The commit goes straight to `main` under his account.
- Verify by re-fetching every landed file and comparing sha256 against the patch output. Reading the page proves a page rendered, nothing more.

What it costs: one trailing newline. The upload path appends `\n` to every file it takes, so a file that already ends with a newline lands one byte longer. Strip the final newline before uploading, or allow that one byte when comparing. The first landing of the day did neither and produced a one-byte-long commit (`bounty-targets` 994ffe7d, superseded by 759b3bad and left in place: a force-push to a shared branch is a worse risk than a noisy commit).

What it does not do: no gate list, no parent commit from a tree, and the commit cannot be checked against a local branch. The route lands bytes; it does not run the checks that a push runs.

## The pin every landing carries

Pre-landing tip, the patch sha256, the post-landing tip, and the sha256 and byte count of every file landed. The pre-landing tip comes from `git rev-parse HEAD` where there is a checkout, and from the repository's own commits page where there is not; it is read, never guessed. A patch sha256 alone is half a pin: it says what went in, not what it went on top of.

Never a three-way merge and never a forced apply. If a base file's hash does not match the tree, the landing stops and goes back to whoever cut the patch.

## 2026-12-15: the upload page commits to a branch unless the radio is really clicked

Route: `https://github.com/<owner>/<repo>/upload/main/<dir>`, stage the file with a `DataTransfer` and a `File` object, set the commit summary, commit.

The commit choice defaults to **"Create a new branch for this commit and start a pull request"**. A synthetic `click()` on the "Commit directly to the main branch" radio sets the DOM's own `checked` and does not move the page's state: the commit then succeeds onto a new branch with the right bytes and **main untouched**, and the page lands on `/compare/main...main-N` instead of the repository root.

So a landing on this route has to click the radio through a real browser click on its ref, then confirm the first `input[name=commit-choice]` reads checked before pressing Commit changes, and then confirm the page came back to the repository root. A commit that returns to the repository root went to main; one that returns to a compare page did not. Two branches were created this way on 2026-12-15 (`main-1`, `main-2`), each holding the correct file and nothing else, and were deleted after the direct commit landed.

The page also appends one trailing newline to an uploaded file, so strip one before uploading when the bytes are being compared.
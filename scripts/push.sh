#!/bin/sh
# The push wrapper. Rewritten 2026-12-11 08:56.
#
# Why it exists: this environment sets GIT_CONFIG_PARAMETERS='core.hookspath'='/dev/null' on every git invocation, and that
# parameter overrides both the repo config and the global config. So the pre-push hook that runs message-claim is disabled
# by the environment unless the hooks path is named on the command line. This wrapper names it.
#
# Why it refuses now. Until this rewrite it named `$common/hooks` and pushed anyway when that directory held no pre-push:
# the hook lives in `.githooks/` and had never been installed into `.git/hooks`. The push went out ungated and this script
# printed "pre-push: message-claim passed" regardless, because it printed that line whenever `git push` returned 0. A pass
# line that prints when nothing ran is worse than no gate at all, because everything downstream believes it. Four pushes on
# 2026-12-11 went out that way (`_shared/FAILURE-LOG.md`, row of that date).
#
# So: find a hooks directory that actually holds an executable pre-push, or refuse and name both paths. The pass line is
# printed only after a push that went through such a directory.
#
# One-time install in a fresh clone:   sh scripts/install-hooks.sh
set -u

root=$(git rev-parse --show-toplevel 2>/dev/null) || { echo "push refused: not in a git work tree" >&2; exit 3; }
common=$(git rev-parse --git-common-dir 2>/dev/null)
[ -n "$common" ] || common=".git"
case "$common" in /*) ;; *) common="$root/$common" ;; esac

hook=""
for candidate in "$common/hooks" "$root/.githooks"; do
    if [ -x "$candidate/pre-push" ]; then hook="$candidate"; break; fi
done

if [ -z "$hook" ]; then
    echo "push refused: no executable pre-push hook, so no gate would run. Nothing was pushed." >&2
    echo "  looked in: $common/hooks/pre-push" >&2
    echo "            $root/.githooks/pre-push" >&2
    echo "  install it once per clone:  sh scripts/install-hooks.sh" >&2
    exit 3
fi

git -c core.hooksPath="$hook" push "$@"
status=$?
if [ "$status" -eq 0 ]; then
    echo "pre-push: message-claim passed $(git rev-parse --short HEAD) (hooks: $hook)"
fi
exit $status

#!/bin/sh
# Install the pre-push hook into this clone, where git will find it even when the environment forces core.hooksPath.
#
# `.githooks/pre-push` is the hook and it is committed, so every clone has the source. What a clone does not have is that
# hook in the directory git reads hooks from: `core.hooksPath` is `/dev/null` here (GIT_CONFIG_PARAMETERS), and
# `$GIT_DIR/hooks` holds only the sample files until something puts the real hook there. `scripts/push.sh` refuses to push
# when it cannot find one, which is the point: a pass line that prints when nothing ran is worse than no gate.
#
# Run once per clone:   sh scripts/install-hooks.sh
# Verify:               git rev-parse --git-path hooks   # then look for pre-push in it
set -u

root=$(git rev-parse --show-toplevel 2>/dev/null) || { echo "install-hooks: not in a git work tree" >&2; exit 1; }
src="$root/.githooks/pre-push"
[ -f "$src" ] || { echo "install-hooks: missing $src" >&2; exit 1; }

common=$(git rev-parse --git-common-dir 2>/dev/null)
[ -n "$common" ] || common=".git"
case "$common" in /*) ;; *) common="$root/$common" ;; esac

dest="$common/hooks/pre-push"
mkdir -p "$common/hooks" || exit 1
cp "$src" "$dest" && chmod +x "$dest" || { echo "install-hooks: could not install $dest" >&2; exit 1; }

# Belt and braces: a repo that honours its own config also finds the hook without the copy above.
git -C "$root" config core.hooksPath .githooks 2>/dev/null || true

echo "install-hooks: installed $dest"
echo "install-hooks: core.hooksPath set to .githooks in $root/.git/config where the environment allows it"
echo "install-hooks: scripts/push.sh will now find the hook and the gate will run before every push"

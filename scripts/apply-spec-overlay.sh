#!/bin/bash
# Usage: scripts/apply-spec-overlay.sh <package dir> <spec file>
# Our own changes to a spec we follow from upstream (negativo17, Fedora, Rawhide) live in <package dir>/spec-overlay.diff,
# a unified diff (the file is called "spec" in it, as in --- a/spec +++ b/spec) of the upstream spec (as the follower fetched it, before any of our edits) against the spec we want.
# After a follower has put the new upstream spec in place, this applies the diff to it, so the follow still works and our
# changes stay. The diff has to apply exactly, with no fuzz: if upstream changed the lines around ours, this fails, the
# follower stops before it touches the package, and someone looks at the overlay. Keep the overlay off the Release line and
# the changelog (the followers write both). No overlay file: nothing to do.
# Exit status: 0 applied or none, 1 the overlay no longer applies.
set -euo pipefail
dir=${1:?package directory}
spec=${2:?spec file}
overlay=$(realpath -m "$dir/spec-overlay.diff")
[ -f "$overlay" ] || exit 0
# git apply wants no repository for this and takes no fuzz; the file is called "spec" inside the diff
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
cp "$spec" "$work/spec"
if ! (cd "$work" && git apply --unsafe-paths -p1 --check "$overlay" 2>"$work/why"); then
    echo "$(basename "$dir"): upstream's spec changed where $overlay applies; update the overlay" >&2
    cat "$work/why" >&2
    exit 1
fi
(cd "$work" && git apply --unsafe-paths -p1 "$overlay")
cp "$work/spec" "$spec"

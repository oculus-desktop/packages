#!/bin/bash
# Usage: scripts/follow-upstream-release.sh <name>
# Moves specs/oculus-<name>/oculus-<name>.spec to the latest release of the GitHub repository named in that directory's
# UPSTREAM file. The spec keeps `%global tag`, `%global commit` and one `%global <submodule>_commit` per git submodule.
# A package built from a release download instead has `%global asset` (the file's name, @VERSION@ standing for the
# version) and `%global sha256`, filled from the digest GitHub records for that file.
# Pre-releases and drafts don't count (GitHub's "latest release"). Needs gh. Changes nothing when already there.
set -euo pipefail
name=${1:?package name, e.g. zypak}
[[ $name =~ ^[a-z0-9-]+$ ]] || { echo "refusing odd name: $name" >&2; exit 1; }
cd "$(dirname "$0")/.."
dir=specs/oculus-$name
spec=$dir/oculus-$name.spec
repo=$(cat "$dir/UPSTREAM")

tag=$(gh api "repos/$repo/releases/latest" --jq .tag_name)
# Everything upstream names ends up in a spec file, so it has to look like what it claims to be
[[ $tag =~ ^v?[0-9]+(\.[0-9]+)+$ ]] || { echo "refusing odd release tag: $tag" >&2; exit 1; }
current=$(sed -n 's/^%global tag //p' "$spec")
if [ "$tag" = "$current" ]; then echo "$name already at $tag"; exit 0; fi

sha() {
    [[ $1 =~ ^[0-9a-f]{40}$ ]] || { echo "not a commit: $1" >&2; exit 1; }
    echo "$1"
}
commit=$(sha "$(gh api "repos/$repo/commits/$tag" --jq .sha)")
declare -A submodules=()
for sub in $(sed -n 's/^%global \([a-z0-9]*\)_commit .*/\1/p' "$spec"); do
    # The submodule's path is its name unless the spec says otherwise: `# submodule-path: <name> <path>`
    path=$(sed -n "s/^# submodule-path: $sub //p" "$spec"); path=${path:-$sub}
    [[ $path =~ ^[A-Za-z0-9_./-]+$ ]] || { echo "refusing odd submodule path: $path" >&2; exit 1; }
    submodules[$sub]=$(sha "$(gh api "repos/$repo/contents/$path?ref=$commit" --jq 'select(.type == "submodule") | .sha')")
done

version=${tag#v}
asset=$(sed -n 's/^%global asset //p' "$spec")
if [ -n "$asset" ]; then
    asset=${asset//@VERSION@/$version}
    [[ $asset =~ ^[A-Za-z0-9._-]+$ ]] || { echo "refusing odd asset name: $asset" >&2; exit 1; }
    digest=$(gh api "repos/$repo/releases/tags/$tag" --jq ".assets[] | select(.name == \"$asset\") | .digest")
    [[ $digest =~ ^sha256:[0-9a-f]{64}$ ]] || { echo "no SHA-256 for $asset in release $tag" >&2; exit 1; }
fi
echo "$name: $current -> $tag"
sed -i -e "s/^%global tag .*/%global tag $tag/" -e "s/^%global commit .*/%global commit $commit/" \
    -e "s/^Version:.*/Version:        $version/" -e "s/^Release:.*/Release:        1.oculus1%{?dist}/" "$spec"
[ -z "$asset" ] || sed -i "s/^%global sha256 .*/%global sha256 ${digest#sha256:}/" "$spec"
for sub in "${!submodules[@]}"; do
    sed -i "s/^%global ${sub}_commit .*/%global ${sub}_commit ${submodules[$sub]}/" "$spec"
done
entry="* $(LC_ALL=C date -u '+%a %b %d %Y') Oculus Desktop <noreply@oculus-desktop.invalid> - $version-1.oculus1"
sed -i "/^%changelog/a $entry\\n- Follow upstream release $tag\\n" "$spec"

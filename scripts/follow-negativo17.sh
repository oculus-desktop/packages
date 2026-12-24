#!/bin/bash
# Usage: scripts/follow-negativo17.sh <name>
# For a package we rebuild from negativo17's GitHub repo (specs/oculus-<name>/NEGATIVO17), replaces the spec and the
# files next to it with the current ones of that repo's Fedora branch. We build these ourselves so that no build and no
# image depends on negativo17.org being up; the sources they download come from NVIDIA (FETCH marker), not from there.
#   specs/oculus-<name>/NEGATIVO17:   repo=nvidia-driver-selinux     (github.com/negativo17/<repo>)
#                                     commit=<last commit followed>  (written by this script, for audit)
# The branch is fedora-$FEDORA_VERSION (default 45). The spec keeps its own Name (nvidia-driver-selinux, not
# oculus-...): other packages require it by that name. Our oculus-*.patch and build-*.patch files are kept and are
# applied by a Patch line the overlay adds; spec-overlay.diff holds our changes to their spec (scripts/apply-spec-overlay.sh).
# Never downgrades. Needs curl, tar and rpm.
# Exit status: 0 updated or already current, 1 anything else.
set -euo pipefail
name=${1:?package name, e.g. libcublas}
[[ $name =~ ^[a-z0-9-]+$ ]] || { echo "refusing odd name: $name" >&2; exit 1; }
here=$(cd "$(dirname "$0")/.." && pwd)
dir=${SPECS_DIR:-$here/specs}/oculus-$name
repo=$(sed -n 's/^repo=//p' "$dir/NEGATIVO17")
[[ $repo =~ ^[A-Za-z0-9._-]+$ ]] || { echo "refusing odd repo name: $repo" >&2; exit 1; }
branch=fedora-${FEDORA_VERSION:-45}
spec=$dir/oculus-$name.spec

tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
curl -fsSL --retry 3 -o "$tmp/src.tar.gz" "https://codeload.github.com/negativo17/$repo/tar.gz/refs/heads/$branch"
commit=$(curl -fsSL --retry 3 ${GH_TOKEN:+-H "Authorization: Bearer $GH_TOKEN"} -H 'Accept: application/vnd.github.sha' \
    "https://api.github.com/repos/negativo17/$repo/commits/$branch")
[[ $commit =~ ^[0-9a-f]{40}$ ]] || { echo "cannot read the commit of $repo $branch" >&2; exit 1; }
mkdir "$tmp/new"
tar -xzf "$tmp/src.tar.gz" -C "$tmp/new" --strip-components=1 --no-same-owner --no-same-permissions
# Regular files only: nothing from a third party may place a link or a device in our tree
[ -z "$(find "$tmp/new" ! -type f ! -type d)" ] || { echo "$repo: the archive holds links or special files" >&2; exit 1; }
rm -rf "$tmp/new/.git" "$tmp/new/.github"; rm -f "$tmp/new/.gitignore"
[ -f "$tmp/new/$repo.spec" ] || { echo "$repo has no $repo.spec on $branch" >&2; exit 1; }

safe='^[A-Za-z0-9._~^+]+$'
theirs=$(sed -n 's/^Version:[[:space:]]*//p' "$tmp/new/$repo.spec" | head -1)
[[ $theirs =~ $safe ]] || { echo "cannot read the version of $repo" >&2; exit 1; }
if [ -f "$spec" ]; then
    ours=$(sed -n 's/^Version:[[:space:]]*//p' "$spec" | head -1)
    [[ $ours =~ $safe ]] || { echo "cannot read the version in $spec" >&2; exit 1; }
    if [ "$(rpm --eval "%{lua:print(rpm.vercmp('$theirs', '$ours'))}")" = -1 ]; then
        echo "$name: negativo17 has $theirs, older than ours ($ours); keeping ours"; exit 0
    fi
fi

# Our changes to their spec (spec-overlay.diff, see scripts/apply-spec-overlay.sh) go on before anything in the tree is
# replaced, so an overlay that no longer applies stops the follow with the package untouched
"$here/scripts/apply-spec-overlay.sh" "$dir" "$tmp/new/$repo.spec"

# Replace what came from them last time, keep our markers and patches
find "$dir" -maxdepth 1 -type f ! -name NEGATIVO17 ! -name REBUILD ! -name FETCH ! -name spec-overlay.diff ! -name 'oculus-*.patch' ! -name 'build-*.patch' -delete
mkdir -p "$dir"
cp -a "$tmp/new/." "$dir/"
mv "$dir/$repo.spec" "$spec"
touch "$dir/REBUILD"   # sources that are files sit in this directory
if grep -qE '^Source[0-9]*:.*://' "$spec"; then touch "$dir/FETCH"; else rm -f "$dir/FETCH"; fi   # the NVIDIA tarballs are downloaded
printf 'repo=%s\ncommit=%s\n' "$repo" "$commit" > "$dir/NEGATIVO17"
echo "$name: negativo17/$repo $branch at $commit (version $theirs)"

#!/bin/bash
# Usage: scripts/fetch-specs.sh <dest>
# A component with no directory under specs/ keeps its spec in its own repository (oculus-<component>.spec at the root).
# This puts those specs, as of the tag in components.tsv, under <dest>/oculus-<component>/ for the scripts that read
# every spec. OCULUS_SOURCES=<dir> takes them from clones there (oculus-<repo>/), to try a tag that is not pushed yet.
set -euo pipefail
dest=${1:?destination directory}
here=$(cd "$(dirname "$0")/.." && pwd)
rm -rf "$dest"; mkdir -p "$dest"
while IFS=$'\t' read -r name version tag repo; do
    [ -n "$name" ] && [[ $name != \#* ]] || continue
    [ ! -d "$here/specs/oculus-$name" ] || continue
    grep -qxF -- "$name" "$here/build-order.txt" || continue
    repo=oculus-${repo:-$name} tag=${tag:-$version}
    mkdir -p "$dest/oculus-$name"
    out=$dest/oculus-$name/oculus-$name.spec
    if [ -n "${OCULUS_SOURCES:-}" ] && [ -d "$OCULUS_SOURCES/$repo" ]; then
        git -C "$OCULUS_SOURCES/$repo" show "refs/tags/$tag:oculus-$name.spec" > "$out"
    else
        curl -sfL --retry 4 --retry-delay 5 --retry-all-errors \
            "https://raw.githubusercontent.com/oculus-desktop/$repo/refs/tags/$tag/oculus-$name.spec" -o "$out" \
            || { echo "can't get oculus-$name.spec from $repo at $tag" >&2; exit 1; }
    fi
done < "$here/components.tsv"

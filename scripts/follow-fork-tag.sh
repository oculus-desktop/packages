#!/bin/bash
# Usage: scripts/follow-fork-tag.sh oculus-<repo>
# Moves components.tsv and the spec of every component built from that fork to the fork's newest
# <version>-oculus.<N> tag. Used by the repository_dispatch (upstream-fork-updated) build so a new fork
# release flows into pantheon-repo without a manual edit here. Needs gh with read access to the fork.
set -euo pipefail
repo=${1:?fork repo name, e.g. oculus-installer}
[[ $repo =~ ^oculus-[a-z0-9-]+$ ]] || { echo "refusing odd repo name: $repo" >&2; exit 1; }
cd "$(dirname "$0")/.."

tag=$(gh api "repos/oculus-desktop/$repo/tags" --paginate --jq '.[].name' | grep -E -- '-oculus\.[0-9]+$' | sort -V | tail -1 || true)
if [ -z "$tag" ]; then echo "no *-oculus.N tag on $repo, nothing to follow"; exit 0; fi
ver=${tag%-oculus.*}
short=${repo#oculus-}

changed=0
while IFS=$'\t' read -r name v t r; do
  [ -n "$name" ] || continue
  fork=${r:-$name}
  [ "$fork" = "$short" ] || continue
  current=${t:-$v}
  if [ "$current" = "$tag" ]; then echo "$name already at $tag"; continue; fi
  echo "$name: $current -> $tag"
  spec=specs/oculus-$name/oculus-$name.spec
  awk -F'\t' -v OFS='\t' -v n="$name" -v v="$ver" -v t="$tag" '$1==n { $2=v; $3=t } { print }' components.tsv > components.tsv.new
  mv components.tsv.new components.tsv
  # Only the source lines change; changelog history keeps the old tags
  sed -i -e "/^Source0:/s/$current/$tag/g" -e "/^%autosetup/s/$current/$tag/g" -e "s/^Version:.*/Version:        $ver/" "$spec"
  sed -i -E "s/^\| $name \| [^|]*\| [^|]*\|/| $name | $ver | $tag |/" COMPONENTS.md
  changed=1
done < components.tsv

[ "$changed" = 0 ] || echo "components.tsv, specs and COMPONENTS.md updated"

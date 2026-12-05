#!/bin/bash
# Usage: scripts/follow-fork-tag.sh oculus-<repo>
# Moves components.tsv and the spec of every component built from that fork to the fork's newest
# Oculus tag: <oculus-version>-<N> (27.0-1, the Oculus Desktop scheme) or the older <version>-oculus.<N>. Used by the repository_dispatch (upstream-fork-updated) build so a new fork
# release flows into pantheon-repo without a manual edit here. Needs gh with read access to the fork.
set -euo pipefail
repo=${1:?fork repo name, e.g. oculus-installer}
[[ $repo =~ ^oculus-[a-z0-9-]+$ ]] || { echo "refusing odd repo name: $repo" >&2; exit 1; }
cd "$(dirname "$0")/.."

tag=$(gh api "repos/oculus-desktop/$repo/tags" --paginate --jq '.[].name' | grep -E -- '(^[0-9]+\.[0-9]+-[0-9]+|-oculus\.[0-9]+)$' | sort -V | tail -1 || true)
if [ -z "$tag" ]; then echo "no Oculus tag (27.0-N or *-oculus.N) on $repo, nothing to follow"; exit 0; fi
rel=""
if [[ $tag =~ ^([0-9]+\.[0-9]+)-([0-9]+)$ ]]; then ver=${BASH_REMATCH[1]}; rel=${BASH_REMATCH[2]}; else ver=${tag%-oculus.*}; fi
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
  awk -F'\t' -v OFS='\t' -v n="$name" -v v="$ver" -v t="$tag" -v r="$rel" '$1==n { if (r == "") $2=v; $3=t } { print }' components.tsv > components.tsv.new
  mv components.tsv.new components.tsv
  # Only the source lines change; changelog history keeps the old tags
  sed -i -e "/^Source0:/s/$current/$tag/g" -e "/^%autosetup/s/$current/$tag/g" -e "s/^Version:.*/Version:        $ver/" "$spec"
  # 27.0-N: the tag's N is the package release (the upstream base stays in %upstream_version and upstream-bases.tsv)
  [ -z "$rel" ] || sed -i -e "s/^Release:\([[:space:]]*\)[0-9][0-9]*/Release:\1$rel/" "$spec"
  if [ -z "$rel" ]; then sed -i -E "s/^\| $name \| [^|]*\| [^|]*\|/| $name | $ver | $tag |/" COMPONENTS.md
  else sed -i -E "s/^(\| $name \| [^|]*\| )[^|]*\|/\1$tag |/" COMPONENTS.md; fi
  changed=1
done < components.tsv

[ "$changed" = 0 ] || echo "components.tsv, specs and COMPONENTS.md updated"

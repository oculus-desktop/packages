#!/bin/bash
# Usage: scripts/record-upstream-bases.sh
# Writes upstream-bases.tsv: for every component derived from an upstream repo, the upstream commit its
# tag is based on (the merge base of the tag and the upstream branch it follows: the default branch unless
# listed in BRANCH). Makes it auditable which upstream state each oculus-* release ships. Needs gh with read access.
# Re-run after tagging components.
set -euo pipefail
cd "$(dirname "$0")/.."
out=upstream-bases.tsv
# Components built from an upstream maintenance branch; against the default branch they would show an old branch point
declare -A BRANCH=([granite7]=granite-7 [granite6]=master)
# Repos derived from upstream that GitHub does not link to their upstream (no parent, and no cross-repository compare)
declare -A UNLINKED=([feedback]=elementary/feedback [online-accounts]=GNOME/gnome-online-accounts)
printf 'component\ttag\tupstream repo\tupstream base commit\tcommit date\n' > "$out.new"
while IFS=$'\t' read -r name ver tag repo; do
  [ -n "$name" ] || continue
  component=${repo:-$name}; tag=${tag:-$ver}
  if [ -n "${UNLINKED[$component]:-}" ]; then
    # The base is the newest commit of the tag that upstream also has
    parent=${UNLINKED[$component]}; mb=$'?\t?'
    for sha in $(gh api "repos/oculus-desktop/oculus-$component/commits?sha=$tag&per_page=100" --jq '.[].sha'); do
      if found=$(gh api "repos/$parent/commits/$sha" --jq '"\(.sha)\t\(.commit.committer.date[:10])"' 2>/dev/null); then mb=$found; break; fi
    done
    printf '%s\t%s\t%s\t%s\n' "$name" "$tag" "$parent" "$mb" >> "$out.new"; continue
  fi
  parent=$(gh api "repos/oculus-desktop/oculus-$component" --jq '.parent.full_name // empty' 2>/dev/null || true)
  [ -n "$parent" ] || { printf '%s\t%s\t-\t-\t-\n' "$name" "$tag" >> "$out.new"; continue; }
  ub=${BRANCH[$name]:-$(gh api "repos/$parent" --jq .default_branch)}
  mb=$(gh api "repos/$parent/compare/$ub...oculus-desktop:$tag" --jq '.merge_base_commit | "\(.sha)\t\(.commit.committer.date[:10])"' 2>/dev/null || echo -e "?\t?")
  printf '%s\t%s\t%s\t%s\n' "$name" "$tag" "$parent" "$mb" >> "$out.new"
done < components.tsv
mv "$out.new" "$out"
echo "wrote $out ($(($(wc -l < "$out") - 1)) components)"

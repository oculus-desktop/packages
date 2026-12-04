#!/bin/bash
# Usage: scripts/record-upstream-bases.sh
# Writes upstream-bases.tsv: for every component built from a fork of an upstream repo, the upstream commit its
# fork tag is based on (the merge base of the tag and the upstream default branch). Makes it auditable which
# upstream state each oculus-* release ships. Needs gh with read access. Re-run after tagging forks.
set -euo pipefail
cd "$(dirname "$0")/.."
out=upstream-bases.tsv
printf 'component\tfork tag\tupstream repo\tupstream base commit\tcommit date\n' > "$out.new"
while IFS=$'\t' read -r name ver tag repo; do
  [ -n "$name" ] || continue
  fork=${repo:-$name}; tag=${tag:-$ver}
  parent=$(gh api "repos/oculus-desktop/oculus-$fork" --jq '.parent.full_name // empty' 2>/dev/null || true)
  [ -n "$parent" ] || { printf '%s\t%s\t-\t-\t-\n' "$name" "$tag" >> "$out.new"; continue; }
  ub=$(gh api "repos/$parent" --jq .default_branch)
  mb=$(gh api "repos/$parent/compare/$ub...oculus-desktop:$tag" --jq '.merge_base_commit | "\(.sha)\t\(.commit.committer.date[:10])"' 2>/dev/null || echo -e "?\t?")
  printf '%s\t%s\t%s\t%s\n' "$name" "$tag" "$parent" "$mb" >> "$out.new"
done < components.tsv
mv "$out.new" "$out"
echo "wrote $out ($(($(wc -l < "$out") - 1)) components)"

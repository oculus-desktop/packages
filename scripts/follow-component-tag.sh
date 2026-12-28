#!/bin/bash
# Usage: scripts/follow-component-tag.sh [oculus-<repo>]
# Moves components.tsv and the spec of every component (or of those built from that repository) to the repository's newest
# Oculus tag, 27.0-<N>. A tag is taken only when its commit passed that repository's Test workflow and it follows from the
# tag packaged now. Used by the build-rpms workflow, so a green commit on a component's main flows into pantheon-repo.
# Needs gh and network access to the repositories.
#
# A component with no directory under specs/ keeps its spec in its own repository: only components.tsv moves. granite*
# share a repository and keep their library series, so each takes only tags of its own series (components.tsv, column 2).
# pantheon-wayland is moved by hand.
set -euo pipefail
only=${1:-}
[[ -z $only || $only =~ ^oculus-[a-z0-9-]+$ ]] || { echo "refusing odd repo name: $only" >&2; exit 1; }
cd "$(dirname "$0")/.."
pattern='^[0-9]+(\.[0-9]+)+-[0-9]+$'

# green <repo> <commit>: did the Test workflow pass for it on a push or a run by hand?
green() {
  local n
  n=$(gh api "repos/oculus-desktop/$1/actions/workflows/test.yml/runs?head_sha=$2&status=success" \
        --jq "[.workflow_runs[] | select((.event == \"push\" or .event == \"workflow_dispatch\")
              and .head_repository.full_name == \"oculus-desktop/$1\")] | length" 2>/dev/null) || return 1
  [ "$n" -gt 0 ]
}

changed=0
while IFS=$'\t' read -r name v t r; do
  [ -n "$name" ] && [[ $name != \#* ]] || continue
  case $name in pantheon-wayland) continue ;; esac
  series=; case $name in granite*) series=$v ;; esac
  repo=oculus-${r:-$name}
  [ -z "$only" ] || [ "$repo" = "$only" ] || continue
  spec=specs/oculus-$name/oculus-$name.spec
  [ -f "$spec" ] || [ ! -d "${spec%/*}" ] || continue
  # The spec says what is packaged: components.tsv can lag behind it
  current=
  [ ! -f "$spec" ] || current=$(sed -n 's|^Source0:.*/archive/refs/tags/\([^ #]*\)\.tar\.gz.*|\1|p' "$spec" | head -1)
  if [ -z "$current" ] || [[ $current == *%* ]]; then current=${t:-$v}; fi

  # "<tag> <commit>", newest first; a peeled "^{}" line (an annotated tag's commit) replaces the tag object's
  refs=$(git ls-remote --tags "https://github.com/oculus-desktop/$repo" 2>/dev/null) \
    || { echo "warning: can't list the tags of $repo" >&2; continue; }
  tags=$(awk '{ name = $2; sub("^refs/tags/", "", name); peeled = sub("\\^\\{\\}$", "", name)
                if (peeled || !(name in sha)) sha[name] = $1 } END { for (n in sha) print n, sha[n] }' <<<"$refs" \
         | grep -E '^[0-9]+(\.[0-9]+)+-[0-9]+ ' | sort -rV || true)
  [ -z "$series" ] || tags=$(grep -E "^${series//./\\.}-" <<<"$tags" || true)

  tag=
  while read -r candidate sha; do
    [ -n "$candidate" ] || continue
    [ "$candidate" != "$current" ] || break
    if [[ $current =~ $pattern ]] && [ "$(printf '%s\n%s\n' "$candidate" "$current" | sort -V | tail -1)" = "$current" ]; then break; fi
    if green "$repo" "$sha"; then tag=$candidate; break; fi
  done <<<"$tags"
  [ -n "$tag" ] || continue

  compare=$(gh api "repos/oculus-desktop/$repo/compare/$current...$tag") \
    || { echo "warning: can't compare $current with $tag on $repo" >&2; continue; }
  if [ "$(jq -r .status <<<"$compare")" != ahead ]; then
    echo "warning: $name: $tag does not follow from $current, left alone" >&2
    continue
  fi

  echo "$name: $current -> $tag"
  ver=${tag%-*} rel=${tag##*-}
  awk -F'\t' -v OFS='\t' -v n="$name" -v v="$ver" -v t="$tag" '$1==n { $2=v; $3=t } { print }' components.tsv > components.tsv.new
  # column 2 is the upstream version for components from elementary: keep it
  awk -F'\t' -v OFS='\t' -v n="$name" -v old="$v" '$1==n { $2=old } { print }' components.tsv.new > components.tsv
  rm components.tsv.new
  sed -i -E "s/^(\| $name \| [^|]*\| )[^|]*\|/\1$tag |/" COMPONENTS.md
  changed=1
  [ -f "$spec" ] || continue
  # Only the source lines change; changelog history keeps the old tags
  sed -i -e "/^Source0:/s/$current/$tag/g" -e "/^%autosetup/s/$current/$tag/g" \
    -e "s/^Version:.*/Version:        $ver/" -e "s/^Release:\([[:space:]]*\)[0-9][0-9]*/Release:\1$rel/" "$spec"
  # What changed, from the commit subjects. % would be read as an rpm macro.
  { echo "* $(LC_ALL=C date '+%a %b %d %Y') Oculus Desktop <noreply@oculus-desktop.invalid> - $tag"
    jq -r '.commits | reverse | .[:20][] | "- " + (.commit.message | split("\n")[0] | gsub("%"; "%%"))' <<<"$compare"
    echo; } > changelog.new
  sed -i '/^%changelog/r changelog.new' "$spec"
  rm changelog.new
done < components.tsv

[ "$changed" = 0 ] || echo "components.tsv, specs and COMPONENTS.md updated"

#!/bin/bash
# Rewrite lanes.deps: which of our own packages each package builds against. Needs a repo of built RPMs (a repo directory,
# for example the published pantheon-repo or the output of scripts/local-build.sh). Usage: scripts/gen-lane-deps.sh <repo-dir>...
set -eu
here=$(cd "$(dirname "$0")/.." && pwd)
args=(); i=0; for r in "$@"; do args+=(-v "$(cd "$r" && pwd)":/repos/$i:ro,Z); i=$((i+1)); done
[ $i -gt 0 ] || { echo "usage: gen-lane-deps.sh <repo-dir>..." >&2; exit 2; }
bash "$here/scripts/fetch-specs.sh" "$here/.specs"
{ echo "# Build-time dependencies between our own packages (component: components it builds against), from the last full build."
  echo "# Refresh with scripts/gen-lane-deps.sh. scripts/lint-lanes.py checks lanes.tsv against it; only earlier packages in build-order.txt count, as in local-build.sh."
  podman run --rm --cgroups=disabled -v "$here":/pk:ro,Z "${args[@]}" quay.io/fedora/fedora:45 bash -euc '
    dnf -y -q install rpm-build rpmautospec-rpm-macros dnf5-plugins createrepo_c >/dev/null 2>&1
    mkdir /all; for d in /repos/*; do cp -al $d/*.rpm /all/ 2>/dev/null || cp $d/*.rpm /all/; done; createrepo_c /all >/dev/null
    printf "[all]\nname=all\nbaseurl=file:///all\nenabled=1\ngpgcheck=0\npriority=1\n" > /etc/yum.repos.d/all.repo
    declare -A comp
    for s in /pk/specs/*/*.spec /pk/.specs/*/*.spec; do d=${s%/*}; comp[$(rpmspec -q --srpm --qf "%{name}" "$s" 2>/dev/null)]=${d##*/oculus-}; done
    while read -r n; do
      [ -z "$n" ] && continue
      spec=$(ls /pk/specs/oculus-$n/*.spec /pk/.specs/oculus-$n/*.spec 2>/dev/null | head -1)
      reqs=$(rpmspec -q --buildrequires "$spec" 2>/dev/null | paste -sd,)
      [ -n "$reqs" ] || { echo "$n:"; continue; }
      deps=$(dnf -q repoquery --repo=all --whatprovides "$reqs" --qf "%{sourcerpm}\n" 2>/dev/null | sed -E "s/-[^-]+-[^-]+\.(no)?src\.rpm$//" | sort -u | while read -r src; do c=${comp[$src]:-}; [ -n "$c" ] && [ "$c" != "$n" ] && echo "$c"; done | sort -u | paste -sd" ")
      echo "$n: $deps"
    done < /pk/build-order.txt'
} > "$here/lanes.deps.new"
mv "$here/lanes.deps.new" "$here/lanes.deps"; python3 "$here/scripts/lint-lanes.py"

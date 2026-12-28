#!/bin/bash
# Remove RPMs from a built repo whose source package no spec produces any more. CI keeps the repo between runs, so
# without this a removed component stays published. Usage: prune-repo.sh <repo-dir> <specs-dir>... Needs rpm-build.
set -euo pipefail
repo="$1"; shift

names=""
for spec in $(for d in "$@"; do ls "$d"/*/*.spec; done); do
    # Delete nothing if any spec cannot be read: its packages would look removed
    name="$(rpmspec -q --srpm --qf '%{name}\n' "$spec" 2>/dev/null)" || { echo "FAIL(prune) cannot read $spec"; exit 1; }
    names+="$name"$'\n'
done

for rpm in "$repo"/*.rpm; do
    [ -e "$rpm" ] || continue
    source="$(rpm -qp --nosignature --qf '%{SOURCERPM}' "$rpm" | sed -E 's/-[^-]+-[^-]+\.(no)?src\.rpm$//')"
    grep -qxF -- "$source" <<<"$names" || { echo "prune $(basename "$rpm")"; rm -f "$rpm"; }
done

for marker in "$repo"/.done-*; do
    [ -e "$marker" ] || continue
    kept=; for d in "$@"; do [ ! -d "$d/oculus-${marker##*/.done-}" ] || kept=1; done
    [ -n "$kept" ] || rm -f "$marker"
done

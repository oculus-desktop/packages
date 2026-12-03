#!/bin/bash
# Build all specs in build-order.txt inside a Fedora 45 container, chaining a local repo.
# Usage: scripts/local-build.sh [outdir]   (runs podman; output RPMs + logs in outdir)
set -u
OUT=${1:-$PWD/rpmout}; mkdir -p "$OUT/repo" "$OUT/logs"
HERE=$(cd "$(dirname "$0")/.." && pwd)
exec podman run --rm --cgroups=disabled -v "$HERE":/pk:ro,Z -v "$OUT":/out:Z quay.io/fedora/fedora:45 bash -c '
dnf -y -q install rpm-build rpmdevtools dnf5-plugins createrepo_c curl >/dev/null 2>&1
printf "[local]\nname=local\nbaseurl=file:///out/repo\nenabled=1\ngpgcheck=0\npriority=1\n" > /etc/yum.repos.d/local.repo
createrepo_c /out/repo >/dev/null
while read -r n; do
  [ -z "$n" ] && continue
  IFS=$(printf "	") read -r _ a b <<< "$(grep -P "^$n	" /pk/components.tsv)"; v=${b:-$a}; spec=/pk/specs/oculus-$n/oculus-$n.spec; L=/out/logs/$n.log
  [ -f /out/repo/.done-$n ] && { echo "skip $n"; continue; }
  rm -rf ~/rpmbuild; mkdir -p ~/rpmbuild/SOURCES
  curl -sfL https://github.com/oculus-desktop/oculus-$n/archive/refs/tags/$v.tar.gz -o ~/rpmbuild/SOURCES/oculus-$n-$v.tar.gz || { echo "FAIL(source) $n"; continue; }
  { dnf -y --refresh builddep $spec && rpmbuild -bb $spec; } > $L 2>&1 \
    && { cp ~/rpmbuild/RPMS/*/*.rpm /out/repo/; createrepo_c /out/repo >/dev/null; touch /out/repo/.done-$n; echo "OK   $n"; } \
    || echo "FAIL $n  ($(grep -m1 -E "ERROR|No match|error:" $L | cut -c1-140))"
done < /pk/build-order.txt'

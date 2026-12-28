#!/bin/bash
# Build all specs in build-order.txt inside a Fedora 45 container, chaining a local repo.
# Usage: [ONLY="release gala"] scripts/local-build.sh [outdir]   (runs podman; output RPMs + logs in outdir)
# REUSE=<name> (the CI lanes) keeps a container of that name running and builds in it on every call, so the build
# dependencies installed for one package are still there for the next. That no longer catches a BuildRequires that is
# missing from a spec but was installed for an earlier package. Remove the container with: podman rm -f <name>
set -u
OUT=${1:-$PWD/rpmout}; mkdir -p "$OUT/repo" "$OUT/logs"
HERE=$(cd "$(dirname "$0")/.." && pwd)
# Persistent dnf cache (metadata + downloaded RPMs) shared across runs and containers: build dependencies
# are only downloaded once. Override with DNF_CACHE=/path; CI can cache that directory.
DNF_CACHE=${DNF_CACHE:-$HOME/.cache/oculus-dnf}; mkdir -p "$DNF_CACHE"
image=quay.io/fedora/fedora:45
# Specs that live in their component's repository (scripts/fetch-specs.sh)
bash "$HERE/scripts/fetch-specs.sh" "$OUT/specs" || { echo "FAIL specs: could not fetch the specs kept in component repositories"; exit 1; }
export ONLY="${ONLY:-}" SYMBOLS="${SYMBOLS:-}" REUSE="${REUSE:-}"
env=(-e ONLY -e SYMBOLS -e REUSE -e OCULUS_ANDROID_KEYSTORE_B64 -e KEYSTORE_PASS)
mounts=(-v "$HERE":/pk:ro,Z -v "$OUT":/out:Z -v "$DNF_CACHE":/var/cache/libdnf5:Z)
[ -z "${OCULUS_SOURCES:-}" ] || mounts+=(-v "$OCULUS_SOURCES":/srcs:ro,z)
if [ -n "$REUSE" ]; then
  if [ "$(podman inspect -f "{{.State.Running}}" "$REUSE" 2>/dev/null)" != true ]; then
    podman rm -f "$REUSE" >/dev/null 2>&1
    podman run -d --cgroups=disabled --name "$REUSE" "${mounts[@]}" $image sleep infinity >/dev/null || { echo "FAIL tools: could not start the build container"; exit 1; }
  fi
  run=(podman exec "${env[@]}" "$REUSE")
else
  run=(podman run --rm --cgroups=disabled "${env[@]}" "${mounts[@]}" $image)
fi
exec "${run[@]}" bash -c '
# One-time setup of the container (a reused one already has it)
if [ ! -e /etc/oculus-buildroot ]; then
echo "keepcache=True" >> /etc/dnf/dnf.conf
# The container image installs without docs, but Rust crates include their README.md at compile time.
sed -i "/^tsflags=/d" /etc/dnf/dnf.conf
# A mirror hiccup here used to pass silently and fail the build later with "rpmbuild: command not found": retry, then stop with the reason
for try in 1 2 3 4; do
  dnf -y -q install rpm-build rpmdevtools dnf5-plugins createrepo_c curl git rpmautospec > /tmp/tools.log 2>&1 && break
  echo "installing the build tools failed (attempt $try), retrying"; sleep $((try * 10))
done
command -v rpmbuild >/dev/null && command -v createrepo_c >/dev/null || { echo "FAIL tools: could not install the build tools"; tail -n 20 /tmp/tools.log; exit 1; }
printf "[local]\nname=local\nbaseurl=file:///out/repo\nenabled=1\ngpgcheck=0\npriority=1\n" > /etc/yum.repos.d/local.repo
touch /etc/oculus-buildroot
fi
createrepo_c /out/repo >/dev/null
# SYMBOLS=1 (the CI lanes): debug packages do not go into the repo. They are set aside in /out/symbols with the binary
# RPMs of the same build, for publish-symbols.sh. Without it (a local build) they stay in the repo like the rest.
keep_symbols() {
  [ -n "${SYMBOLS:-}" ] && compgen -G "/root/rpmbuild/RPMS/*/*-debuginfo-*.rpm" >/dev/null || return 0
  mkdir -p /out/symbols && cp /root/rpmbuild/RPMS/*/*.rpm /out/symbols/
  rm -f /root/rpmbuild/RPMS/*/*-debuginfo-*.rpm /root/rpmbuild/RPMS/*/*-debugsource-*.rpm
}
# In a reused container: put what was just built over any copy installed for an earlier package, so that the next one
# does not build against the old files (dnf builddep leaves an installed package alone, and a rebuild can keep its version)
refresh_installed() {
  [ -n "${REUSE:-}" ] || return 0
  local f have=()
  for f in /root/rpmbuild/RPMS/*/*.rpm; do
    rpm -q "$(rpm -qp --nosignature --qf "%{name}" "$f")" >/dev/null 2>&1 && have+=("$f")
  done
  [ ${#have[@]} -eq 0 ] || rpm -U --nosignature --replacepkgs --oldpackage --nodeps "${have[@]}"
}
# source package name -> component, for every spec, to find which of our own packages a spec is built against
# The map is cached in the output directory under a hash of the specs: a lane builds package by package (one run each),
# and reading every spec each time would cost more than most of the builds
declare -A comp
mapkey=$(cat /pk/specs/*/*.spec /out/specs/*/*.spec 2>/dev/null | sha256sum | cut -d" " -f1)
if [ "$(head -1 /out/.compmap 2>/dev/null)" = "$mapkey" ]; then
  while read -r k v; do [ -z "$v" ] || comp[$k]=$v; done < <(tail -n +2 /out/.compmap)
else
  for s in /pk/specs/*/*.spec /out/specs/*/*.spec; do
    [ -f "$s" ] || continue
    d=${s%/*}; comp[$(rpmspec -q --srpm --qf "%{name}" "$s" 2>/dev/null)]=${d##*/oculus-}
  done
  { echo "$mapkey"; for k in "${!comp[@]}"; do echo "$k ${comp[$k]}"; done; } > /out/.compmap
fi
# position in the build order: only packages built earlier count, so a cycle (glib2 builds against packages that
# build against it) cannot make two packages rebuild each other on every run
declare -A pos
i=0; while read -r o; do [ -z "$o" ] || pos[$o]=$((i++)); done < /pk/build-order.txt
# local_deps <component> <spec>: the earlier components whose RPMs in the local repo satisfy a BuildRequires of the spec
local_deps() {
  local reqs; reqs=$(rpmspec -q --buildrequires "$2" 2>/dev/null | paste -sd,)
  [ -n "$reqs" ] || return 0
  dnf -q --refresh repoquery --repo=local --whatprovides "$reqs" --qf "%{sourcerpm}\n" 2>/dev/null \
    | sed -E "s/-[^-]+-[^-]+\.(no)?src\.rpm$//" | sort -u \
    | while read -r src; do
        c=${comp[$src]:-}
        if [ -n "$c" ] && [ -n "${pos[$c]:-}" ] && [ "${pos[$c]}" -lt "${pos[$1]:-0}" ]; then echo "$c"; fi
      done | sort -u
}
while read -r n; do
  [ -z "$n" ] && continue
  IFS=$(printf "	") read -r _ a b c <<< "$(grep -P "^$n	" /pk/components.tsv)"; v=${b:-$a}; repo=${c:-$n}; spec=/pk/specs/oculus-$n/oculus-$n.spec; L=/out/logs/$n.log
  # No directory here: the spec is in the repository of the component
  inrepo=; [ -d /pk/specs/oculus-$n ] || { inrepo=1; spec=/out/specs/oculus-$n/oculus-$n.spec; }
  if [ -f /pk/specs/oculus-$n/LOCAL ] || [ -f /pk/specs/oculus-$n/NEGATIVO17 ]; then   # sources vendored in the spec dir (in-tree, or the files of negativo17 specs), hash covers all of them
    h=$(find /pk/specs/oculus-$n -type f | sort | xargs cat | sha256sum | cut -d" " -f1)
  else
    # Patches are part of the hash. A spec directory with a HASHEXTRAS marker also hashes every other file next to the spec
    # (unit files, helper scripts: Source1...), which a change must rebuild; all other directories hash as they always did.
    extras=; [ ! -f /pk/specs/oculus-$n/HASHEXTRAS ] || extras=$(find /pk/specs/oculus-$n -maxdepth 1 -type f ! -name "*.spec" ! -name "*.patch" \
      ! -name UPSTREAM ! -name REBUILD ! -name FETCH ! -name RAWHIDE ! -name FEDORA ! -name BUILDREPO ! -name FEDORA-GAP ! -name LOCAL ! -name HASHEXTRAS ! -name FEDORA-FILES ! -name spec-overlay.diff \
      ! -name "*.tar.*" ! -name "*.crate" | sort)
    h=$(cat $spec /pk/specs/oculus-$n/*.patch 2>/dev/null <(grep -P "^$n\t" /pk/components.tsv) $extras | sha256sum | cut -d" " -f1)
  fi
  # A package built against others of ours is rebuilt when one of them changes (their hashes cover their own
  # dependencies), so a new library soname never leaves a dependent linked against the old one
  deps=$(local_deps "$n" "$spec")
  [ -z "$deps" ] || h=$( { echo "$h"; for d in $deps; do echo "$d $(cat /out/repo/.done-$d 2>/dev/null)"; done; } | sha256sum | cut -d" " -f1)
  [ "$(cat /out/repo/.done-$n 2>/dev/null)" = "$h" ] && { echo "skip $n"; continue; }
  echo "START $n ($(date +%H:%M:%S))"; : > $L   # the log shows what is building while it builds, not only when it is done
  rm -rf ~/rpmbuild; mkdir -p ~/rpmbuild/SOURCES
  # The builds this one replaces. They stay until it succeeds: the repo metadata lists them, and a package can
  # need its own previous build to build (glib2-devel through its BuildRequires)
  stale=""
  if [ -n "$inrepo" ]; then
    # A clone with all of its history: rpmautospec writes the release and the changelog from it
    from=https://github.com/oculus-desktop/oculus-$repo; [ ! -d /srcs/oculus-$repo ] || from=/srcs/oculus-$repo
    rm -rf ~/src; git config --global --replace-all safe.directory "*"
    { git clone -q --branch "$v" "$from" ~/src \
        && rpmautospec process-distgit ~/src/oculus-$n.spec ~/rpmbuild/SOURCES/oculus-$n.spec \
        && spec=/root/rpmbuild/SOURCES/oculus-$n.spec \
        && nv=$(rpmspec -q --srpm --qf "%{name}-%{version}" $spec) \
        && git -C ~/src archive --prefix="$nv/" -o ~/rpmbuild/SOURCES/"$nv".tar.gz HEAD; } >> $L 2>&1 \
      || { echo "FAIL(source) $n"; continue; }
    { echo "== downloading the extra sources of $n"; spectool -g -C ~/rpmbuild/SOURCES $spec; } >> $L 2>&1   # Source1...: Source0 is the archive above
    stale="/out/repo/oculus-$n-[0-9]*.rpm /out/repo/oculus-$n-devel-[0-9]*.rpm /out/repo/oculus-$n-debug*.rpm"
  elif [ -f /pk/specs/oculus-$n/LOCAL ]; then   # LOCAL lists the binary packages this spec produces, one per line
    for p in $(cat /pk/specs/oculus-$n/LOCAL); do stale="$stale /out/repo/$p-[0-9]*.rpm"; done
    cp -r /pk/specs/oculus-$n/. ~/rpmbuild/SOURCES/
  elif [ -f /pk/specs/oculus-$n/REBUILD ]; then   # patched rebuild of a Fedora package: sources are vendored in the spec dir
    # Exactly the binary packages of this spec (and their debug packages): a glob like "$n-*-[0-9]*" would also delete
    # the builds of other packages that merely start with the same name (openvino-genai next to openvino)
    stale=$(rpmspec -q --qf "%{name}\n" --rpms $spec 2>/dev/null | sort -u | while read -r p; do
              echo "/out/repo/$p-[0-9]*.rpm /out/repo/$p-debuginfo-[0-9]*.rpm /out/repo/$p-debugsource-[0-9]*.rpm"; done | tr "\n" " ")
    stale="$stale /out/repo/$n-[0-9]*.rpm /out/repo/oculus-$n-[0-9]*.rpm"
    cp /pk/specs/oculus-$n/* ~/rpmbuild/SOURCES/
    # UPSTREAM packages (scripts/follow-upstream-release.sh) vendor nothing: their sources are downloaded
    { [ -f /pk/specs/oculus-$n/UPSTREAM ] || [ -f /pk/specs/oculus-$n/FETCH ]; } && { echo "== downloading the sources of $n"; spectool -g -C ~/rpmbuild/SOURCES $spec; } >> $L 2>&1 || true
  else
  stale="/out/repo/oculus-$n-[0-9]*.rpm /out/repo/oculus-$n-debug*.rpm"
  curl -sfL --retry 4 --retry-delay 5 --retry-all-errors https://github.com/oculus-desktop/oculus-$repo/archive/refs/tags/$v.tar.gz -o ~/rpmbuild/SOURCES/oculus-$repo-$v.tar.gz || { echo "FAIL(source) $n"; continue; }
  { echo "== downloading the extra sources of $n"; spectool -g -C ~/rpmbuild/SOURCES $spec; } >> $L 2>&1   # extra sources (Source1...) of the spec; Source0 is already there
  cp /pk/specs/oculus-$n/*.patch ~/rpmbuild/SOURCES/ 2>/dev/null || true   # PatchN files that live next to the spec
  fi
  # A package that follows upstream by itself must also install: a release can ask for libraries Fedora does not have,
  # and the OS image would be the first to find out. --downloadonly resolves the dependencies and installs nothing.
  # A package whose compile steps need a lot of memory (the OpenVINO NPU compiler, MLIR and LLVM, about 4 GB a job) has MEM_PER_JOB (MB)
  # next to its spec; the build then runs no more jobs than memory allows, instead of being killed on a runner with 16 GB
  jobs=""
  if [ -f /pk/specs/oculus-$n/MEM_PER_JOB ]; then
    mem=$(( $(grep MemAvailable /proc/meminfo | tr -s " " | cut -d" " -f2) / 1024 )); j=$(( mem / $(cat /pk/specs/oculus-$n/MEM_PER_JOB) )); [ $j -ge 1 ] || j=1
    [ $j -lt $(nproc) ] || j=$(nproc)
    jobs="--define \"_smp_build_ncpus $j\" --define \"_smp_mflags -j$j\""; echo "     $n: $j parallel jobs (${mem} MB free)"
  fi
  # NODEBUGINFO next to a spec: no debuginfo or debugsource packages (OpenVINO makes 2 GB of them and spends minutes compressing)
  [ ! -f /pk/specs/oculus-$n/NODEBUGINFO ] || jobs="$jobs --define \"debug_package %{nil}\""
  check=true; [ ! -f /pk/specs/oculus-$n/UPSTREAM ] || check="dnf -y install --downloadonly /root/rpmbuild/RPMS/*/*.rpm"
  # --allowerasing: a devel package installed for an earlier package may conflict with one this spec needs
  { dnf -y --refresh builddep ${REUSE:+--allowerasing} $spec && eval rpmbuild -bb $jobs $spec && eval "$check"; } >> $L 2>&1 \
    && { keep_symbols; refresh_installed; } >> $L 2>&1 \
    && { rm -f $stale; cp ~/rpmbuild/RPMS/*/*.rpm /out/repo/; createrepo_c /out/repo >/dev/null; echo "$h" > /out/repo/.done-$n; echo "OK   $n"; } \
    || echo "FAIL $n  ($(grep -m1 -E "ERROR|No match|error:" $L | cut -c1-140))"
done < <(if [ -n "$ONLY" ]; then echo $ONLY | tr " " "\n"; else cat /pk/build-order.txt; fi)
[ -n "$ONLY" ] || { bash /pk/scripts/prune-repo.sh /out/repo /pk/specs /out/specs && createrepo_c /out/repo >/dev/null; }'

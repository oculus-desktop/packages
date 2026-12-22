#!/bin/bash
# One lane of the CI build (see lanes.tsv and .github/workflows/build-rpms.yml). A lane builds its packages one at a time
# into a repo that holds the RPMs of the lanes it needs plus its own earlier results, and keeps its own RPMs in lane/state
# (the lane's cache and artifact).
#   lane.sh init                 empty working directories (lane/deps, lane/state, lane/out)
#   lane.sh seed <lane> <repo-dir>  copy this lane's RPMs and done markers out of an earlier build's repo (a cold start)
#   lane.sh prepare              assemble lane/out/repo from lane/deps/* and lane/state
#   lane.sh build <package>      build one package, then refresh lane/state; exits 1 if the build failed
#   lane.sh sync                 refresh lane/state from lane/out/repo
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
W=${LANE_DIR:-$here/lane}

sync_state() {   # own files = everything in the repo that did not come from the needed lanes
    rm -rf "$W/state"; mkdir -p "$W/state"
    { ls -A "$W/out/repo" | { grep -vx repodata || true; } | sort | comm -23 - "$W/deps.list"; } | while read -r f; do
        [ -n "$f" ] && cp -al "$W/out/repo/$f" "$W/state/$f"
    done
}

case "${1:?init|prepare|build|sync}" in
init)
    rm -rf "$W"; mkdir -p "$W/deps" "$W/state" "$W/out/repo" "$W/out/logs" ;;
seed)
    lane=${2:?lane}; src=${3:?repo dir of an earlier build}
    [ -d "$src" ] || { echo "seed: no $src, starting empty"; exit 0; }
    mkdir -p "$W/state" "$W/out"
    pkgs=$(awk -F'\t' -v l="$lane" '$1 == l { print $3 }' "$here/lanes.tsv")
    podman run --rm --cgroups=disabled -e PKGS="$pkgs" -v "$here":/pk:ro,Z -v "$(cd "$src" && pwd)":/seed:ro,Z -v "$W/state":/state:Z -v "$W/out":/out:Z \
        quay.io/fedora/fedora:45 bash -euc '
        dnf -y -q install rpm-build >/dev/null 2>&1
        declare -A comp want
        # source package -> component, cached with the specs hash like local-build.sh does
        mapkey=$(cat /pk/specs/*/*.spec | sha256sum | cut -d" " -f1)
        if [ "$(head -1 /out/.compmap 2>/dev/null)" != "$mapkey" ]; then
            for s in /pk/specs/*/*.spec; do d=${s%/*}; echo "$(rpmspec -q --srpm --qf "%{name}" "$s" 2>/dev/null) ${d##*/oculus-}"; done > /tmp/map
            { echo "$mapkey"; cat /tmp/map; } > /out/.compmap
        fi
        while read -r k v; do [ -z "$v" ] || comp[$k]=$v; done < <(tail -n +2 /out/.compmap)
        for p in $PKGS; do want[$p]=1; done
        n=0
        for f in /seed/*.rpm; do
            [ -e "$f" ] || continue
            src=$(rpm -qp --nosignature --qf "%{SOURCERPM}" "$f" | sed -E "s/-[^-]+-[^-]+\.(no)?src\.rpm$//")
            c=${comp[$src]:-}
            [ -n "$c" ] && [ -n "${want[$c]:-}" ] && { cp "$f" /state/; n=$((n+1)); }
        done
        for p in $PKGS; do [ -f "/seed/.done-$p" ] && cp "/seed/.done-$p" /state/; done
        echo "seeded $n RPMs and $(ls -A /state | grep -c "^\.done-") markers for this lane"' ;;
prepare)
    mkdir -p "$W/out/repo"
    for d in "$W"/deps/*/; do [ -d "$d" ] && cp -al "$d". "$W/out/repo/"; done
    ls -A "$W/out/repo" | { grep -vx repodata || true; } | sort > "$W/deps.list"
    cp -al "$W/state/." "$W/out/repo/" 2>/dev/null || true
    echo "deps: $(wc -l < "$W/deps.list") files, own state restored: $(ls -A "$W/state" | wc -l) files" ;;
build)
    pkg=${2:?package}
    ONLY="$pkg" "$here/scripts/local-build.sh" "$W/out" 2>&1 | tee "$W/out/logs/lane-$pkg.log" || true
    sync_state
    ! grep -q "^FAIL" "$W/out/logs/lane-$pkg.log" ;;
sync)
    sync_state ;;
*) echo "usage: lane.sh init|prepare|build <package>|sync" >&2; exit 2 ;;
esac

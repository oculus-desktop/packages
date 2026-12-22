#!/bin/bash
# One lane of the CI build (see lanes.tsv and .github/workflows/build-rpms.yml). A lane builds its packages one at a time
# into a repo that holds the RPMs of the lanes it needs plus its own earlier results, and keeps its own RPMs in lane/state
# (the lane's cache and artifact).
#   lane.sh init                 empty working directories (lane/deps, lane/state, lane/out)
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

#!/bin/bash
# One lane of the CI build (see lanes.tsv and .github/workflows/build-rpms.yml). A lane builds its packages one at a time
# into a repo that holds the RPMs of the lanes it needs plus its own earlier results, and keeps its own RPMs in lane/state
# (the lane's cache and artifact).
#   lane.sh init                 empty working directories (lane/deps, lane/state, lane/out)
#   lane.sh seed <lane> <repo-dir>  copy this lane's RPMs and done markers out of an earlier build's repo (a cold start)
#   lane.sh prepare              assemble lane/out/repo from lane/deps/* and lane/state
#   lane.sh build <package>      build one package, then refresh lane/state; exits 1 if the build failed. All builds of a
#                                lane share one container; a build that fails in it is tried once more in a fresh one
#   lane.sh stop                 remove that container
#   lane.sh sync                 refresh lane/state from lane/out/repo
#   lane.sh verify <lane>        print "missing= a b " (to GITHUB_OUTPUT too): the lane's packages without a saved result for the
#                                current inputs; the plan skips a step only when its package is not in that list
#   lane.sh marks <lane>         copy the input hashes of this lane's built packages to marks/<lane>, for the plan's next run
#                                (the cache path must be the same string when saving and restoring, or GitHub treats them as different caches)
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
W=${LANE_DIR:-$here/lane}
container=oculus-lane-$(printf %s "$W" | sha256sum | cut -c1-12)   # one per lane directory

stop_container() { podman rm -f -t 0 "$container" >/dev/null 2>&1 || true; }

# Debug packages are not part of the repo, the lane's cache or its artifacts: their symbols are published to the
# registry (publish-symbols.sh). Removes what an earlier build left behind.
drop_debug() {
    find "$W/out/repo" "$W/state" -maxdepth 1 \( -name '*-debuginfo-*.rpm' -o -name '*-debugsource-*.rpm' \) -delete 2>/dev/null || true
}

sync_state() {
    drop_debug   # own files = everything in the repo that did not come from the needed lanes
    rm -rf "$W/state"; mkdir -p "$W/state"
    { ls -A "$W/out/repo" | { grep -vx repodata || true; } | sort | comm -23 - "$W/deps.list"; } | while read -r f; do
        [ -n "$f" ] && cp -al "$W/out/repo/$f" "$W/state/$f"
    done
}

case "${1:?init|prepare|build|verify|marks|sync|stop}" in
init)
    stop_container   # the desktop runner persists between jobs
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
    drop_debug
    cp -al "$W/state/." "$W/out/repo/" 2>/dev/null || true
    echo "deps: $(wc -l < "$W/deps.list") files, own state restored: $(ls -A "$W/state" | wc -l) files" ;;
build)
    pkg=${2:?package}
    touch "$W/built"
    log="$W/out/logs/$pkg.log"; : > "$log"; rm -f "$W/.tail-stop"
    # The package's own build log (dnf builddep, rpmbuild, checks) is streamed into the step as it is written, in a group
    # that GitHub folds, like the flatpak remote's build logs. local-build.sh's own lines (START/OK/FAIL) stay outside it.
    ( while [ ! -s "$log" ] && [ ! -e "$W/.tail-stop" ]; do sleep 1; done
      [ -e "$W/.tail-stop" ] || { echo "::group::build log of $pkg"; tail -n +1 -F "$log" 2>/dev/null; } ) &
    tailpid=$!
    run_build() {
        SYMBOLS=1 REUSE="$container" ONLY="$pkg" "$here/scripts/local-build.sh" "$W/out" 2>&1 | tee "$W/out/logs/lane-$pkg.log" || true
    }
    # $W/used: the container has built something, so it holds more than a fresh one would
    used=; [ ! -e "$W/used" ] || used=1
    run_build
    if [ -n "$used" ] && grep -q "^FAIL" "$W/out/logs/lane-$pkg.log"; then
        echo "$pkg failed in the reused container, trying again in a fresh one"
        stop_container; rm -f "$W/used"
        run_build
        grep -q "^FAIL" "$W/out/logs/lane-$pkg.log" \
            || echo "::warning title=$pkg only builds in a fresh container::it failed after the lane's earlier packages and passed on its own"
    fi
    ! grep -q "^START" "$W/out/logs/lane-$pkg.log" || touch "$W/used"
    touch "$W/.tail-stop"; sleep 2; pkill -P "$tailpid" 2>/dev/null || true; kill "$tailpid" 2>/dev/null || true; wait "$tailpid" 2>/dev/null || true
    echo "::endgroup::"
    # What the plan compares next time: the inputs this result was built from (also written when local-build.sh itself found nothing to do)
    grep -q "^FAIL" "$W/out/logs/lane-$pkg.log" || python3 "$here/scripts/plan.py" hash "$pkg" > "$W/out/repo/.plan-$pkg"
    sync_state
    if grep -q "^FAIL" "$W/out/logs/lane-$pkg.log"; then
        echo "::error title=$pkg failed::$(grep -m1 '^FAIL' "$W/out/logs/lane-$pkg.log")"
        echo "--- last lines of the build log of $pkg"; tail -n 40 "$log"
        [ -z "${GITHUB_STEP_SUMMARY:-}" ] || { echo "### $pkg failed"; echo '```'; tail -n 40 "$log"; echo '```'; } >> "$GITHUB_STEP_SUMMARY"
        exit 1
    fi
    [ -z "${GITHUB_STEP_SUMMARY:-}" ] || echo "- $(grep -E '^(OK|skip)' "$W/out/logs/lane-$pkg.log" | head -1)" >> "$GITHUB_STEP_SUMMARY" ;;
verify)
    lane=${2:?lane}; missing=" "
    for p in $(awk -F'\t' -v l="$lane" '$1 == l { print $3 }' "$here/lanes.tsv"); do
        want=$(python3 "$here/scripts/plan.py" hash "$p")
        [ "$(cat "$W/out/repo/.plan-$p" 2>/dev/null)" = "$want" ] && [ -f "$W/out/repo/.done-$p" ] || missing="$missing$p "
    done
    echo "missing=$missing"; [ -z "${GITHUB_OUTPUT:-}" ] || echo "missing=$missing" >> "$GITHUB_OUTPUT" ;;
marks)
    lane=${2:?lane}; mkdir -p "$here/marks/$lane"
    for f in "$W"/out/repo/.plan-*; do [ -f "$f" ] && cp "$f" "$here/marks/$lane/$(basename "$f" | sed 's/^\.plan-//')"; done
    echo "marks: $(ls "$here/marks/$lane" | wc -l) packages" ;;
sync)
    sync_state ;;
stop)
    stop_container ;;
*) echo "usage: lane.sh init|prepare|build <package>|verify <lane>|marks <lane>|sync|stop" >&2; exit 2 ;;
esac

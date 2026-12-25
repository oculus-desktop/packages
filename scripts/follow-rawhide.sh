#!/bin/bash
# Usage: scripts/follow-rawhide.sh <name>
# Moves specs/oculus-<name> (marked by a RAWHIDE file, see scripts/apply-source-rpm.sh) to Fedora Rawhide's current
# source package, after checking its Fedora signature. Runs in containers (podman), so it works on any host.
# Exit status: 0 updated or already current, 3 Rawhide has moved past the accepted series, 4 stable Fedora has caught
# up so the package can be dropped, 1 anything else.
set -euo pipefail
name=${1:?package name, e.g. glib2}
[[ $name =~ ^[a-z0-9-]+$ ]] || { echo "refusing odd name: $name" >&2; exit 1; }
here=$(cd "$(dirname "$0")/.." && pwd)
dir=$here/specs/oculus-$name
package=$(sed -n 's/^package=//p' "$dir/RAWHIDE")
[[ $package =~ ^[A-Za-z0-9._+-]+$ ]] || { echo "refusing odd source package name: $package" >&2; exit 1; }
FEDORA_VERSION=${FEDORA_VERSION:-45}

# Once the Fedora we ship has this version, our rebuild is not needed (unless it carries our own patches)
if [ -f "$dir/oculus-$name.spec" ] && ! compgen -G "$dir/oculus-*.patch" >/dev/null; then
    ours=$(sed -n 's/^Version:[[:space:]]*//p' "$dir/oculus-$name.spec")
    [[ $ours =~ ^[A-Za-z0-9._~^+]+$ ]] || { echo "cannot read the version of $name" >&2; exit 1; }
    status=0
    podman run --rm --cgroups=disabled "quay.io/fedora/fedora:$FEDORA_VERSION" bash -c '
        theirs=$(dnf -q repoquery --latest-limit=1 --qf "%{version}\n" --arch=src,x86_64 "$1" | head -1)
        [ -n "$theirs" ] || { echo "Fedora has no $1" >&2; exit 1; }
        if [ "$(rpm --eval "%{lua:print(rpm.vercmp(\"$theirs\", \"$2\"))}")" != -1 ]; then
            echo "Fedora $3 has $1 $theirs, we rebuild $2"; exit 4
        fi' _ "$package" "$ours" "$FEDORA_VERSION" || status=$?
    [ "$status" = 0 ] || exit "$status"
fi

exec podman run --rm --cgroups=disabled -v "$here":/pk:Z quay.io/fedora/fedora:rawhide bash -c '
    set -euo pipefail
    # for spec-overlay.diff (git apply) and versions written with macros (rpmspec)
    dnf -q install -y git-core rpm-build >/dev/null
    cd "$(mktemp -d)"
    dnf -q download --srpm "$2"
    # rpmkeys also says OK for an unsigned package, so a signature has to be listed
    result=$(rpmkeys --checksig -v ./*.src.rpm) || { echo "$result" >&2; exit 1; }
    grep -qiE "signature.*: OK$" <<<"$result" || { echo "no good signature: $result" >&2; exit 1; }
    /pk/scripts/apply-source-rpm.sh "$1" ./*.src.rpm' _ "$name" "$package"

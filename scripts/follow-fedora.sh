#!/bin/bash
# Usage: scripts/follow-fedora.sh <name>
# Moves specs/oculus-<name> (marked by a FEDORA file, see scripts/apply-source-rpm.sh) to the current source package of
# the Fedora release we ship, updates included, after checking its Fedora signature. For patched rebuilds that stay
# until Fedora takes the change itself (unlike RAWHIDE, which runs ahead of the Fedora we ship). Runs in containers
# (podman), so it works on any host. The marker is `package=<source package>` and optionally `series=` to limit versions.
# Exit status: 0 updated or already current, 3 the version is outside the accepted series, 1 anything else.
set -euo pipefail
name=${1:?package name, e.g. accountsservice}
[[ $name =~ ^[a-z0-9-]+$ ]] || { echo "refusing odd name: $name" >&2; exit 1; }
here=$(cd "$(dirname "$0")/.." && pwd)
dir=$here/specs/oculus-$name
package=$(sed -n 's/^package=//p' "$dir/FEDORA")
[[ $package =~ ^[A-Za-z0-9._+-]+$ ]] || { echo "refusing odd source package name: $package" >&2; exit 1; }
FEDORA_VERSION=${FEDORA_VERSION:-45}
[[ $FEDORA_VERSION =~ ^[0-9]+$ ]] || { echo "refusing odd Fedora version: $FEDORA_VERSION" >&2; exit 1; }

exec podman run --rm --cgroups=disabled -e MARKER=FEDORA -e SPECS_DIR="${SPECS_DIR:-}" -v "$here":/pk:Z \
    "quay.io/fedora/fedora:$FEDORA_VERSION" bash -c '
    set -euo pipefail
    dnf -q install -y rpm-build git-core >/dev/null
    cd "$(mktemp -d)"
    dnf -q download --srpm "$2"
    # rpmkeys also says OK for an unsigned package, so a signature has to be listed
    result=$(rpmkeys --checksig -v ./*.src.rpm) || { echo "$result" >&2; exit 1; }
    grep -qiE "signature.*: OK$" <<<"$result" || { echo "no good signature: $result" >&2; exit 1; }
    [ -n "$SPECS_DIR" ] || unset SPECS_DIR
    /pk/scripts/apply-source-rpm.sh "$1" ./*.src.rpm' _ "$name" "$package"

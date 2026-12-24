#!/bin/bash
# Publish the symbols of debug packages to ghcr.io/oculus-desktop/debuginfo/rpm (oculus-desktop/oculus-debuginfod).
#   publish-symbols.sh <dir of RPMs> <oculus-debuginfod checkout>
#   publish-symbols.sh --backfill <pantheon-repo image> <oculus-debuginfod checkout>    once, from an earlier repo image
# SIGNING_KEY and SIGNING_PASSPHRASE: the package signing key. GHCR_USER and GHCR_TOKEN: the registry.
set -euo pipefail
repo=ghcr.io/oculus-desktop/debuginfo/rpm
once=()
if [ "${1:-}" = --backfill ]; then
    image=${2:?image} tool=$(cd "${3:?checkout}" && pwd)
    once=(--once=backfill-done)
    rpms=$(mktemp -d)
    container=$(podman create "$image" /none)
    trap 'podman rm "$container" >/dev/null; rm -rf "$rpms"' EXIT
    podman cp "$container:/repo/." "$rpms"
else
    rpms=${1:?dir of RPMs} tool=$(cd "${2:?checkout}" && pwd)
    compgen -G "$rpms/*.rpm" >/dev/null || { echo "no debug packages were built: nothing to publish"; exit 0; }
    rpms=$(cd "$rpms" && pwd)
fi
podman run --rm -e SIGNING_KEY -e SIGNING_PASSPHRASE -e GHCR_USER -e GHCR_TOKEN \
    -v "$rpms":/rpms:ro,Z -v "$tool":/tool:ro,Z quay.io/fedora/fedora:45 bash -euc '
    dnf -y -q install skopeo gnupg2 zstd python3 rpm cpio >/dev/null
    python3 /tool/publish/publish-debuginfo.py --repo "$@" rpms /rpms' bash "$repo" "${once[@]}"

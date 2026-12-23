#!/bin/bash
# Usage: scripts/follow-fedora-gap.sh <name>
# For a package we build because Fedora does not ship it (specs/oculus-<name>/FEDORA-GAP, `package=<source package>`),
# asks Fedora whether it does now. Runs in containers (podman).
#   Fedora (the release we ship, with updates) has it at our version or newer: exit 4, drop our spec.
#   Only Rawhide has it: replace FEDORA-GAP by a RAWHIDE marker (series = its major.minor) and let follow-rawhide.sh take over
#     the spec and sources. Our oculus-*.patch files are kept. If that does not build or apply, the marker is put back.
#   Neither has it: exit 0, nothing changes.
# Exit status: 0 nothing to do or switched to Rawhide, 4 stable Fedora has caught up, 1 anything else.
set -euo pipefail
name=${1:?package name, e.g. rust-rtrb}
[[ $name =~ ^[a-z0-9-]+$ ]] || { echo "refusing odd name: $name" >&2; exit 1; }
here=$(cd "$(dirname "$0")/.." && pwd)
dir=$here/specs/oculus-$name
package=$(sed -n 's/^package=//p' "$dir/FEDORA-GAP")
[[ $package =~ ^[A-Za-z0-9._+-]+$ ]] || { echo "refusing odd source package name: $package" >&2; exit 1; }
ours=$(sed -n 's/^Version:[[:space:]]*//p' "$dir/oculus-$name.spec")
[[ $ours =~ ^[A-Za-z0-9._~^+]+$ ]] || { echo "cannot read the version of $name" >&2; exit 1; }
FEDORA_VERSION=${FEDORA_VERSION:-45}

latest() { # <image> <package>: newest version of the source package, empty if none
    podman run --rm --cgroups=disabled "$1" bash -c 'dnf -q repoquery --latest-limit=1 --qf "%{version}\n" --arch=src "$1" 2>/dev/null | head -1' _ "$2"
}
vercmp() { rpm --eval "%{lua:print(rpm.vercmp('$1', '$2'))}"; }

stable=$(latest "quay.io/fedora/fedora:$FEDORA_VERSION" "$package")
if [ -n "$stable" ] && [ "$(vercmp "$stable" "$ours")" != -1 ]; then
    echo "Fedora $FEDORA_VERSION has $package $stable, we build $ours"
    exit 4
fi

raw=$(latest quay.io/fedora/fedora:rawhide "$package")
if [ -z "$raw" ]; then echo "$name: neither Fedora $FEDORA_VERSION nor Rawhide ships $package"; exit 0; fi
if [ "$(vercmp "$raw" "$ours")" = -1 ]; then echo "$name: Rawhide has $package $raw, older than ours ($ours)"; exit 0; fi

series=$(sed -E 's/^([0-9]+\.[0-9]+).*/\1/' <<<"$raw")
echo "$name: Rawhide ships $package $raw; following it (series $series)"
printf 'package=%s\nseries=%s\n' "$package" "$series" > "$dir/RAWHIDE"
mv "$dir/FEDORA-GAP" "$dir/FEDORA-GAP.old"
if "$here/scripts/follow-rawhide.sh" "$name"; then
    rm -f "$dir/FEDORA-GAP.old"
else
    status=$?
    rm -f "$dir/RAWHIDE"; mv "$dir/FEDORA-GAP.old" "$dir/FEDORA-GAP"
    git -C "$here" checkout -- "specs/oculus-$name" 2>/dev/null || true
    echo "$name: switching to Rawhide failed (status $status), staying on our spec" >&2
    exit 1
fi

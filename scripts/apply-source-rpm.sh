#!/bin/bash
# Usage: scripts/apply-source-rpm.sh <name> <source.rpm>
# Puts a Fedora source package into specs/oculus-<name> (spec and sources), as a rebuild with an ".oculus1" release.
# specs/oculus-<name>/RAWHIDE says which source package it is and which version series are accepted:
#     package=glib2
#     series=2.91 2.92
# Our own patches in that directory are kept and added to the new spec: oculus-*.patch changes what we ship,
# build-*.patch only gets the package through our build (it does not keep the rebuild alive once Fedora catches up). Does not check signatures
# (scripts/follow-rawhide.sh does). Never downgrades. Needs rpm and rpm2archive; SPECS_DIR overrides specs/.
# Exit status: 0 updated or already current, 3 the version is outside the accepted series, 1 anything else.
set -euo pipefail
name=${1:?package name, e.g. glib2}
srpm=$(realpath "${2:?source rpm}")
[[ $name =~ ^[a-z0-9-]+$ ]] || { echo "refusing odd name: $name" >&2; exit 1; }
cd "$(dirname "$0")/.."
dir=${SPECS_DIR:-specs}/oculus-$name
spec=$dir/oculus-$name.spec

package=$(sed -n 's/^package=//p' "$dir/RAWHIDE")
series=$(sed -n 's/^series=//p' "$dir/RAWHIDE")
[ -n "$package" ] && [ -n "$series" ] || { echo "$dir/RAWHIDE needs package= and series=" >&2; exit 1; }

header() { rpm -qp --nosignature --qf "%{$1}" "$srpm"; }
found=$(header NAME) version=$(header VERSION) release=$(header RELEASE)
release=${release%.fc*}
[ "$found" = "$package" ] || { echo "expected a $package source package, got $found" >&2; exit 1; }
# Both end up in a spec file and in an rpm expression, so they have to look like what they claim to be
safe='^[A-Za-z0-9._~^+]+$'
[[ $version =~ $safe && $release =~ $safe ]] || { echo "refusing odd version: $version-$release" >&2; exit 1; }

accepted=0
for s in $series; do [[ $version == "$s" || $version == "$s".* ]] && accepted=1; done
[ "$accepted" = 1 ] || { echo "$name: $version is outside the accepted series ($series)"; exit 3; }

vercmp() { rpm --eval "%{lua:print(rpm.vercmp('$1', '$2'))}"; }
if [ -f "$spec" ]; then
    current_version=$(sed -n 's/^Version: *//p' "$spec")
    current_release=$(sed -n 's/^Release: *\(.*\)\.oculus[0-9]*%{?dist}$/\1/p' "$spec")
    [[ $current_version =~ $safe && $current_release =~ $safe ]] || { echo "cannot read the version in $spec" >&2; exit 1; }
    order=$(vercmp "$version" "$current_version")
    [ "$order" != 0 ] || order=$(vercmp "$release" "$current_release")
    if [ "$order" != 1 ]; then
        echo "$name already at $current_version-$current_release (offered $version-$release)"
        exit 0
    fi
fi

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
rpm2archive - < "$srpm" | tar -xz -C "$work"
[ -f "$work/$package.spec" ] || { echo "no $package.spec in $srpm" >&2; exit 1; }
new=$work/oculus-$name.spec
mv "$work/$package.spec" "$new"

grep -q '^Release:' "$new" && grep -q '^%changelog' "$new" || { echo "unexpected spec layout" >&2; exit 1; }
sed -i "s/^Release:.*/Release:        $release.oculus1%{?dist}/" "$new"
for patch in "$dir"/oculus-*.patch "$dir"/build-*.patch; do
    [ -e "$patch" ] || continue
    last=$(grep -nE '^(Source|Patch)[0-9]*:' "$new" | tail -1 | cut -d: -f1)
    sed -i "${last}a Patch:          $(basename "$patch")" "$new"
done
entry="* $(LC_ALL=C date -u '+%a %b %d %Y') Oculus Desktop <noreply@oculus-desktop.invalid> - $version-$release.oculus1"
sed -i "/^%changelog/a $entry\\n- Rebuild of Fedora Rawhide's $package $version-$release\\n" "$new"

# A FETCH marker keeps the source archives out of the repository (GitHub refuses files over 100 MB, and OpenVINO alone
# is 430 MB): the spec's URL sources (a literal URL or one starting with %{url}) are downloaded when the package is built (scripts/local-build.sh runs spectool).
if [ -f "$dir/FETCH" ]; then
    while read -r url; do
        base=${url##*/}
        # Macros in a file name become wildcards: onednn-%{sub %{commit} 1 7}.tar.gz -> onednn-*.tar.gz
        pattern=$(sed -E 's/%\{[^{}]*(\{[^{}]*\}[^{}]*)*\}/*/g' <<<"$base")
        for f in "$work"/$pattern; do [ -f "$f" ] && rm -f "$f"; done
    done < <(sed -nE 's/^Source[0-9]*:[[:space:]]*(.*(:\/\/|%\{url\}).*)$/\1/p' "$new")
fi

# Replace the previous sources; the markers and our own patches stay
find "$dir" -maxdepth 1 -type f ! -name RAWHIDE ! -name REBUILD ! -name FETCH ! -name 'oculus-*.patch' ! -name 'build-*.patch' -delete
cp "$work"/* "$dir/"
echo "$name: now $version-$release.oculus1"

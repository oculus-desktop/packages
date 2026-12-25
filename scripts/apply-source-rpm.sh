#!/bin/bash
# Usage: scripts/apply-source-rpm.sh <name> <source.rpm>
# Puts a Fedora source package into specs/oculus-<name> (spec and sources), as a rebuild with an ".oculus1" release.
# specs/oculus-<name>/RAWHIDE (or FEDORA, set MARKER=FEDORA: the Fedora we ship, see scripts/follow-fedora.sh) says which
# source package it is and which version series are accepted (a FEDORA marker may leave series out: any version):
#     package=glib2
#     series=2.91 2.92
# spec-overlay.diff (our changes to the spec itself, scripts/apply-spec-overlay.sh) is applied to the new spec first. Our own patches in that directory are kept and added to the new spec: oculus-*.patch changes what we ship,
# build-*.patch only gets the package through our build (it does not keep the rebuild alive once Fedora catches up). Does not check signatures
# (scripts/follow-rawhide.sh does).
# A package with a FEDORA-FILES list (the files the last source package brought, written here for FEDORA markers) may
# keep any file of ours under any name: only listed files are replaced. Without the list, everything goes but the markers,
# oculus-*.patch and build-*.patch. Never downgrades. Needs rpm and rpm2archive; SPECS_DIR overrides specs/.
# Exit status: 0 updated or already current, 3 the version is outside the accepted series, 1 anything else.
set -euo pipefail
name=${1:?package name, e.g. glib2}
srpm=$(realpath "${2:?source rpm}")
[[ $name =~ ^[a-z0-9-]+$ ]] || { echo "refusing odd name: $name" >&2; exit 1; }
cd "$(dirname "$0")/.."
dir=${SPECS_DIR:-specs}/oculus-$name
spec=$dir/oculus-$name.spec
marker=${MARKER:-RAWHIDE}
[ "$marker" = RAWHIDE ] || [ "$marker" = FEDORA ] || { echo "MARKER is RAWHIDE or FEDORA" >&2; exit 1; }
source_name=Rawhide
[ "$marker" = FEDORA ] && source_name=Fedora

package=$(sed -n 's/^package=//p' "$dir/$marker")
series=$(sed -n 's/^series=//p' "$dir/$marker")
[ -n "$package" ] || { echo "$dir/$marker needs package=" >&2; exit 1; }
[ -n "$series" ] || [ "$marker" = FEDORA ] || { echo "$dir/$marker needs series=" >&2; exit 1; }

header() { rpm -qp --nosignature --qf "%{$1}" "$srpm"; }
found=$(header NAME) version=$(header VERSION) release=$(header RELEASE)
release=${release%.fc*}
[ "$found" = "$package" ] || { echo "expected a $package source package, got $found" >&2; exit 1; }
# Both end up in a spec file and in an rpm expression, so they have to look like what they claim to be
safe='^[A-Za-z0-9._~^+]+$'
[[ $version =~ $safe && $release =~ $safe ]] || { echo "refusing odd version: $version-$release" >&2; exit 1; }

accepted=0
[ -n "$series" ] || accepted=1
for s in $series; do [[ $version == "$s" || $version == "$s".* ]] && accepted=1; done
[ "$accepted" = 1 ] || { echo "$name: $version is outside the accepted series ($series)"; exit 3; }

vercmp() { rpm --eval "%{lua:print(rpm.vercmp('$1', '$2'))}"; }
if [ -f "$spec" ]; then
    current_version=$(sed -n 's/^Version:[[:space:]]*//p' "$spec")
    # A version built from macros (flatpak's) has to be expanded before it can be compared
    if [[ $current_version == *%* ]]; then
        current_version=$(rpmspec -q --srpm --qf '%{version}' "$spec" 2>/dev/null)
    fi
    current_release=$(sed -n 's/^Release:[[:space:]]*\(.*\)\.oculus[0-9]*%{?dist}$/\1/p' "$spec")
    [[ $current_version =~ $safe && $current_release =~ $safe ]] || { echo "cannot read the version in $spec" >&2; exit 1; }
    # A rebuild raised above Fedora's version ("0.1.10^really0.1.9") stands for the version after ^really
    if [[ $current_version == *^really* && $version != *^really* ]]; then
        current_version=${current_version##*^really}
    fi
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

# Our changes to Fedora's spec (spec-overlay.diff) go on first, so one that no longer applies stops us with the package untouched
scripts/apply-spec-overlay.sh "$dir" "$new"
grep -q '^Release:' "$new" && grep -q '^%changelog' "$new" || { echo "unexpected spec layout" >&2; exit 1; }
sed -i "s/^Release:.*/Release:        $release.oculus1%{?dist}/" "$new"
listed=$dir/FEDORA-FILES
from_fedora() { [ -f "$listed" ] && grep -qxF -- "$1" "$listed"; }
for patch in "$dir"/oculus-*.patch "$dir"/build-*.patch; do
    [ -e "$patch" ] || continue
    # Fedora names some of its own patches build-*, and an overlay may already list ours
    ! from_fedora "$(basename "$patch")" || continue
    ! grep -qE "^Patch[0-9]*:[[:space:]]*$(basename "$patch" | sed 's/[.+^]/\\&/g')[[:space:]]*$" "$new" || continue
    last=$(grep -nE '^(Source|Patch)[0-9]*:' "$new" | tail -1 | cut -d: -f1)
    sed -i "${last}a Patch:          $(basename "$patch")" "$new"
done
entry="* $(LC_ALL=C date -u '+%a %b %d %Y') Oculus Desktop <noreply@oculus-desktop.invalid> - $version-$release.oculus1"
sed -i "/^%changelog/a $entry\\n- Rebuild of $source_name's $package $version-$release\\n" "$new"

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

# Replace the previous sources; the markers and our own files stay
if [ -f "$listed" ]; then
    while IFS= read -r file; do
        [[ -z $file || $file == */* ]] || rm -f -- "$dir/$file"
    done < "$listed"
else
    find "$dir" -maxdepth 1 -type f ! -name RAWHIDE ! -name FEDORA ! -name FEDORA-GAP ! -name REBUILD ! -name FETCH ! -name spec-overlay.diff ! -name 'oculus-*.patch' ! -name 'build-*.patch' -delete
fi
if [ "$marker" = FEDORA ]; then
    find "$work" -maxdepth 1 -type f ! -name "oculus-$name.spec" -printf '%f\n' | LC_ALL=C sort > "$listed"
fi
cp "$work"/* "$dir/"
echo "$name: now $version-$release.oculus1"

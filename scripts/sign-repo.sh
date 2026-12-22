#!/bin/bash
# Sign every RPM in a repo directory and its metadata with the packages key, then check the result against the public
# key committed in signing/. Signing the copy that gets published (not the cache) keeps the cached RPMs unsigned, and
# signs RPMs carried over from earlier builds too.
# Usage: RPM_SIGNING_KEY=... RPM_SIGNING_PASSPHRASE=... scripts/sign-repo.sh <repo-dir>
# RPM_SIGNING_KEY is the armored signing subkey (gpg --export-secret-subkeys). See docs/adr/0034-signed-packages.md.
set -euo pipefail
repo=$(cd "${1:?repo dir}" && pwd)
here=$(cd "$(dirname "$0")/.." && pwd)
: "${RPM_SIGNING_KEY:?RPM_SIGNING_KEY is not set}" "${RPM_SIGNING_PASSPHRASE:?RPM_SIGNING_PASSPHRASE is not set}"

exec podman run --rm -e RPM_SIGNING_KEY -e RPM_SIGNING_PASSPHRASE \
    -v "$repo":/repo:Z -v "$here/signing":/signing:ro,Z quay.io/fedora/fedora:45 bash -euc '
dnf -y -q install rpm-sign gnupg2 createrepo_c >/dev/null
export GNUPGHOME=$(mktemp -d); chmod 700 "$GNUPGHOME"
printf "%s\n" "$RPM_SIGNING_KEY" | gpg --batch --quiet --import
umask 077; printf "%s" "$RPM_SIGNING_PASSPHRASE" > /tmp/passphrase
fpr=$(gpg --list-secret-keys --with-colons | awk -F: "/^fpr/ { print \$10; exit }")
cat > ~/.rpmmacros <<MACROS
%_gpg_name $fpr
%_gpg_digest_algo sha256
%_gpg_sign_cmd_extra_args --batch --pinentry-mode loopback --passphrase-file /tmp/passphrase
MACROS

find /repo -name "*.rpm" -print0 | xargs -0 -n 50 rpmsign --resign >/dev/null
rm -rf /repo/repodata
createrepo_c --quiet /repo
gpg --batch --yes --pinentry-mode loopback --passphrase-file /tmp/passphrase --detach-sign --armor -u "$fpr" /repo/repodata/repomd.xml

# Check: every RPM verifies against the committed public key, and an unsigned one would be reported
rpm --import /signing/RPM-GPG-KEY-oculus-desktop
bad=$(find /repo -name "*.rpm" -print0 | xargs -0 rpm -K 2>&1 | grep -v "digests signatures OK" || true)
if [ -n "$bad" ]; then echo "sign-repo: RPMs that do not verify:"; echo "$bad"; exit 1
fi
gpg --batch --no-default-keyring --keyring /tmp/pub.kbx --import /signing/RPM-GPG-KEY-oculus-desktop 2>/dev/null
gpg --batch --no-default-keyring --keyring /tmp/pub.kbx --verify /repo/repodata/repomd.xml.asc /repo/repodata/repomd.xml
echo "sign-repo: $(find /repo -name "*.rpm" | wc -l) RPMs and the repodata are signed and verify"
shred -u /tmp/passphrase
'

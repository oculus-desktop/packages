#!/bin/bash
# Create the COPR project and queue every package in build-order.txt, chained so each
# build starts after the previous one finishes (later packages BuildRequire earlier ones).
# Prereq: a Fedora account and an API token saved at ~/.config/copr
#         (https://copr.fedorainfracloud.org/api/). Needs copr-cli (dnf install copr-cli).
# Usage: scripts/setup-copr.sh [owner]   (default owner: oculus-desktop group, or your user)
set -euo pipefail
OWNER=${1:-@oculus-desktop}; PROJECT=pantheon; REPO=https://github.com/oculus-desktop/packages
cd "$(dirname "$0")/.."
copr-cli create --chroot fedora-45-x86_64 --chroot fedora-rawhide-x86_64 \
  --description "Pantheon desktop for Oculus Desktop (forks of elementary)" \
  --instructions "See https://github.com/oculus-desktop/packages" \
  --enable-net on "$OWNER/$PROJECT" || echo "project exists, continuing"
prev=""
while read -r n; do
  [ -z "$n" ] && continue
  copr-cli add-package-scm "$OWNER/$PROJECT" --name "oculus-$n" --clone-url "$REPO" \
    --method make_srpm --spec "specs/oculus-$n/oculus-$n.spec" 2>/dev/null \
  || copr-cli edit-package-scm "$OWNER/$PROJECT" --name "oculus-$n" --clone-url "$REPO" \
    --method make_srpm --spec "specs/oculus-$n/oculus-$n.spec"
  id=$(copr-cli build-package "$OWNER/$PROJECT" --name "oculus-$n" --nowait ${prev:+--after-build-id "$prev"} \
        | grep -oE 'Created builds: [0-9]+' | grep -oE '[0-9]+')
  echo "queued oculus-$n as build $id"; prev=$id
done < build-order.txt
echo "Repo URL: https://download.copr.fedorainfracloud.org/results/${OWNER#@}/$PROJECT/"

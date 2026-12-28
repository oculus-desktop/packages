set -e
dnf -y -q install rpmautospec rpm-build git >/dev/null 2>&1
rpm -q rpmautospec
git config --global user.name "Test Dev"; git config --global user.email dev@example.invalid
git config --global init.defaultBranch main; git config --global --add safe.directory '*'
mk() { printf 'Name: t\nVersion: %s\nRelease: %s\nSummary: s\nLicense: MIT\nBuildArch: noarch\n%%description\nd\n%%files\n%%changelog\n%%autochangelog\n' "$1" "$2" > oculus-t.spec; }
rm -rf /tmp/r; mkdir /tmp/r; cd /tmp/r; git init -q
echo a > code; git add .; git commit -qm "Code from before the spec existed"
printf '* Mon Dec 01 2026 Oculus Desktop <n@x.invalid> - 9.0.0-17\n- Old manual entry\n' > changelog
mk 9.0.0 '18%{?dist}'; git add .; git commit -qm "Add the spec"
echo b >> code; git commit -qam "Fix a thing with 100% coverage"
echo c >> code; git commit -qam "Tidy" -m "[skip changelog]"
git tag 9.0.0-19
echo d >> code; git commit -qam "Another fix"
echo "--- literal Release, processed at HEAD"
rpmautospec process-distgit oculus-t.spec /tmp/out.spec && sed -n '/^Release/p;/^%changelog/,$p' /tmp/out.spec
rpmspec -P /tmp/out.spec >/dev/null && echo parses
echo "--- shallow/dirty: exported tree without .git"
mkdir -p /tmp/x; git archive HEAD | tar x -C /tmp/x; cd /tmp/x; rpmautospec process-distgit oculus-t.spec /tmp/out2.spec && sed -n '/^%changelog/,$p' /tmp/out2.spec
echo "--- %autorelease -b 18"
cd /tmp/r; mk 9.0.0 '%autorelease -b 18'; git commit -qam "Use autorelease"
rpmautospec process-distgit oculus-t.spec /tmp/out3.spec && sed -n '/release_number/p;/^Release/p;/^%changelog/,$p' /tmp/out3.spec
rpmautospec calculate-release . || true

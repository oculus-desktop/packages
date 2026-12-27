# zypak: lets Chromium and Electron apps run their sandbox inside Flatpak (org.chromium.Chromium.BaseApp and the Electron
# BaseApp carry it on Flathub). Our runtimes install it so that every app shares one copy. Fedora has no package.
# The three lines below are kept by scripts/follow-upstream-release.sh (.github/workflows/follow-upstream.yml).
%global tag v2025.09
%global commit 693a71c5ffa80ec9c9ce2ae03b1ccc493c698e53
# git submodule of zypak, not part of GitHub's source archive
%global nickle_commit 0ac7f5dbf659caa8d1d45cb57e942f2bc565da1e

Name:           zypak
Version:        2025.09
Release:        1.oculus2%{?dist}
Summary:        Run Chromium-based applications' sandbox inside Flatpak
License:        BSD-3-Clause
URL:            https://github.com/refi64/zypak
Source0:        https://github.com/refi64/zypak/archive/%{commit}/zypak-%{commit}.tar.gz
Source1:        https://github.com/refi64/nickle/archive/%{nickle_commit}/nickle-%{nickle_commit}.tar.gz
# Chromium built against glibc 2.33 or later (Fedora's CEF) looks for its sandbox helper with stat64
Patch0:         zypak-hook-stat64.patch

BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  pkgconfig(dbus-1)
BuildRequires:  pkgconfig(libsystemd)

%description
zypak replaces the Chromium sandbox helper with one that works inside a Flatpak sandbox. Chromium and Electron apps are
started through zypak-wrapper.

%prep
%setup -q -n zypak-%{commit}
%patch -P0 -p1
tar -xzf %{SOURCE1} --strip-components=1 -C nickle
# The version comes from git upstream; a new compiler's warnings must not stop an automatic update
sed -i -e 's/$(shell git describe --tags --dirty)/%{tag}/' -e 's/-Wall -Werror/-Wall/' Makefile
sed -i -e 's/^include rules.mk/CXXFLAGS += $(RPM_CXXFLAGS)\n\n&/' Makefile

%build
make %{?_smp_mflags} RPM_CXXFLAGS="%{build_cxxflags} %{build_ldflags}" all

%install
# zypak-wrapper looks for its programs next to itself and its libraries in ../lib (not lib64)
install -Dm755 zypak-wrapper.sh %{buildroot}%{_prefix}/bin/zypak-wrapper.sh
ln -s zypak-wrapper.sh %{buildroot}%{_prefix}/bin/zypak-wrapper
install -Dm755 -t %{buildroot}%{_prefix}/bin build/zypak-helper build/zypak-sandbox
install -Dm755 -t %{buildroot}%{_prefix}/lib build/libzypak-preload-*.so

%files
%license LICENSE
%{_prefix}/bin/zypak-wrapper
%{_prefix}/bin/zypak-wrapper.sh
%{_prefix}/bin/zypak-helper
%{_prefix}/bin/zypak-sandbox
%{_prefix}/lib/libzypak-preload-*.so

%changelog
* Sun Dec 27 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 2025.09-1.oculus2
- Fake the sandbox helper for stat64 too, for CEF built against glibc 2.33 or later

* Tue Dec 15 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 2025.09-1.oculus1
- Initial package

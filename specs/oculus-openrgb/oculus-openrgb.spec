# Oculus Desktop's rebuild of Fedora's openrgb at a newer upstream release. Fedora's 1.0~rc2 server lets a network client
# or local user gain root (https://security.opensuse.org/2026/08/25/openrgb-remote-vulnerabilities.html). Written by
# hand; sources are vendored next to the spec.
%global upstream release_1.1

# As in Fedora
ExcludeArch:    %{ix86}

Name:           openrgb
Version:        1.1
Release:        1.oculus2%{?dist}
Summary:        Open source RGB lighting control
License:        GPL-2.0-only AND GPL-3.0-or-later
URL:            https://openrgb.org
Source0:        https://gitlab.com/CalcProgrammer1/OpenRGB/-/archive/%{upstream}/OpenRGB-%{upstream}.tar.gz
Source1:        oculus-openrgb.service
Source2:        oculus-openrgb.sysusers
Source3:        oculus-openrgb.modules
Source4:        oculus-udev-rules.sh
Patch:          oculus-openrgb-unix-socket.patch
Patch:          oculus-openrgb-acer-no-shifting.patch
Patch:          oculus-openrgb-lenovo-4zone-ids.patch
Patch:          oculus-openrgb-i2c-switch.patch
# Sleep instead of polling every millisecond when a device has nothing to write
Patch:          oculus-openrgb-idle-wait.patch

BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  systemd-rpm-macros
BuildRequires:  mbedtls-devel
BuildRequires:  pkgconfig(hidapi-hidraw)
BuildRequires:  pkgconfig(libusb-1.0)
BuildRequires:  pkgconfig(Qt6Core)
BuildRequires:  pkgconfig(Qt6Widgets)
BuildRequires:  pkgconfig(Qt6DBus)
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-linguist
Requires:       %{name}-udev-rules = %{version}-%{release}
Provides:       bundled(hueplusplus) = 1.2.0
Provides:       bundled(libcmmk)

%description
The OpenRGB device server, run by Oculus Lighting as an unprivileged service on a private Unix socket. OpenRGB's own
window is not shipped as an application.

%package        udev-rules
Summary:        Udev rules for %{name}
BuildArch:      noarch
Requires:       systemd-udev

%description    udev-rules
Gives the oculus-rgb group access to RGB lighting devices and SMBus.

%prep
%autosetup -p1 -n OpenRGB-%{upstream}
rm -rf dependencies/hidapi dependencies/hidapi-win dependencies/libusb-* dependencies/mbedtls-*

%build
%{qmake_qt6} OpenRGB.pro
%make_build

%install
%make_install INSTALL_ROOT=%{buildroot}
# No launcher, and our own service in place of upstream's (root, TCP)
rm -r %{buildroot}%{_datadir}/applications %{buildroot}%{_datadir}/icons %{buildroot}%{_metainfodir}
rm %{buildroot}%{_unitdir}/openrgb.service %{buildroot}%{_tmpfilesdir}/openrgb.conf
mv %{buildroot}%{_bindir}/OpenRGB %{buildroot}%{_bindir}/openrgb 2>/dev/null || :
install -Dpm0644 %{SOURCE1} %{buildroot}%{_unitdir}/oculus-openrgb.service
install -Dpm0644 %{SOURCE2} %{buildroot}%{_sysusersdir}/oculus-openrgb.conf
install -Dpm0644 %{SOURCE3} %{buildroot}%{_modulesloaddir}/oculus-openrgb.conf
mkdir -p udev-config
%{buildroot}%{_bindir}/openrgb --config udev-config --generate-udev-rules generated.rules
mkdir -p %{buildroot}%{_udevrulesdir}
sh %{SOURCE4} generated.rules %{buildroot}%{_udevrulesdir}/60-openrgb.rules

%check
udevadm verify %{buildroot}%{_udevrulesdir}/60-openrgb.rules || :
grep -qi '"0c\?f2\|0CF2' %{buildroot}%{_udevrulesdir}/60-openrgb.rules
grep -qi 'c985' %{buildroot}%{_udevrulesdir}/60-openrgb.rules

%files
%license LICENSE
%doc README.md
%{_bindir}/openrgb
%{_unitdir}/oculus-openrgb.service
%{_sysusersdir}/oculus-openrgb.conf
%{_modulesloaddir}/oculus-openrgb.conf

%files udev-rules
%license LICENSE
%{_udevrulesdir}/60-openrgb.rules

%changelog
* Sun Dec 27 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 1.1-1.oculus2
- Device threads sleep until there is an update instead of polling

* Mon Dec 14 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 1.1-1.oculus1
- Upstream 1.1, run unprivileged on a Unix socket

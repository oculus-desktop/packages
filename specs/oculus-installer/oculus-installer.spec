# Hand maintained (scripts/gen-specs.py skips it, see EXPLICIT there): explicit %files, no catch-all globs.
%global upstream_name installer

Name:           oculus-installer
Version:        8.1.3
Release:        1%{?dist}
Summary:        Oculus Desktop installer (bootc backend)
License:        GPL-3.0-or-later
URL:            https://github.com/oculus-desktop/oculus-installer
Source0:        %{url}/archive/refs/tags/8.1.3-oculus.1.tar.gz#/oculus-installer-8.1.3-oculus.1.tar.gz

BuildRequires:  meson
BuildRequires:  gcc
BuildRequires:  vala
BuildRequires:  gettext
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib
BuildRequires:  iso-codes-devel
BuildRequires:  systemd-rpm-macros
BuildRequires:  pkgconfig(gee-0.8)
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gobject-2.0)
BuildRequires:  pkgconfig(granite-7)
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(gtk4-wayland)
BuildRequires:  pkgconfig(gtk4-x11)
BuildRequires:  pkgconfig(json-glib-1.0)
BuildRequires:  pkgconfig(libadwaita-1)
BuildRequires:  pkgconfig(pantheon-wayland-1)
BuildRequires:  pkgconfig(pwquality)
BuildRequires:  pkgconfig(systemd)
BuildRequires:  pkgconfig(x11)
BuildRequires:  pkgconfig(xkbregistry)

# Runs on the Live ISO only: it wipes disks and deploys the offline os-image with bootc
Requires:       bootc
Requires:       podman
Requires:       cryptsetup
Requires:       util-linux
Requires:       udisks2
Requires:       gdisk
Requires:       parted
Requires:       dosfstools
Requires:       e2fsprogs
Requires:       btrfs-progs
Requires:       xfsprogs
Requires:       gparted
Requires:       polkit
Requires:       gnome-session
Requires:       oculus-gala
Requires:       oculus-pantheon-wayland

%description
Step by step installer for Oculus Desktop, a downstream fork of elementary/installer. The distinst
backend is replaced by a bootc backend: it partitions the target disk (optionally LUKS2 encrypted)
and runs bootc install to-filesystem from the offline os-image embedded in the Live ISO.

%prep
%autosetup -n oculus-installer-8.1.3-oculus.1

%build
%meson
%meson_build

%check
%meson_test

%install
%meson_install
%find_lang io.oculusdesktop.installer

%files -f io.oculusdesktop.installer.lang
%license COPYING
%doc README.md
%{_bindir}/io.oculusdesktop.installer
%{_bindir}/io.oculusdesktop.installer-daemon
%{_sysconfdir}/xdg/autostart/org.gnome.SettingsDaemon.MediaKeys-installer.desktop
%{_sysconfdir}/xdg/autostart/org.gnome.SettingsDaemon.Power-installer.desktop
%{_sysconfdir}/xdg/autostart/org.gnome.SettingsDaemon.XSettings-installer.desktop
%{_unitdir}/io.oculusdesktop.InstallerDaemon.service
%{_userunitdir}/gnome-session@installer.target.d/session.conf
%{_userunitdir}/io.oculusdesktop.installer.compositor@wayland.service
%{_userunitdir}/io.oculusdesktop.installer.service
%{_userunitdir}/io.oculusdesktop.installer.target
%{_datadir}/applications/io.oculusdesktop.installer.desktop
%{_datadir}/dbus-1/system.d/io.oculusdesktop.InstallerDaemon.conf
%{_datadir}/glib-2.0/schemas/installer-default-settings.gschema.override
%{_datadir}/gnome-session/sessions/installer.session
%{_datadir}/icons/hicolor/16x16/apps/io.oculusdesktop.installer.svg
%{_datadir}/icons/hicolor/16x16@2/apps/io.oculusdesktop.installer.svg
%{_datadir}/icons/hicolor/24x24/apps/io.oculusdesktop.installer.svg
%{_datadir}/icons/hicolor/24x24@2/apps/io.oculusdesktop.installer.svg
%{_datadir}/icons/hicolor/32x32/apps/io.oculusdesktop.installer.svg
%{_datadir}/icons/hicolor/32x32@2/apps/io.oculusdesktop.installer.svg
%{_datadir}/icons/hicolor/48x48/apps/io.oculusdesktop.installer.svg
%{_datadir}/icons/hicolor/48x48@2/apps/io.oculusdesktop.installer.svg
%{_datadir}/icons/hicolor/64x64/apps/io.oculusdesktop.installer.svg
%{_datadir}/icons/hicolor/64x64@2/apps/io.oculusdesktop.installer.svg
%{_datadir}/icons/hicolor/128x128/apps/io.oculusdesktop.installer.svg
%{_datadir}/icons/hicolor/128x128@2/apps/io.oculusdesktop.installer.svg
%{_datadir}/metainfo/io.oculusdesktop.installer.metainfo.xml
%{_datadir}/polkit-1/actions/io.oculusdesktop.installer.policy
%{_datadir}/wayland-sessions/installer.desktop

%changelog
* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.1.3-1
- Initial package from fork tag 8.1.3-oculus.1 (bootc backend replaces distinst)

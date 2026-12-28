# Hand maintained (scripts/gen-specs.py skips it, see EXPLICIT there): explicit %files, no catch-all globs.
%global upstream_name installer
%global upstream_version 9.0.0

Name:           oculus-installer
Version:        27.0
Release:        16%{?dist}
Summary:        Oculus Desktop installer (bootc backend)
License:        GPL-3.0-or-later
URL:            https://github.com/oculus-desktop/oculus-installer
Source0:        %{url}/archive/refs/tags/27.0-16.tar.gz#/oculus-installer-27.0-16.tar.gz

BuildRequires:  dbus-daemon
BuildRequires:  meson
BuildRequires:  gcc
BuildRequires:  vala
BuildRequires:  gettext
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib
BuildRequires:  iso-codes-devel
BuildRequires:  systemd-rpm-macros
BuildRequires:  pkgconfig(cairo)
BuildRequires:  pkgconfig(gee-0.8)
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gobject-2.0)
BuildRequires:  pkgconfig(granite-7)
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(gtk4-wayland)
BuildRequires:  pkgconfig(json-glib-1.0)
BuildRequires:  pkgconfig(libnm)
BuildRequires:  pkgconfig(libadwaita-1)
BuildRequires:  pkgconfig(pangocairo)
BuildRequires:  pkgconfig(pantheon-wayland-1)
BuildRequires:  pkgconfig(pwquality)
BuildRequires:  pkgconfig(switchboard-3)
BuildRequires:  pkgconfig(systemd)
BuildRequires:  pkgconfig(xkbregistry)

# Runs on the Live ISO only: it wipes disks and deploys the offline os-image with bootc
Requires:       podman
Requires:       cryptsetup
Requires:       util-linux
Requires:       attr
Requires:       udisks2
Requires:       gdisk
Requires:       parted
Requires:       dosfstools
Requires:       e2fsprogs
Requires:       btrfs-progs
Requires:       xfsprogs
# The partition editor, and the drive type icons. The tools it recommends are needed on the installer medium,
# which skips weak dependencies.
Requires:       oculus-settings-disks
Requires:       exfatprogs
Requires:       ntfsprogs
Requires:       polkit
Requires:       gnome-session
Requires:       oculus-gala
Requires:       oculus-pantheon-wayland

%description
Step by step installer for Oculus Desktop, which originated at elementary OS and is now maintained by Oculus. The distinst
backend is replaced by a bootc backend: it partitions the target disk (optionally LUKS2 encrypted)
and runs bootc install to-filesystem from the offline os-image embedded in the Live ISO.

%prep
%autosetup -n oculus-installer-27.0-16

%build
%meson
%meson_build

%check
%meson_test

%install
%meson_install
%find_lang com.oculusdesktop.installer

%files -f com.oculusdesktop.installer.lang
%license COPYING
%doc README.md
%{_bindir}/com.oculusdesktop.installer
%{_bindir}/com.oculusdesktop.installer-daemon
%{_sysconfdir}/xdg/autostart/org.gnome.SettingsDaemon.MediaKeys-installer.desktop
%{_sysconfdir}/xdg/autostart/org.gnome.SettingsDaemon.Power-installer.desktop
%{_sysconfdir}/xdg/autostart/org.gnome.SettingsDaemon.XSettings-installer.desktop
%{_unitdir}/com.oculusdesktop.InstallerDaemon.service
%{_userunitdir}/gnome-session@installer.target.d/session.conf
%{_userunitdir}/com.oculusdesktop.installer.compositor@wayland.service
%{_userunitdir}/com.oculusdesktop.installer.service
%{_userunitdir}/com.oculusdesktop.installer.target
%{_datadir}/applications/com.oculusdesktop.installer.desktop
%{_datadir}/dbus-1/system.d/com.oculusdesktop.InstallerDaemon.conf
%{_datadir}/glib-2.0/schemas/installer-default-settings.gschema.override
%{_datadir}/gnome-session/sessions/installer.session
%{_datadir}/icons/hicolor/16x16/apps/com.oculusdesktop.installer.svg
%{_datadir}/icons/hicolor/16x16@2/apps/com.oculusdesktop.installer.svg
%{_datadir}/icons/hicolor/24x24/apps/com.oculusdesktop.installer.svg
%{_datadir}/icons/hicolor/24x24@2/apps/com.oculusdesktop.installer.svg
%{_datadir}/icons/hicolor/32x32/apps/com.oculusdesktop.installer.svg
%{_datadir}/icons/hicolor/32x32@2/apps/com.oculusdesktop.installer.svg
%{_datadir}/icons/hicolor/48x48/apps/com.oculusdesktop.installer.svg
%{_datadir}/icons/hicolor/48x48@2/apps/com.oculusdesktop.installer.svg
%{_datadir}/icons/hicolor/64x64/apps/com.oculusdesktop.installer.svg
%{_datadir}/icons/hicolor/64x64@2/apps/com.oculusdesktop.installer.svg
%{_datadir}/icons/hicolor/128x128/apps/com.oculusdesktop.installer.svg
%{_datadir}/icons/hicolor/128x128@2/apps/com.oculusdesktop.installer.svg
%{_datadir}/metainfo/com.oculusdesktop.installer.metainfo.xml
%{_datadir}/polkit-1/actions/com.oculusdesktop.installer.policy
%{_datadir}/wayland-sessions/installer.desktop

%changelog
* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-16
- Keep the RPM spec beside the source
- Docs: maintained by Oculus, not a fork [skip ci]

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-15
- test: set up and tear down cases with GLib fixtures

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-14
- fix: do not crash when "Try Installing Again" is pressed early

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-13
- test: cover the daemon and the wizard against fake disks

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-12
- ci: release from a green main
- test: install what the smoke test reads at run time in CI
- test: cover recovery keys and boot entries; run tests in CI

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-11
- Encrypt the drive by default, unlocked by the security chip where possible

* Sat Dec 19 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-10
- Word recovery keys; prefer the drive's own encryption

* Thu Dec 17 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-9
- Fix the partition page crashing on large drives and drives with Windows partitions

* Wed Dec 16 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-7
- Partition with the Disks page instead of GParted, encrypt custom layouts, start beside other systems

* Wed Dec 09 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-6
- Merge upstream elementary changes of 2026-12-09: Granite label deprecation fixes

* Tue Dec 08 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-4
- Merge upstream elementary changes of 2026-12-08: drop X11 support

* Sat Dec 05 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-1
- Oculus Desktop 27.0: version and tag 27.0-1 (upstream base 8.1.3); app IDs are com.oculusdesktop.*

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.1.3-2
- Tag 27.0-1: wipe stale signatures on new partitions (fixes reinstall failing with "unknown filesystem type 'swap'")

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.1.3-1
- Initial package from tag 27.0-1 (bootc backend replaces distinst)

# Hand maintained (scripts/gen-specs.py skips it, see EXPLICIT there): explicit %files, no catch-all globs.
%global upstream_name initial-setup
%global upstream_version 8.0.1

Name:           oculus-initial-setup
Version:        27.0
Release:        11%{?dist}
Summary:        Oculus Desktop first-boot setup (systemd-homed accounts)
License:        GPL-3.0-or-later
URL:            https://github.com/oculus-desktop/oculus-initial-setup
Source0:        %{url}/archive/refs/tags/27.0-11.tar.gz#/oculus-initial-setup-27.0-11.tar.gz

BuildRequires:  dbus-daemon
BuildRequires:  meson
BuildRequires:  gcc
BuildRequires:  vala
BuildRequires:  gettext
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib
BuildRequires:  iso-codes-devel
BuildRequires:  python3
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
BuildRequires:  pkgconfig(polkit-gobject-1)
BuildRequires:  pkgconfig(pwquality)
BuildRequires:  pkgconfig(systemd)
BuildRequires:  pkgconfig(x11)
BuildRequires:  pkgconfig(xkbregistry)

Requires:       systemd
Requires:       polkit
Requires:       python3
Requires:       dconf
Requires:       gnome-session
Requires:       gnome-settings-daemon
Requires:       oculus-gala
Requires:       oculus-pantheon-wayland

%description
First-boot setup for Oculus Desktop, which originated at elementary OS and is now maintained by Oculus. It creates the
first user account with systemd-homed through a small root helper started via pkexec.

%prep
%autosetup -n oculus-initial-setup-27.0-11

%build
%meson
%meson_build

%check
%meson_test

%install
%meson_install
%find_lang com.oculusdesktop.initial-setup

%files -f com.oculusdesktop.initial-setup.lang
%license COPYING
%doc README.md
%{_bindir}/com.oculusdesktop.initial-setup
%{_libexecdir}/oculus-initial-setup-apply
%{_userunitdir}/gnome-session@oculus-initial-setup.target.d/session.conf
%{_userunitdir}/com.oculusdesktop.initial-setup.compositor@wayland.service
%{_userunitdir}/com.oculusdesktop.initial-setup.service
%{_userunitdir}/com.oculusdesktop.initial-setup.target
%{_datadir}/applications/com.oculusdesktop.initial-setup.desktop
%{_datadir}/gnome-session/sessions/oculus-initial-setup.session
%{_datadir}/icons/hicolor/16x16/apps/com.oculusdesktop.initial-setup.svg
%{_datadir}/icons/hicolor/16x16@2/apps/com.oculusdesktop.initial-setup.svg
%{_datadir}/icons/hicolor/24x24/apps/com.oculusdesktop.initial-setup.svg
%{_datadir}/icons/hicolor/24x24@2/apps/com.oculusdesktop.initial-setup.svg
%{_datadir}/icons/hicolor/32x32/apps/com.oculusdesktop.initial-setup.svg
%{_datadir}/icons/hicolor/32x32@2/apps/com.oculusdesktop.initial-setup.svg
%{_datadir}/icons/hicolor/48x48/apps/com.oculusdesktop.initial-setup.svg
%{_datadir}/icons/hicolor/48x48@2/apps/com.oculusdesktop.initial-setup.svg
%{_datadir}/icons/hicolor/64x64/apps/com.oculusdesktop.initial-setup.svg
%{_datadir}/icons/hicolor/64x64@2/apps/com.oculusdesktop.initial-setup.svg
%{_datadir}/icons/hicolor/128x128/apps/com.oculusdesktop.initial-setup.svg
%{_datadir}/icons/hicolor/128x128@2/apps/com.oculusdesktop.initial-setup.svg
%{_datadir}/metainfo/com.oculusdesktop.initial-setup.metainfo.xml
%{_datadir}/polkit-1/actions/com.oculusdesktop.initial-setup.policy
%{_datadir}/polkit-1/rules.d/com.oculusdesktop.initial-setup.rules
%{_datadir}/wayland-sessions/oculus-initial-setup.desktop

%changelog
* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-11
- test: build each setup page in a fixture, on a GTestDBus bus of the test's own

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-10
- test: use the GTestUtils assertions instead of plain assert()

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-9
- fix: build the Secure Boot page without a status file

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-8
- ci: release from a green main
- test: cover the setup pages and account creation; compile-check the helper; run tests in CI

* Sat Dec 19 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-7
- New homes are Btrfs subvolumes on an encrypted disk

* Wed Dec 16 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-5
- Always save the account's locale with UTF-8

* Mon Dec 07 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-2
- Never fall back from LUKS to an unencrypted home without the user's confirmation (os-image#4)

* Sat Dec 05 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-1
- Oculus Desktop 27.0: version and tag 27.0-1 (upstream base 8.0.1); app IDs are com.oculusdesktop.*

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.0.1-1
- Initial package from tag 8.0.1-oculus.1 (systemd-homed account creation)

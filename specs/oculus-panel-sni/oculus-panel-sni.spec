# Oculus-original component (no upstream elementary repo): StatusNotifierItem tray for Wingpanel.
%global upstream_name panel-sni

Name:           oculus-panel-sni
Version:        27.0
Release:        6%{?dist}
Summary:        StatusNotifierItem system tray indicator for Wingpanel (Oculus Desktop)
License:        GPL-3.0-or-later
URL:            https://github.com/oculus-desktop/oculus-panel-sni
Source0:        %{url}/archive/refs/tags/27.0-6.tar.gz#/oculus-panel-sni-27.0-6.tar.gz

BuildRequires:  dbus-daemon
BuildRequires:  meson
BuildRequires:  gcc
BuildRequires:  vala
BuildRequires:  gettext
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib
BuildRequires:  pkgconfig(gee-0.8)
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gobject-2.0)
BuildRequires:  pkgconfig(granite-7)
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(wingpanel-9)
Requires:       oculus-wingpanel >= 27.0-12

%description
Wingpanel indicator that hosts org.kde.StatusNotifierWatcher and shows
StatusNotifierItem tray icons, with com.canonical.dbusmenu menus rendered as
native popovers. Lets apps such as Discord, Steam, 1Password, Nextcloud and OBS
show their tray icons.

%prep
%autosetup -n oculus-panel-sni-27.0-6

%build
%meson
%meson_build

%check
%meson_test

%install
%meson_install
for f in COPYING* LICENSE* COPYRIGHT*; do
    if [ -f "$f" ]; then install -Dpm0644 "$f" "%{buildroot}%{_licensedir}/%{name}/$f"; fi
done
find %{buildroot} -type f -o -type l | sed -e 's|^%{buildroot}||' -e '/ /s|.*|"&"|' -e 's|^\(/usr/share/licenses/.*\)$|%%license \1|' > %{name}.files

%files -f %{name}.files

%changelog
* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-6
- perf: rate-limit tray reads, keep unchanged icons and menus

* Sun Dec 27 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-5
- fix: read a tray item once for a burst of its signals
- fix: free closed tray menus and removed tray buttons

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-4
- test: give the tray cases that use the bus a GLib fixture

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-3
- fix: add no tray button for an application that quits while its item is read

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-2
- test: run the tray tests as GLib.Test cases on a GTestDBus bus
- test: use GLib's test assertions
- test: cover the tray against fake status items and menus

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-1
- ci: release from a green main
- ci: run tests on pushes to main and pull requests

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 0.1.3-1
- Tray items match native indicators' spacing, highlight and click behaviour (0.1.3)

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 0.1.2-1
- Show each tray item's own icon when apps share an icon name (0.1.2)

* Sat Dec 05 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 0.1.1-1
- Prefetch and cache tray menus; never show a blank popover (0.1.1)

* Sat Dec 05 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 0.1.0-1
- Initial package

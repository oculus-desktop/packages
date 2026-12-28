%global upstream_name settings-screentime-limits
%global upstream_version 8.0.2

Name:           oculus-settings-screentime-limits
Version:        27.0
Release:        15%{?dist}
Summary:        Oculus Desktop settings-screentime-limits
License:        GPL-3.0-or-later
URL:            https://github.com/oculus-desktop/oculus-settings-screentime-limits
Source0:        %{url}/archive/refs/tags/27.0-15.tar.gz#/oculus-settings-screentime-limits-27.0-15.tar.gz

BuildRequires:  meson
BuildRequires:  gcc
BuildRequires:  vala
BuildRequires:  gettext
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib
BuildRequires:  pkgconfig(accountsservice)
BuildRequires:  pkgconfig(appstream) >= 1.0
BuildRequires:  pkgconfig(flatpak)
BuildRequires:  pkgconfig(gee-0.8)
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gobject-2.0)
BuildRequires:  pkgconfig(json-glib-1.0)
BuildRequires:  pkgconfig(granite-7)
BuildRequires:  pkgconfig(marble-7)
BuildRequires:  pkgconfig(marble-core-1)
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(libadwaita-1)
BuildRequires:  pkgconfig(malcontent-0)
BuildRequires:  pkgconfig(polkit-gobject-1)
BuildRequires:  pkgconfig(switchboard-3)

# View Screen on a managed computer
Requires:       /usr/bin/xfreerdp
Requires:       malcontent
# Linking computers (the Other Computers page)
Requires:       oculus-family
Requires:       openssh-clients
Requires:       accountsservice
Requires:       polkit

%description
settings-screentime-limits Oculus: time limits use malcontent session limits (no /etc writes; one daily window).
It originated at elementary OS (https://github.com/elementary/settings-screentime-limits), has been heavily
modified and is now maintained by Oculus Desktop.

%prep
%autosetup -n oculus-settings-screentime-limits-27.0-15

%build
%meson 
%meson_build

%install
%meson_install
# Oculus Desktop: our repositories carry the Oculus AppStream metadata themselves (developer, links, credit to elementary, Inc.).
# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.
find %{buildroot} \( -name '*.metainfo.xml' -o -name '*.appdata.xml' \) -exec sed -z -i -e 's|\n *<screenshots>.*</screenshots>||' {} +
# Ship the upstream license text(s) with the package so upstream copyright and licensing stay visible.
for f in COPYING* LICENSE* COPYRIGHT*; do
    if [ -f "$f" ]; then install -Dpm0644 "$f" "%{buildroot}%{_licensedir}/%{name}/$f"; fi
done
# TODO: replace the generated file list with explicit %files entries.
find %{buildroot} -type f -o -type l | sed -e 's|^%{buildroot}||' -e 's|^\(/usr/share/man/man.*\)$|\1*|' -e '/ /s|.*|"&"|' -e 's|^\(/usr/share/licenses/.*\)$|%%license \1|' > %{name}.files

%files -f %{name}.files

%changelog
* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-15
- Keep the RPM spec beside the source

* Sun Dec 27 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-14
- feat: let a parent turn off what apps may ask this computer

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-13
- test: run on a private GTestDBus, with each case's fakes from GLib fixtures

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-12
- test: use the GTestUtils assertions instead of plain assert()

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-11
- style: accent tabs inside the page

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-10
- ci: release from a green main
- test: cover the limit, web, app, usage and family pages; run tests in CI

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-9
- A Screen Time switch for installing coding agents

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-8
- A parent can allow cloud AI providers

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-7
- An AI tab: a parent allows each AI feature for a supervised account

* Sun Dec 20 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-6
- List blocked Android apps

* Mon Dec 14 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-5
- Show a child's videos, websites and files

* Wed Dec 09 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-3
- Merge upstream elementary changes of 2026-12-09: release notes and translations

* Tue Dec 08 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-2
- Merge upstream elementary changes of 2026-12-08: release notes and translations

* Sat Dec 05 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-1
- Oculus Desktop 27.0: version and tag 27.0-1 (upstream base 8.0.1); app IDs are com.oculusdesktop.*

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.0.1-7
- Ship the upstream license text with the package

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.0.1-6
- AppStream metadata: drop the stock screenshots that still show elementary OS or an empty state

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.0.1-5
- AppStream metadata: serve screenshots from the Oculus repository and drop upstream issue links from release notes

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.0.1-4
- AppStream metadata: developer is the Oculus Desktop Project, crediting upstream work by elementary, Inc.

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.0.1-3
- AppStream metadata: drop elementary.io donation/translate/contact links; point homepage, help and bug tracker at Oculus Desktop

* Thu Dec 03 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.0.1-2
- Use malcontent app and web filters; drop the daemon, client and their data

* Thu Dec 03 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.0.1-1
- Initial package from tag 8.0.1

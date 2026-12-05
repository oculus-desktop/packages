%global upstream_name settings-screentime-limits
%global upstream_version 8.0.1

Name:           oculus-settings-screentime-limits
Version:        27.0
Release:        1%{?dist}
Summary:        Pantheon settings-screentime-limits (Oculus Desktop fork)
License:        GPL-3.0-or-later
URL:            https://github.com/oculus-desktop/oculus-settings-screentime-limits
Source0:        %{url}/archive/refs/tags/27.0-1.tar.gz#/oculus-settings-screentime-limits-27.0-1.tar.gz

BuildRequires:  meson
BuildRequires:  gcc
BuildRequires:  vala
BuildRequires:  gettext
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib
BuildRequires:  pkgconfig(accountsservice)
BuildRequires:  pkgconfig(flatpak)
BuildRequires:  pkgconfig(gee-0.8)
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gobject-2.0)
BuildRequires:  pkgconfig(granite-7)
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(libadwaita-1)
BuildRequires:  pkgconfig(malcontent-0)
BuildRequires:  pkgconfig(polkit-gobject-1)
BuildRequires:  pkgconfig(switchboard-3)

Requires:       malcontent
Requires:       accountsservice
Requires:       polkit

%description
settings-screentime-limits Oculus: time limits use malcontent session limits (no /etc writes; one daily window).
from the elementary OS Pantheon desktop, built from the Oculus Desktop
fork of https://github.com/elementary/settings-screentime-limits.

%prep
%autosetup -n oculus-settings-screentime-limits-27.0-1

%build
%meson 
%meson_build

%install
%meson_install
# Oculus Desktop: AppStream metadata must not link to elementary.io (donation/translate links are
# dropped, homepage/help point at oculusdesktop.com, bug tracker/VCS point at the Oculus fork), and the
# developer is the Oculus Desktop Project, crediting upstream work by elementary, Inc.
# Screenshots are served from the Oculus fork of the package instead of the elementary repository.
RAW=$(echo %{url} | sed 's|//github.com/|//raw.githubusercontent.com/|'); export RAW
find %{buildroot} \( -name '*.metainfo.xml' -o -name '*.appdata.xml' \) -exec sed -i \
    -e '/<url type="donation">/d' -e '/<url type="translate">/d' \
    -e '/<update_contact>[^<]*elementary/d' \
    -e 's|<url type="homepage">[^<]*elementary[^<]*</url>|<url type="homepage">https://oculusdesktop.com/</url>|' \
    -e 's|<url type="help">[^<]*elementary[^<]*</url>|<url type="help">https://oculusdesktop.com/help</url>|' \
    -e 's|<url type="bugtracker">[^<]*elementary[^<]*</url>|<url type="bugtracker">%{url}/issues</url>|' \
    -e 's|<url type="vcs-browser">[^<]*elementary[^<]*</url>|<url type="vcs-browser">%{url}</url>|' \
    -e 's|<issue url="[^"]*elementary[^"]*">|<issue>|' \
    -e "s|<image\([^>]*\)>https://raw.githubusercontent.com/elementary/[^/<]*/[^/<]*/|<image\1>${RAW}/HEAD/|" \
    -e 's|<developer id="org.elementaryos">|<developer id="com.oculusdesktop">|' \
    -e 's|<name>elementary, Inc.</name>|<name>Oculus Desktop Project</name>|' \
    -e 's|<project_group>elementary</project_group>|<project_group>Oculus Desktop</project_group>|' {} +
find %{buildroot} \( -name '*.metainfo.xml' -o -name '*.appdata.xml' \) -exec sed -z -i \
    -e '/\n  <description>/s|\n  </description>|\n    <p>Based on upstream work by elementary, Inc.</p>\n  </description>|' \
    -e '/\n  <description>/!s|\(\n  <summary>[^\n]*</summary>\)|\1\n  <description>\n    <p>Based on upstream work by elementary, Inc.</p>\n  </description>|' {} +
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
* Sat Dec 05 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-1
- Oculus Desktop 27.0: version and fork tag 27.0-1 (upstream base 8.0.1); app IDs are com.oculusdesktop.*

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.0.1-7
- Ship the upstream license text with the package

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.0.1-6
- AppStream metadata: drop the stock screenshots that still show elementary OS or an empty state

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.0.1-5
- AppStream metadata: serve screenshots from the Oculus fork and drop upstream issue links from release notes

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.0.1-4
- AppStream metadata: developer is the Oculus Desktop Project, crediting upstream work by elementary, Inc.

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.0.1-3
- AppStream metadata: drop elementary.io donation/translate/contact links; point homepage, help and bug tracker at Oculus Desktop

* Thu Dec 03 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.0.1-2
- Use malcontent app and web filters; drop the daemon, client and their data

* Thu Dec 03 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.0.1-1
- Initial package from fork tag 8.0.1

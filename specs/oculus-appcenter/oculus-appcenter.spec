%global upstream_name appcenter
%global upstream_version 8.4.0

Name:           oculus-appcenter
Version:        27.0
Release:        1%{?dist}
Summary:        Software, the Oculus Desktop app store (Pantheon AppCenter fork)
License:        GPL-3.0-or-later
URL:            https://github.com/oculus-desktop/oculus-appcenter
Source0:        %{url}/archive/refs/tags/27.0-1.tar.gz#/oculus-appcenter-27.0-1.tar.gz

BuildRequires:  meson
BuildRequires:  gcc
BuildRequires:  vala
BuildRequires:  gettext
BuildRequires:  sassc
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib
BuildRequires:  pkgconfig(appstream)
BuildRequires:  pkgconfig(dbus-1)
BuildRequires:  pkgconfig(flatpak)
BuildRequires:  pkgconfig(gee-0.8)
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gobject-2.0)
BuildRequires:  pkgconfig(granite-7)
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(json-glib-1.0)
BuildRequires:  pkgconfig(libadwaita-1)
BuildRequires:  pkgconfig(libportal)
BuildRequires:  pkgconfig(libportal-gtk4)
BuildRequires:  pkgconfig(libsoup-3.0)
BuildRequires:  pkgconfig(libxml-2.0)
BuildRequires:  pkgconfig(polkit-gobject-1)

Requires:       flatpak

%description
appcenter Oculus: Flatpak-only (no PackageKit/RPM); firmware is handled by Settings.
from the elementary OS Pantheon desktop, built from the Oculus Desktop
fork of https://github.com/elementary/appcenter.

%prep
%autosetup -n oculus-appcenter-27.0-1

%build
%meson -Dcurated=true -Dpayments=false -Druntime_name=com.oculusdesktop.Platform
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
# Oculus Desktop: keep only the Oculus screenshots; drop the ones that still show elementary OS or an empty/headless state.
find %{buildroot} \( -name '*.metainfo.xml' -o -name '*.appdata.xml' \) -exec sed -z -i \
    -e 's|\n *<screenshot[^>]*>\n\( *<caption[^>]*>[^<]*</caption>\n\)* *<image>[^<]*screenshot-updates.png</image>\n *</screenshot>||' \
    -e 's|\n *<screenshot[^>]*>\n\( *<caption[^>]*>[^<]*</caption>\n\)* *<image>[^<]*screenshot-payment.png</image>\n *</screenshot>||' {} +
# Ship the upstream license text(s) with the package so upstream copyright and licensing stay visible.
for f in COPYING* LICENSE* COPYRIGHT*; do
    if [ -f "$f" ]; then install -Dpm0644 "$f" "%{buildroot}%{_licensedir}/%{name}/$f"; fi
done
# TODO: replace the generated file list with explicit %files entries.
find %{buildroot} -type f -o -type l | sed -e 's|^%{buildroot}||' -e 's|^\(/usr/share/man/man.*\)$|\1*|' -e '/ /s|.*|"&"|' -e 's|^\(/usr/share/licenses/.*\)$|%%license \1|' > %{name}.files

%files -f %{name}.files

%changelog
* Sat Dec 05 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-1
- Oculus Desktop 27.0: version and fork tag 27.0-1 (upstream base 8.4.0); app IDs are com.oculusdesktop.*

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.4.0-11
- Every app installs and updates like a free one: no prices, no paid/free distinction, no "Paid Apps" section; third-party donation links stay
- "Automatically Update Apps" (was "Free & Purchased")

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.4.0-10
- Hide apps from browsing and search (hidden-apps setting, Hide button, Hidden apps list in Software sources)
- Protected system apps listed in /usr/share/oculus/protected-apps.list can't be uninstalled
- Rank an app available from several remotes by remote priority (Oculus, Fedora, Flathub)
- Optional remotes use the image's in-image-apps filter

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.4.0-9
- AppStream metadata: also drop the stock screenshots when they carry translated captions

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.4.0-8
- Ship the upstream license text with the package

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.4.0-7
- AppStream metadata: keep the Oculus AppCenter screenshot; drop the updates and payment ones that still show elementary OS

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.4.0-6
- AppStream metadata: drop the stock screenshots that still show elementary OS or an empty state

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.4.0-5
- Fork tag 8.4.0-oculus.3: rebrand to Software, Oculus remote only, optional Software sources dialog

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.4.0-4
- AppStream metadata: serve screenshots from the Oculus fork and drop upstream issue links from release notes

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.4.0-3
- AppStream metadata: developer is the Oculus Desktop Project, crediting upstream work by elementary, Inc.

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.4.0-2
- AppStream metadata: drop elementary.io donation/translate/contact links; point homepage, help and bug tracker at Oculus Desktop

* Thu Dec 03 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.4.0-1
- Initial package from fork tag 8.4.0

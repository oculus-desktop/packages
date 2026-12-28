%global upstream_name appcenter
%global upstream_version 8.5.0

Name:           oculus-appcenter
Version:        27.0
Release:        27%{?dist}
Summary:        Software, the Oculus Desktop app store (from elementary AppCenter)
License:        GPL-3.0-or-later
URL:            https://github.com/oculus-desktop/oculus-appcenter
Source0:        %{url}/archive/refs/tags/27.0-27.tar.gz#/oculus-appcenter-27.0-27.tar.gz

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
BuildRequires:  pkgconfig(granite-7) >= 7.8.0
BuildRequires:  pkgconfig(marble-7)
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
It originated at elementary OS (https://github.com/elementary/appcenter), has been heavily
modified and is now maintained by Oculus Desktop.

%prep
%autosetup -n oculus-appcenter-27.0-27

%build
%meson -Dcurated=true -Dpayments=false -Druntime_name=com.oculusdesktop.Platform
%meson_build

%install
%meson_install
# Oculus Desktop: our repositories carry the Oculus AppStream metadata themselves (developer, links, credit to elementary, Inc.).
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
* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-27
- Keep the RPM spec beside the source

* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-26
- feat: see-through flat pages under Stained Glass, with Marble
- Docs: maintained by Oculus, not a fork [skip ci]

* Sun Dec 27 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-25
- feat: show the panel indicator feature in the access review

* Sun Dec 27 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-24
- fix: open the app when its installed notification is clicked

* Sun Dec 27 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-23
- feat: show the keep-secrets feature in the access review
- feat: install an app and allow what it asks, for another program

* Sun Dec 27 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-22
- feat: show and switch what an app may ask this computer

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-21
- fix: change packages only on the main thread when the catalog reloads

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-20
- fix: set the progress label from the main thread
- feat: show panel plugins as a catalog with screenshots, categories, sorting and a page per plugin
- test: the panel plugins page against a stand-in omarchy; put a switch back when its change fails
- feat: add panel plugins

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-19
- test: move shared setup into fixtures

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-18
- fix: list an author's other apps from the source they are installed from
- test: wait for the screenshots to be laid out before pressing their arrow
- test: run the whole program against a throwaway Flatpak installation

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-17
- test: VR hardware permission parsing and its card
- feat: say that an app may use VR controllers and trackers (--hidraw=vr)

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-16
- ci: release from a green main
- test: cover access descriptions, payment and family; run tests in CI

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-15
- Outdated mise developer tools are listed, counted and updated with apps

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-14
- Redesigned Updates screen: per-app progress, skip and stop, and shared runtimes counted once

* Tue Dec 22 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-13
- Show system software and owned folders an app asks for

* Sun Dec 20 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-12
- Hide apps this Oculus release can't run and show hardware, audio and folder access

* Sun Dec 20 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-11
- Stop the repair policy letting any signed-in user run flatpak as root

* Sun Dec 20 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-10
- Show apps that switch services, download parts or share folders

* Sun Dec 20 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-9
- Show what an app may do outside its sandbox, and ask before allowing it

* Sat Dec 19 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-8
- Hide renamed apps, and move installed users to the new app ID

* Fri Dec 18 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-7
- Show "Works on Oculus" for curated apps that don't use the system toolkit

* Sun Dec 13 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-5
- Merge upstream elementary 8.5.0: release notes and translations

* Wed Dec 09 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-4
- Merge upstream elementary changes of 2026-12-09: release notes and translations

* Mon Dec 07 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-3
- App links open from the best source, and the app list is refreshed before falling back to search

* Sun Dec 06 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-2
- Made for Oculus badge uses the Oculus logo with a fixed-colour checkmark; stale elementary OS badge strings removed from translations and release notes
- All changes now live in our repository (tag 27.0-2); the old patches are removed

* Sat Dec 05 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-1
- Oculus Desktop 27.0: version and tag 27.0-1 (upstream base 8.4.0); app IDs are com.oculusdesktop.*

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
- Tag 8.4.0-oculus.3: rebrand to Software, Oculus remote only, optional Software sources dialog

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.4.0-4
- AppStream metadata: serve screenshots from the Oculus repository and drop upstream issue links from release notes

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.4.0-3
- AppStream metadata: developer is the Oculus Desktop Project, crediting upstream work by elementary, Inc.

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.4.0-2
- AppStream metadata: drop elementary.io donation/translate/contact links; point homepage, help and bug tracker at Oculus Desktop

* Thu Dec 03 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.4.0-1
- Initial package from tag 8.4.0

%global upstream_name panel-dictation
%global upstream_version 27.0

Name:           oculus-panel-dictation
Version:        27.0
Release:        6%{?dist}
Summary:        Wingpanel indicator for dictation (Oculus Desktop)
License:        GPL-3.0-or-later
URL:            https://github.com/oculus-desktop/oculus-panel-dictation
Source0:        %{url}/archive/refs/tags/27.0-6.tar.gz#/oculus-panel-dictation-27.0-6.tar.gz

BuildRequires:  meson
BuildRequires:  gcc
BuildRequires:  vala
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gobject-2.0)
BuildRequires:  pkgconfig(granite-7)
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(wingpanel-9)

%description
Shows the state of dictation (Myna) in the Oculus Desktop panel: ready, listening with the input level, working or
failed, with a button to start or stop and a link to the dictation settings. It appears only while the Myna daemon runs.

%prep
%autosetup -n oculus-panel-dictation-27.0-6

%build
%meson
%meson_build

%install
%meson_install
for f in COPYING* LICENSE* COPYRIGHT*; do
    if [ -f "$f" ]; then install -Dpm0644 "$f" "%{buildroot}%{_licensedir}/%{name}/$f"; fi
done
find %{buildroot} -type f -o -type l | sed -e 's|^%{buildroot}||' -e '/ /s|.*|"&"|' -e 's|^\(/usr/share/licenses/.*\)$|%%license \1|' > %{name}.files

%files -f %{name}.files

%changelog
* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-6
- Keep the RPM spec beside the source

* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-5
- perf: call the dictation service asynchronously

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-4
- tests: use GLib fixtures and a private bus of their own

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-3
- ci: release from a green main
- test: cover the dictation indicator against a fake Myna; run tests in CI

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-2
- The settings link uses the standard popover menu item, with a hover highlight

* Tue Dec 22 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-1
- Initial package

%global upstream_name settings-screentime-limits

Name:           oculus-settings-screentime-limits
Version:        8.0.1
Release:        2%{?dist}
Summary:        Pantheon settings-screentime-limits (Oculus Desktop fork)
License:        GPL-3.0-or-later
URL:            https://github.com/oculus-desktop/oculus-settings-screentime-limits
Source0:        %{url}/archive/refs/tags/8.0.1-oculus.2.tar.gz#/oculus-settings-screentime-limits-8.0.1-oculus.2.tar.gz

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
%autosetup -n oculus-settings-screentime-limits-8.0.1-oculus.2

%build
%meson 
%meson_build

%install
%meson_install
# TODO: replace the generated file list with explicit %files entries.
find %{buildroot} -type f -o -type l | sed -e 's|^%{buildroot}||' -e 's|^\(/usr/share/man/man.*\)$|\1*|' -e '/ /s|.*|"&"|' > %{name}.files

%files -f %{name}.files

%changelog
* Thu Dec 03 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.0.1-2
- Use malcontent app and web filters; drop the daemon, client and their data

* Thu Dec 03 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.0.1-1
- Initial package from fork tag 8.0.1

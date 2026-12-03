%global upstream_name appcenter

Name:           oculus-appcenter
Version:        8.4.0
Release:        1%{?dist}
Summary:        Pantheon appcenter (Oculus Desktop fork)
License:        GPL-3.0-or-later
URL:            https://github.com/oculus-desktop/oculus-appcenter
Source0:        %{url}/archive/refs/tags/8.4.0-oculus.1.tar.gz#/oculus-appcenter-8.4.0-oculus.1.tar.gz

BuildRequires:  meson
BuildRequires:  gcc
BuildRequires:  vala
BuildRequires:  gettext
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
%autosetup -n oculus-appcenter-8.4.0-oculus.1

%build
%meson 
%meson_build

%install
%meson_install
# TODO: replace the generated file list with explicit %files entries.
find %{buildroot} -type f -o -type l | sed -e 's|^%{buildroot}||' -e 's|^\(/usr/share/man/man.*\)$|\1*|' -e '/ /s|.*|"&"|' > %{name}.files

%files -f %{name}.files

%changelog
* Thu Dec 03 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 8.4.0-1
- Initial package from fork tag 8.4.0

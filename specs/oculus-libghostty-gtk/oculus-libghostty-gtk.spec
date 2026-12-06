# GTK4 terminal widget on libghostty-vt exposing the Vte.Terminal API subset that elementary Terminal uses
# (namespace GhosttyGtk, Vala-first). Upstream: https://github.com/arsfeld/libghostty-gtk (experimental, 0.1.0).
# Vendored snapshot; a downstream fork under github.com/oculus-desktop can replace it later.
%global commit d5e4683c72358d6662d72fb9e61caac20cbaceb4
%global shortcommit d5e4683
%global api 1

Name:           libghostty-gtk
Version:        0.1.0
Release:        2.oculus1%{?dist}
Summary:        GTK4 terminal widget built on libghostty-vt

License:        GPL-3.0-or-later
URL:            https://github.com/arsfeld/libghostty-gtk
Source0:        libghostty-gtk-%{shortcommit}.tar.gz
# Blinking cursor (follows gtk-cursor-blink); upstream has none
Patch0:         0001-cursor-blink.patch

BuildRequires:  meson >= 1.0
BuildRequires:  gcc
BuildRequires:  vala
BuildRequires:  glib2-devel
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(pango)
BuildRequires:  pkgconfig(libghostty-vt) >= 1.0

%description
libghostty-gtk is a GTK4 terminal widget on libghostty-vt, Ghostty's terminal
core. It provides the GhosttyGtk.Terminal widget with the subset of the
Vte.Terminal API that elementary Terminal needs: PTY spawning, selection,
clipboard, search and URL matching.

%package devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       libghostty-vt-devel%{?_isa}
Requires:       pkgconfig(gtk4)

%description devel
Headers, pkg-config file and Vala bindings (ghostty-gtk-%{api}.vapi) for
developing against libghostty-gtk.

%prep
%autosetup -p1 -n libghostty-gtk-%{commit}

%build
%meson -Dtests=false
%meson_build

%install
%meson_install

%files
%license COPYING
%{_libdir}/libghostty-gtk-%{api}.so.*
%{_datadir}/glib-2.0/schemas/io.github.arsfeld.ghostty-gtk.gschema.xml

%files devel
%{_includedir}/ghostty-gtk-%{api}/
%{_libdir}/libghostty-gtk-%{api}.so
%{_libdir}/pkgconfig/ghostty-gtk-%{api}.pc
%{_datadir}/vala/vapi/ghostty-gtk-%{api}.*

%changelog
* Sun Dec 06 2026 Oculus Desktop <oculus-desktop@users.noreply.github.com> - 0.1.0-2.oculus1
- Add a blinking cursor (0001-cursor-blink.patch)

* Sun Dec 06 2026 Oculus Desktop <oculus-desktop@users.noreply.github.com> - 0.1.0-1.oculus1
- Initial package, snapshot d5e4683 (2026-11-13)

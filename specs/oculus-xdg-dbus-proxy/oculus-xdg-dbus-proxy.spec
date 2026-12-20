%global real_version 0.1.9

Name:           xdg-dbus-proxy
# Above Fedora's 0.1.9, so this rebuild is the one installed
Version:        0.1.10^really%{real_version}
Release:        1.oculus1%{?dist}
Summary:        Filtering proxy for D-Bus connections

License:        LGPL-2.1-or-later
URL:            https://github.com/flatpak/xdg-dbus-proxy/
Source0:        %{url}releases/download/%{real_version}/%{name}-%{real_version}.tar.xz
# --ask: pass on an incoming call only if a service on the system bus says its sender may make it
Patch:          oculus-xdg-dbus-proxy-ask.patch

BuildRequires:  /usr/bin/xsltproc
BuildRequires:  dbus-daemon
BuildRequires:  docbook-style-xsl
BuildRequires:  gcc
BuildRequires:  meson
BuildRequires:  pkgconfig(gio-unix-2.0)

# oculus-app-services requires this
Provides:       xdg-dbus-proxy(ask)

%description
xdg-dbus-proxy is a filtering proxy for D-Bus connections. It was originally part of Flatpak, but it is now developed as
its own project. This build can also ask a service whether a peer may call the client.

%prep
%autosetup -p1 -n %{name}-%{real_version}

%build
%meson -Dman=enabled
%meson_build

%install
%meson_install

%check
%meson_test

%files
%license COPYING
%doc NEWS README.md
%{_bindir}/xdg-dbus-proxy
%{_mandir}/man1/xdg-dbus-proxy.1*

%changelog
* Sun Dec 20 2026 Justin Haygood <jhaygood86@gmail.com> - 0.1.10^really0.1.9-1.oculus1
- Add --ask, so an app service's proxy refuses callers other than its own app

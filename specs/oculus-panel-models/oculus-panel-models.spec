Name:           oculus-panel-models
Version:        27.0
Release:        6%{?dist}
Summary:        Wingpanel indicator for the local AI model in memory
License:        GPL-3.0-or-later
URL:            https://github.com/oculus-desktop/oculus-panel-models
Source0:        %{url}/archive/refs/tags/27.0-6.tar.gz#/oculus-panel-models-27.0-6.tar.gz

BuildRequires:  dbus-daemon
BuildRequires:  meson
BuildRequires:  gcc
BuildRequires:  vala
BuildRequires:  gettext
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(gobject-2.0)
BuildRequires:  pkgconfig(json-glib-1.0)
BuildRequires:  pkgconfig(granite-7)
BuildRequires:  pkgconfig(gtk4) >= 4.22
BuildRequires:  pkgconfig(wingpanel-9)

%description
Shows in the panel while the model service has a model loaded, and where it runs. Hidden when AI is turned off.

%prep
%autosetup -n oculus-panel-models-27.0-6

%build
%meson
%meson_build

%check
%meson_test

%install
%meson_install


%files
%license COPYING
%{_libdir}/wingpanel-9/libmodels.so
%{_datadir}/metainfo/*.metainfo.xml

%changelog
* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-6
- perf: ask the model service asynchronously

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-5
- test: own a private GTestDBus in the indicator test

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-4
- test: use the GTestUtils assertions instead of plain assert()

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-3
- ci: release from a green main
- test: cover the AI models indicator; run tests in CI

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-2
- The AI Settings link uses the standard popover menu item, with a hover highlight

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-1
- First package

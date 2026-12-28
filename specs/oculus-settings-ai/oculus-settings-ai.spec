Name:           oculus-settings-ai
Version:        27.0
Release:        16%{?dist}
Summary:        Oculus Desktop Settings, AI
License:        GPL-2.0-or-later
URL:            https://github.com/oculus-desktop/oculus-settings-ai
Source0:        %{url}/archive/refs/tags/27.0-16.tar.gz#/oculus-settings-ai-27.0-16.tar.gz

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
BuildRequires:  pkgconfig(granite-7)
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(libadwaita-1)
BuildRequires:  pkgconfig(json-glib-1.0)
BuildRequires:  pkgconfig(gee-0.8)
BuildRequires:  pkgconfig(switchboard-3)
Requires:       oculus-models

%description
The Settings page for AI: the switch for every AI feature, the models on this computer and the ones that can be
installed, and the coding agents.

%prep
%autosetup -n oculus-settings-ai-27.0-16

%build
%meson
%meson_build

%check
%meson_test

%install
%meson_install


%files
%license COPYING
%{_libdir}/switchboard-3/system/libcom.oculusdesktop.settings.ai.so
%{_datadir}/icons/hicolor/*/apps/com.oculusdesktop.settings.ai.*.svg

%changelog
* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-16
- Keep the RPM spec beside the source

* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-15
- feat: list the apps always allowed to use an agent, each with Remove

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-14
- test: move shared setup and cleanup into GLib.Test fixtures, run the tools model under GLib.Test

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-13
- test: use the GTestUtils assertions instead of plain assert()
- fix: say what happens when no snapshot can be taken

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-11
- fix: install and sign in to agents, and offer only installed ones as default

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-10
- ci: release from a green main
- test: cover every AI settings page against a fake model service; run tests in CI

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-9
- Rename the page to AI, use the standard card lists, and give each page its own icon

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-8
- A switch for teaching agents about this computer

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-7
- List the eight coding agents with their state, Install and Sign In, and their icons

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-6
- Models rows show live install progress from any app, with Cancel and retry

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-5
- AI Settings leaves out NPU-only models on a PC without an NPU and warns about battery drain

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-4
- AI Settings uses the standard settings layout: a sidebar of pages with the usual header

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-3
- Sign in to Claude without a terminal, a Tools page for what each app's tools may do, and a cleaner update confirmation

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-2
- Update offer for models, cloud providers with a key for each, and the per-app cloud policy

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-1
- First package

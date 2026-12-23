Name:           oculus-agent
Version:        27.0
Release:        1%{?dist}
Summary:        Start coding agents with a Strata snapshot and the local model
License:        GPL-3.0-or-later
URL:            https://github.com/oculus-desktop/oculus-agent
Source0:        %{url}/archive/refs/tags/27.0-1.tar.gz#/oculus-agent-27.0-1.tar.gz

BuildRequires:  meson
BuildRequires:  gcc
BuildRequires:  vala
BuildRequires:  gettext
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gobject-2.0)
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(gio-unix-2.0)
BuildRequires:  pkgconfig(json-glib-1.0)
BuildRequires:  python3
BuildRequires:  bash
BuildRequires:  dbus-daemon
Requires:       oculus-models

%description
oculus-agent starts a coding agent (Claude Code, OpenCode, Codex) in a terminal with the local model service set up
and a Strata snapshot taken first, and can undo a session with --undo. Refuses to run when AI is turned off.

%prep
%autosetup -n oculus-agent-27.0-1

%build
%meson
%meson_build

%check
%meson_test

%install
%meson_install


%files
%license LICENSE
%doc README.md
%{_bindir}/oculus-agent
%{_datadir}/applications/com.oculusdesktop.agent*.desktop
%{_datadir}/glib-2.0/schemas/com.oculusdesktop.agent.gschema.xml

%changelog
* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-1
- First package

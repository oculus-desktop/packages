Name:           oculus-panel-agents
Version:        27.0
Release:        3%{?dist}
Summary:        Wingpanel indicator for coding agents and their usage limits
License:        GPL-3.0-or-later
URL:            https://github.com/oculus-desktop/oculus-panel-agents
Source0:        %{url}/archive/refs/tags/27.0-3.tar.gz#/oculus-panel-agents-27.0-3.tar.gz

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

Requires:       oculus-agent >= 27.0-4
Requires:       oculus-icons >= 27.0-7

%description
Shows in the panel while a coding agent is installed: each agent's usage limits, the choice of default agent, and the
running sessions. Hidden when AI is turned off.

%prep
%autosetup -n oculus-panel-agents-27.0-3

%build
%meson
%meson_build

%check
%meson_test

%install
%meson_install


%files
%license COPYING
%{_libdir}/wingpanel-9/libagents.so
%{_datadir}/metainfo/*.metainfo.xml

%changelog
* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-3
- Shown while a coding agent is installed, with each agent's usage limits and the choice of default agent

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-2
- The AI Settings link uses the standard popover menu item, with a hover highlight

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-1
- First package

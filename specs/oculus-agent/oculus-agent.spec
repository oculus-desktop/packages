Name:           oculus-agent
Version:        27.0
Release:        14%{?dist}
Summary:        Start coding agents with a Strata snapshot and the local model
License:        GPL-3.0-or-later
URL:            https://github.com/oculus-desktop/oculus-agent
Source0:        %{url}/archive/refs/tags/27.0-14.tar.gz#/oculus-agent-27.0-14.tar.gz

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
BuildRequires:  pkgconfig(libsoup-3.0)
BuildRequires:  pkgconfig(libsecret-1)
# The question asked before an app's first task
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(granite-7)
# The task service test
BuildRequires:  /usr/bin/glib-compile-schemas
BuildRequires:  bubblewrap
BuildRequires:  python3
BuildRequires:  bash
BuildRequires:  dbus-daemon
Requires:       oculus-models
# --ask shuts the agent in a sandbox, with a private bus for Antigravity's keyring
Requires:       bubblewrap
Requires:       dbus-daemon
# A task that may run commands gets a network of its own, with this computer and the local network shut out
Requires:       passt
Requires:       nftables
Requires:       iproute

%description
oculus-agent starts a coding agent (Claude Code, Codex, Antigravity, Gemini CLI, GitHub Copilot, OpenCode, Qwen Code or Goose) in a terminal, offers to install and sign in to it with mise, with the local model service set up
when asked and a Strata snapshot taken first, and can undo a session with --undo. Reports how much of its usage limits
each installed agent has used. Refuses to run when AI is turned off.

%prep
%autosetup -n oculus-agent-27.0-14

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
%{_bindir}/oculus-agent-consent
%{_datadir}/dbus-1/services/com.oculusdesktop.AgentTasks.service
%{_datadir}/oculus-agent/task-tools.json
%{_datadir}/applications/com.oculusdesktop.agent*.desktop
%{_datadir}/glib-2.0/schemas/com.oculusdesktop.agent.gschema.xml
%{_datadir}/oculus-agent/agents.json
%{_datadir}/oculus/skills/

%changelog
* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-14
- Keep the RPM spec beside the source

* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-13
- feat: apps can hand an agent a task to work on in the background
- docs: how oculus-make-app builds a flat window

* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-11
- feat: apps can ask for an agent in a checkout with a link

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-10
- test: move shared setup into GLib fixtures

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-9
- fix: take snapshots through the Strata app, and offer it when missing
- fix: check usage limits on one thread, so --usage cannot hang

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-8
- fix: open oculus-agent:// links in Terminal

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-7
- ci: release from a green main
- ci: install what the launcher test needs, so it runs rather than skips
- test: cover the ask proxy and keyring; make the launcher test pass in CI

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-6
- Give coding agents the Oculus skills (--sync-skills)

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-5
- --ask and --ask-info: one sandboxed answer from Claude Code, Codex or Antigravity, with no tools, for programs

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-4
- --installed and --usage: the installed agents and how much of their usage limits they have used, for the panel

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-3
- Build without the compiler warning on starting a program (no change in behaviour)

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-2
- Eight coding agents from a catalog (agents.json): install with mise, sign in, local models per session without touching the agent's own sign-in; a parent allows installs on supervised accounts

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-1
- First package

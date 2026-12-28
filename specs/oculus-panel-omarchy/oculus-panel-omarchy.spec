# Oculus-original component (no upstream elementary repo): runs Omarchy bar plugins in Wingpanel.
%global upstream_name panel-omarchy

Name:           oculus-panel-omarchy
Version:        27.0
Release:        5%{?dist}
Summary:        Omarchy bar plugins in the Wingpanel panel (Oculus Desktop)
# Ours is GPL-3.0-or-later; the bundled Quickshell is LGPL-3.0-only and Omarchy's QML kit is MIT
License:        GPL-3.0-or-later AND LGPL-3.0-only AND MIT
URL:            https://github.com/oculus-desktop/oculus-panel-omarchy
Source0:        %{url}/archive/refs/tags/27.0-5.tar.gz#/oculus-panel-omarchy-27.0-5.tar.gz

BuildRequires:  meson
BuildRequires:  cmake
BuildRequires:  ninja-build
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  vala
BuildRequires:  python3
# for the tests
BuildRequires:  dbus-daemon
BuildRequires:  git-core
BuildRequires:  cli11-devel
BuildRequires:  jemalloc-devel
BuildRequires:  vulkan-headers
BuildRequires:  spirv-tools
BuildRequires:  wayland-protocols-devel
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(wayland-server)
BuildRequires:  pkgconfig(gtk4)
# The settings the controls test changes
BuildRequires:  gnome-settings-daemon
BuildRequires:  gsettings-desktop-schemas
BuildRequires:  pkgconfig(json-glib-1.0)
BuildRequires:  pkgconfig(gio-unix-2.0)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(libpipewire-0.3)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(gbm)
BuildRequires:  pkgconfig(xcb)
BuildRequires:  pkgconfig(polkit-agent-1)
BuildRequires:  pam-devel
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtbase-private-devel
BuildRequires:  qt6-qtdeclarative-devel
BuildRequires:  qt6-qtdeclarative-private-devel
BuildRequires:  qt6-qtwayland-devel
BuildRequires:  qt6-qtshadertools-devel
BuildRequires:  qt6-qtsvg-devel

# The attach protocol, and window pictures
Requires:       oculus-gala >= 27.0-47
# The panel indicator service
Requires:       oculus-wingpanel >= 27.0-20
Requires:       bubblewrap
Requires:       xdg-dbus-proxy
Requires:       git-core
Requires:       python3
Requires:       python3-gobject
Requires:       jq
# The names of keyboard layouts
Requires:       libxkbcommon-utils
Requires:       rsms-inter-fonts
# Plugins draw their icons with Nerd Font glyphs, as Omarchy ships them
Requires:       cascadia-mono-nf-fonts
Requires:       qt6-qtsvg%{?_isa}
Requires:       qt6-qtwayland%{?_isa}
# What plugins import and run that the OS does not otherwise have
Requires:       qt6-qtmultimedia%{?_isa}
Requires:       qt6-qt5compat%{?_isa}
Requires:       wl-clipboard
# The compositor is what keeps the clipboard from a plugin that was not allowed it
Requires:       mutter >= 51.2-1.oculus7

Provides:       bundled(quickshell) = 0.3.2
# Plugins under Tokyo
Requires:       jetbrains-mono-fonts

%description
Shows Omarchy bar plugins in the panel, unmodified. Each plugin runs
in its own sandboxed process, built from the Quickshell that Omarchy ships. The
"omarchy plugin" command adds, updates and removes them; Software and System
Settings use it.

%prep
%autosetup -n oculus-panel-omarchy-27.0-5

%build
%meson
%meson_build
# Quickshell links its own static libraries
%cmake -S host -B build-host -G Ninja -DBUILD_SHARED_LIBS=OFF -DCMAKE_SKIP_RPATH=ON -DCMAKE_BUILD_TYPE=RelWithDebInfo
%__cmake --build build-host %{?_smp_mflags}

%check
%meson_test

%install
%meson_install
install -Dpm0755 build-host/quickshell/src/oculus-panel-host %{buildroot}%{_libexecdir}/oculus-panel-host
install -Dpm0644 third_party/quickshell/LICENSE %{buildroot}%{_licensedir}/%{name}/LICENSE.quickshell
install -Dpm0644 third_party/omarchy-shell/LICENSE %{buildroot}%{_licensedir}/%{name}/LICENSE.omarchy
install -Dpm0644 COPYING %{buildroot}%{_licensedir}/%{name}/COPYING
find %{buildroot} -type f -o -type l | sed -e 's|^%{buildroot}||' -e '/ /s|.*|"&"|' -e 's|^\(/usr/share/licenses/.*\)$|%%license \1|' > %{name}.files

%files -f %{name}.files

%changelog
* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-5
- fix: give full-access plugins Omarchy's commands

* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-4
- feat: show plugins through Wingpanel's panel indicator service

* Sun Dec 27 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-3
- feat: Tokyo uses Omarchy's default fonts
- feat: plugin controls under Tokyo are Omarchy's own
- fix: under Tokyo nothing casts a shadow, and focus is drawn as Omarchy draws it
- fix: a focused field takes the accent border in Tokyo Night too
- feat: plugins follow the Tokyo theme

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-2
- feat: glass panels for plugins under Stained Glass

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-1
- Initial package

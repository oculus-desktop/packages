## START: Set by rpmautospec
## (rpmautospec version 0.8.4)
## RPMAUTOSPEC: autorelease, autochangelog
%define autorelease(e:s:pb:n) %{?-p:0.}%{lua:
    release_number = 1;
    base_release_number = tonumber(rpm.expand("%{?-b*}%{!?-b:1}"));
    print(release_number + base_release_number - 1);
}%{?-e:.%{-e*}}%{?-s:.%{-s*}}%{!?-n:%{?dist}}
## END: Set by rpmautospec

%global lcms2_version 2.6
%global colord_version 1.4.5
%global glib_version 2.81.1
%global gobject_introspection_version 1.41.4
%global gtk3_version 3.19.8
%global gtk4_version 4.14.0
%global gsettings_desktop_schemas_version 51~alpha
%global pixman_version 0.42
%global libei_version 1.3.901
%global wayland_server_version 1.24
%global wayland_protocols_version 1.48
%global libinput_version 1.31.0
%global libdrm_version 2.4.118
%global pipewire_version 1.6.0

%global mutter_api_version 51

Name:          mutter
Version:       51.2
Release:       1.oculus10%{?dist}
Summary:       Window and compositing manager based on Clutter

# Automatically converted from old format: GPLv2+ - review is highly recommended.
License:       GPL-2.0-or-later
URL:           http://www.gnome.org
# Oculus Desktop: adds meta_window_set_server_frame_inset() so Gala can draw server-side titlebars
# (xdg-decoration). Downstream only; drop when mutter or Gala gain server-side decorations upstream.
Patch0:        0001-oculus-server-frame-inset.patch
# Oculus Desktop: upstream a8ba6a72 (mutter 52), for the ScreenCast portal's pipewire-serial
Patch2:        0003-screen-cast-add-pipewire-stream-added-v2.patch
# Oculus Desktop: zwlr_layer_shell_v1, so bars, launchers and wallpaper tools made for wlroots compositors can run.
# Gala reads the layer state with meta_window_get_layer_shell_info(). Downstream only; drop when mutter gains layer-shell upstream.
Patch3:        0004-oculus-wlr-layer-shell.patch
# Oculus Desktop: wp_content_type_v1; Gala reads the hint with meta_window_get_content_type() for its refresh rate policy.
Patch4:        0005-oculus-content-type.patch
# Oculus Desktop: xdg_toplevel_icon_v1; Gala shows the window icon in the switcher and the multitasking view.
Patch5:        0006-oculus-toplevel-icon.patch
# Oculus Desktop: wp_security_context_v1. Sandboxed clients see an allowlist of globals, plus the ones their desktop file grants with X-KDE-Wayland-Interfaces.
Patch6:        0007-oculus-security-context.patch
# Oculus Desktop: a sandboxed app that was not granted layer-shell is held until Gala has asked the user.
Patch7:        0008-oculus-layer-shell-approval.patch
# Oculus Desktop: wp_tearing_control_v1 and asynchronous page flips for fullscreen games. Off unless
# org.gnome.mutter.experimental tearing is true. Untested on real hardware.
Patch8:        0009-oculus-tearing-control.patch
# Oculus Desktop: meta_window_minimize_forced(), so Gala's "hide all windows" also hides games that leave the minimize function out of their hints.
Patch9:        0010-oculus-minimize-forced.patch
# Oculus Desktop: panel plugins read the clipboard only when allowed to.
Patch10:       0011-oculus-panel-plugin-clipboard.patch
# Oculus Desktop: popups of layer surfaces need not touch them.
Patch11:       0012-oculus-layer-popup-placement.patch
# Oculus Desktop: X11 title bars follow the dark style.
Patch12:       0013-oculus-frames-dark-style.patch
Source0:       http://download.gnome.org/sources/%{name}/%{gnome_major_version}/%{name}-%{gnome_tarball_version}.tar.xz

%gnome_check_version

BuildRequires: cvt
BuildRequires: desktop-file-utils
BuildRequires: mesa-libEGL-devel
BuildRequires: mesa-libGLES-devel
BuildRequires: mesa-libGL-devel
BuildRequires: mesa-libgbm-devel
BuildRequires: pam-devel
BuildRequires: pkgconfig(bash-completion)
BuildRequires: pkgconfig(colord) >= %{colord_version}
BuildRequires: pkgconfig(glib-2.0) >= %{glib_version}
BuildRequires: pkgconfig(gobject-introspection-1.0) >= %{gobject_introspection_version}
BuildRequires: pkgconfig(sm)
BuildRequires: pkgconfig(lcms2) >= %{lcms2_version}
BuildRequires: pkgconfig(libadwaita-1)
BuildRequires: pkgconfig(libwacom)
BuildRequires: pkgconfig(xkbcommon)
BuildRequires: pkgconfig(glesv2)
BuildRequires: pkgconfig(graphene-gobject-1.0)
BuildRequires: pkgconfig(libdisplay-info)
BuildRequires: pkgconfig(libpipewire-0.3) >= %{pipewire_version}
BuildRequires: pkgconfig(sysprof-capture-4)
BuildRequires: pkgconfig(libsystemd)
BuildRequires: pkgconfig(umockdev-1.0)
BuildRequires: python3-argcomplete
BuildRequires: python3-docutils
# Bootstrap requirements
BuildRequires: gettext-devel git-core
BuildRequires: pkgconfig(libcanberra)
BuildRequires: pkgconfig(gsettings-desktop-schemas) >= %{gsettings_desktop_schemas_version}
BuildRequires: pkgconfig(gtk4) >= %{gtk4_version}
BuildRequires: pkgconfig(gnome-settings-daemon)
BuildRequires: meson
BuildRequires: pkgconfig(gbm)
BuildRequires: pkgconfig(glycin-2)
BuildRequires: pkgconfig(gnome-desktop-4)
BuildRequires: pkgconfig(gudev-1.0)
BuildRequires: pkgconfig(libdrm) >= %{libdrm_version}
BuildRequires: pkgconfig(libei-1.0) >= %{libei_version}
BuildRequires: pkgconfig(libeis-1.0) >= %{libei_version}
BuildRequires: pkgconfig(libstartup-notification-1.0)
BuildRequires: pkgconfig(wayland-protocols) >= %{wayland_protocols_version}
BuildRequires: pkgconfig(wayland-server) >= %{wayland_server_version}
BuildRequires: sysprof-devel

BuildRequires: pkgconfig(libinput) >= %{libinput_version}
BuildRequires: pkgconfig(pixman-1) >= %{pixman_version}
BuildRequires: pkgconfig(xwayland)

BuildRequires: python3-dbusmock

Requires: gnome-control-center-filesystem
Requires: glib2%{?_isa} >= %{glib_version}
Requires: gsettings-desktop-schemas%{?_isa} >= %{gsettings_desktop_schemas_version}
Requires: gnome-settings-daemon
Requires: gtk4%{?_isa} >= %{gtk4_version}
Requires: libeis%{?_isa} >= %{libei_version}
Requires: libinput%{?_isa} >= %{libinput_version}
Requires: pipewire%{_isa} >= %{pipewire_version}
Requires: startup-notification
Requires: dbus
Requires: python3-argcomplete

# Need common
Requires: %{name}-common = %{version}-%{release}

Recommends: mesa-dri-drivers%{?_isa}

Provides: firstboot(windowmanager) = mutter

# Cogl and Clutter were forked at these versions, but have diverged
# significantly since then.
Provides: bundled(cogl) = 1.22.0
Provides: bundled(clutter) = 1.26.0

Conflicts: mutter < 45~beta.1-2

# Make sure dnf updates gnome-shell together with this package; otherwise we
# might end up with broken gnome-shell installations due to mutter ABI changes.
Conflicts: gnome-shell < 45~rc

%description
Mutter is a window and compositing manager that displays and manages
your desktop via OpenGL. Mutter combines a sophisticated display engine
using the Clutter toolkit with solid window-management logic inherited
from the Metacity window manager.

While Mutter can be used stand-alone, it is primarily intended to be
used as the display core of a larger system such as GNOME Shell. For
this reason, Mutter is very extensible via plugins, which are used both
to add fancy visual effects and to rework the window management
behaviors to meet the needs of the environment.

%package common
Summary: Common files used by %{name} and forks of %{name}
BuildArch: noarch
Conflicts: mutter < 45~beta.1-2

%description common
Common files used by Mutter and soft forks of Mutter

%package devel
Summary: Development package for %{name}
Requires: %{name}%{?_isa} = %{version}-%{release}
Requires: libei%{?_isa} >= %{libei_version}
# for EGL/eglmesaext.h that's included from public cogl-egl-defines.h header
Requires: mesa-libEGL-devel

%description devel
Header files and libraries for developing Mutter plugins. Also includes
utilities for testing Metacity/Mutter themes.

%package  tests
Summary:  Tests for the %{name} package
Requires: %{name}-devel%{?_isa} = %{version}-%{release}
Requires: %{name}%{?_isa} = %{version}-%{release}
Requires: gtk3%{?_isa} >= %{gtk3_version}
Requires: libei%{?_isa} >= %{libei_version}

%description tests
The %{name}-tests package contains tests that can be used to verify
the functionality of the installed %{name} package.

%package devkit
Summary: Mutter Development Kit
Requires: %{name}%{?_isa} = %{version}-%{release}

%description devkit
Viewer for nested mutter instances.

%prep
%autosetup -S git -n %{name}-%{gnome_tarball_version}

%build
%meson
%meson_build

%install
%meson_install

%find_lang %{name}

%files -f %{name}.lang
%license COPYING
%doc NEWS
%{_bindir}/gdctl
%{_bindir}/gnome-service-client
%{_bindir}/mutter
%{_datadir}/polkit-1/actions/org.gnome.mutter.*.policy
%{_libdir}/lib*.so.*
%{_libdir}/mutter-%{mutter_api_version}/
%exclude %{_libdir}/mutter-%{mutter_api_version}/*.gir
%{_libexecdir}/mutter-backlight-helper
%{_libexecdir}/mutter-x11-frames
%{_mandir}/man1/mutter.1*
%{_mandir}/man1/gdctl.1*
%{_mandir}/man1/gnome-service-client.1*
%{bash_completions_dir}/gdctl

%files common
%{_datadir}/GConf/gsettings/mutter-schemas.convert
%{_datadir}/glib-2.0/schemas/org.gnome.mutter.gschema.xml
%{_datadir}/glib-2.0/schemas/org.gnome.mutter.experimental.gschema.xml
%{_datadir}/glib-2.0/schemas/org.gnome.mutter.wayland.gschema.xml
%{_datadir}/gnome-control-center/keybindings/50-mutter-*.xml
%{_udevrulesdir}/61-mutter.rules

%files devel
%{_includedir}/mutter-%{mutter_api_version}/
%{_libdir}/lib*.so
%{_libdir}/mutter-%{mutter_api_version}/*.gir
%{_libdir}/pkgconfig/*

%files tests
%{_datadir}/installed-tests/mutter-%{mutter_api_version}
%{_datadir}/mutter-%{mutter_api_version}/tests
%{_libexecdir}/installed-tests/mutter-%{mutter_api_version}

%files devkit
%{_datadir}/applications/org.gnome.Mutter.Mdk.desktop
%{_datadir}/glib-2.0/schemas/org.gnome.mutter.devkit.gschema.xml
%{_datadir}/icons/hicolor/*/apps/org.gnome.Mutter.Mdk*
%{_libexecdir}/mutter-devkit

%changelog
* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 51.2-1.oculus10
- Let sandboxed apps keep their panel indicator above the panel

* Sun Dec 27 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 51.2-1.oculus9
- X11 title bars follow the dark style

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 51.2-1.oculus7
- Offer panel plugins the clipboard only when their grant file allows it
- Show popups of layer surfaces that open away from them

* Thu Dec 17 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 51.2-1.oculus6
- Add meta_window_minimize_forced() for the compositor's own hide-all action

* Tue Dec 15 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 51.2-1.oculus5
- Add wlr-layer-shell (zwlr_layer_shell_v1 v5), including xdg_popup children
- Add wp-content-type-v1
- Add xdg-toplevel-icon-v1
- Add wp-security-context-v1: sandboxed clients see an allowlist of globals
- Add wp-tearing-control-v1 with async page flips (experimental key tearing, off by default)
- Hold layer surfaces of sandboxed apps until the user answers (layer-shell-approval-requested)

* Mon Dec 14 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 51.2-1.oculus4
- Drop the adopt-server-focus patch; Gala no longer moves the focus while mutter handles a focus event

* Mon Dec 14 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 51.2-1.oculus3
- Backport PipeWireStreamAddedV2, which reports the PipeWire node serial of a screen cast stream

* Sun Dec 13 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 51.2-1.oculus2
- Give the keyboard back to a Wine or Proton window that already holds the X input focus

* Fri Dec 11 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 51.2-1.oculus1
- Rebase on Fedora mutter 51.2-1; the server frame inset patch is unchanged

* Sat Dec 05 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 51.1-1.oculus2
- Popup and transient placement is relative to the client geometry inside the server-side frame

* Sat Dec 05 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 51.1-1.oculus1
- Add meta_window_set_server_frame_inset() for server-side decorations

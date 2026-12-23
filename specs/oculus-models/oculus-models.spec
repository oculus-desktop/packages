Name:           oculus-models
Version:        27.0
Release:        1%{?dist}
Summary:        Oculus Desktop local model service
License:        GPL-3.0-or-later
URL:            https://github.com/oculus-desktop/oculus-models
Source0:        %{url}/archive/refs/tags/27.0-1.tar.gz#/oculus-models-27.0-1.tar.gz

BuildRequires:  meson
BuildRequires:  gcc
BuildRequires:  vala
BuildRequires:  gettext
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib
BuildRequires:  pkgconfig(glib-2.0) >= 2.74
BuildRequires:  pkgconfig(gobject-2.0)
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(gio-unix-2.0)
BuildRequires:  pkgconfig(json-glib-1.0)
BuildRequires:  pkgconfig(libsoup-3.0)
BuildRequires:  python3
BuildRequires:  skopeo
BuildRequires:  curl
BuildRequires:  dbus-daemon
Requires:       skopeo
Recommends:     llama-cpp

%description
The per-user model service for Oculus Desktop (ADR 0039): installs models on demand from the Oculus mirror, runs them
through llama.cpp, and serves an OpenAI-compatible API on a private socket. It also holds the per-user switch for every
AI feature (com.oculusdesktop.ai). No model ships in the image.

%prep
%autosetup -n oculus-models-27.0-1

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
%{_libexecdir}/oculus-modelsd
%{_datadir}/oculus-models/
%{_datadir}/dbus-1/services/com.oculusdesktop.Models1.service
%{_prefix}/lib/systemd/user/oculus-models.service
%{_datadir}/glib-2.0/schemas/com.oculusdesktop.ai.gschema.xml

%changelog
* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-1
- First package

Name:           oculus-models
Version:        27.0
Release:        17%{?dist}
Summary:        Oculus Desktop local model service
License:        GPL-3.0-or-later
URL:            https://github.com/oculus-desktop/oculus-models
Source0:        %{url}/archive/refs/tags/27.0-17.tar.gz#/oculus-models-27.0-17.tar.gz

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
BuildRequires:  pkgconfig(libsecret-1)
BuildRequires:  python3
BuildRequires:  python3-gobject
BuildRequires:  skopeo
BuildRequires:  curl
BuildRequires:  dbus-daemon
Requires:       skopeo
Recommends:     llama-cpp
# oculus-models-openvino (built here against the runtime library only) runs models laid out for OpenVINO, on the NPU
BuildRequires:  openvino-genai
Requires:       openvino-genai

%description
The per-user model service for Oculus Desktop (ADR 0039): installs models on demand from the Oculus mirror, runs them
through llama.cpp (or OpenVINO on the NPU, and stable-diffusion.cpp and acestep.cpp for pictures, video and music), and serves an OpenAI-compatible API on a private socket. It also holds the per-user switch for every
AI feature (com.oculusdesktop.ai). No model ships in the image.

%prep
%autosetup -n oculus-models-27.0-17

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
%{_bindir}/oculus-models-openvino
%{_libexecdir}/oculus-modelsd
%{_datadir}/oculus-models/
%{_datadir}/dbus-1/services/com.oculusdesktop.Models1.service
%{_datadir}/user-tmpfiles.d/oculus-models.conf
%{_prefix}/lib/systemd/user/oculus-models.service
%{_datadir}/glib-2.0/schemas/com.oculusdesktop.ai.gschema.xml

%changelog
* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-17
- Keep the RPM spec beside the source

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-16
- test: run the Anthropic adapter's golden files as GLib.Test cases

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-15
- test: use the GTestUtils assertions instead of plain assert()

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-14
- ci: release from a green main
- ci: run meson test with a coverage floor on main

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-13
- Make the socket folder at login, so a Flatpak opened before the service has run still reaches it

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-12
- Add the models for investigating bug reports

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-11
- Pass the Anthropic Messages and OpenAI Responses protocols through, for coding agents

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-10
- The install progress test counts processes from /proc, so it runs in a build without procps

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-9
- Installs are visible to every app (GET /oculus/v1/installs and D-Bus), a second request joins the running install, and a model that is installing answers 409 instead of not installed

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-8
- An NPU-only model on a PC without an NPU says why it cannot run, a missing picture or music package is named, and the GPU is used on battery by default

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-7
- Model list route, per-app model and cloud policy kept by the service, cloud providers (Anthropic, OpenAI, Google Gemini, xAI) with keys in the keyring

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-6
- Tools and tool calls pass through to models that can call them

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-5
- The service follows Family's AI lock, asks a parent before downloads on a supervised account, and update checks follow it too

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-4
- The catalog can mark a model as small, and the NPU model is marked

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-3
- oculus-models-openvino is a Vala program over OpenVINO GenAI's C interface (no Python); two models can stay in memory together

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-2
- Pictures, video and music through the image and music runners; completions; OpenVINO helper for the NPU;
  model files linked inside the model directory so the real sd-server accepts them

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-1
- First package

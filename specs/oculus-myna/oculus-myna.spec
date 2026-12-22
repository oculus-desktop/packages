# Myna: offline dictation (canonical/myna). Followed automatically from its releases by scripts/follow-upstream-release.sh
# (.github/workflows/follow-upstream.yml); a release the oculus-myna-*.patch files do not apply to fails the build.
# The three lines below are kept by that script.
%global tag v0.3.3
%global commit 8802b2d6fa34d4e7b0734cf1518f2abeafd64b92

Name:           myna
Version:        0.3.3
Release:        1.oculus1%{?dist}
Summary:        Offline speech-to-text dictation for the desktop
License:        AGPL-3.0-or-later
URL:            https://github.com/canonical/myna
Source0:        %{url}/archive/%{commit}/myna-%{commit}.tar.gz
Source1:        myna.service
Source2:        myna-server.service
Source3:        90-myna.preset
# Downloads the speech models (Settings > Keyboard > Dictation runs it when dictation is turned on)
Source4:        oculus-myna-models
# Weekly look for newer speech models, while dictation is on (the server itself never goes online)
Source5:        myna-models-update.service
Source6:        myna-models-update.timer
# Only the dictation daemon is built: no GTK programs, no test bed (their crates are not all in Fedora)
Patch:          oculus-myna-client-workspace.patch
# Fedora ships pipewire-rs 0.9, which lacks Stream::time()
Patch:          oculus-myna-pipewire-0.9.patch
Patch:          oculus-myna-pipewire-time.patch
# An OpenVINO GenAI Whisper adapter: the Intel NPU (and OpenVINO CPU/GPU) engine
Patch:          oculus-myna-openvino-adapter.patch
# Power-aware engine choice: the NPU, else CUDA on mains power, else the CPU
Patch:          oculus-myna-power-policy.patch
# Fedora ships websockets 15
Patch:          oculus-myna-websockets-15.patch

BuildRequires:  cargo-rpm-macros >= 24
# Also listed statically: `dnf builddep` in scripts/local-build.sh does not run %generate_buildrequires.
BuildRequires:  (crate(async-trait/default) >= 0.1.0 with crate(async-trait/default) < 0.2.0~)
BuildRequires:  (crate(base64/default) >= 0.22.0 with crate(base64/default) < 0.23.0~)
BuildRequires:  (crate(bytes/default) >= 1.0.0 with crate(bytes/default) < 2.0.0~)
BuildRequires:  (crate(futures-util/default) >= 0.3.0 with crate(futures-util/default) < 0.4.0~)
BuildRequires:  (crate(futures-util/sink) >= 0.3.0 with crate(futures-util/sink) < 0.4.0~)
BuildRequires:  (crate(gettext-rs/default) >= 0.7.0 with crate(gettext-rs/default) < 0.8.0~)
BuildRequires:  (crate(gettext-rs/gettext-system) >= 0.7.0 with crate(gettext-rs/gettext-system) < 0.8.0~)
BuildRequires:  (crate(gio/default) >= 0.21.0 with crate(gio/default) < 0.22.0~)
BuildRequires:  (crate(lewton/default) >= 0.10.0 with crate(lewton/default) < 0.11.0~)
BuildRequires:  (crate(pipewire/default) >= 0.9.0 with crate(pipewire/default) < 0.10.0~)
BuildRequires:  (crate(pipewire/v0_3_44) >= 0.9.0 with crate(pipewire/v0_3_44) < 0.10.0~)
BuildRequires:  (crate(rtrb/default) >= 0.4.0 with crate(rtrb/default) < 0.5.0~)
BuildRequires:  (crate(serde/default) >= 1.0.0 with crate(serde/default) < 2.0.0~)
BuildRequires:  (crate(serde/derive) >= 1.0.0 with crate(serde/derive) < 2.0.0~)
BuildRequires:  (crate(serde_json/default) >= 1.0.0 with crate(serde_json/default) < 2.0.0~)
BuildRequires:  (crate(thiserror/default) >= 2.0.0 with crate(thiserror/default) < 3.0.0~)
BuildRequires:  (crate(tokio/default) >= 1.0.0 with crate(tokio/default) < 2.0.0~)
BuildRequires:  (crate(tokio/io-std) >= 1.0.0 with crate(tokio/io-std) < 2.0.0~)
BuildRequires:  (crate(tokio/io-util) >= 1.0.0 with crate(tokio/io-util) < 2.0.0~)
BuildRequires:  (crate(tokio/macros) >= 1.0.0 with crate(tokio/macros) < 2.0.0~)
BuildRequires:  (crate(tokio/net) >= 1.0.0 with crate(tokio/net) < 2.0.0~)
BuildRequires:  (crate(tokio/process) >= 1.0.0 with crate(tokio/process) < 2.0.0~)
BuildRequires:  (crate(tokio/rt) >= 1.0.0 with crate(tokio/rt) < 2.0.0~)
BuildRequires:  (crate(tokio/rt-multi-thread) >= 1.0.0 with crate(tokio/rt-multi-thread) < 2.0.0~)
BuildRequires:  (crate(tokio/sync) >= 1.0.0 with crate(tokio/sync) < 2.0.0~)
BuildRequires:  (crate(tokio/time) >= 1.0.0 with crate(tokio/time) < 2.0.0~)
BuildRequires:  (crate(tokio-tungstenite/default) >= 0.29.0 with crate(tokio-tungstenite/default) < 0.30.0~)
BuildRequires:  (crate(zbus/default) >= 5.0.0 with crate(zbus/default) < 6.0.0~)
BuildRequires:  python3dist(hatchling)
BuildRequires:  python3dist(numpy) >= 2.3
BuildRequires:  python3dist(websockets) >= 15
BuildRequires:  gettext
BuildRequires:  clang-devel
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(libpipewire-0.3)
BuildRequires:  pkgconfig(libspa-0.2)
BuildRequires:  python3-devel
BuildRequires:  pyproject-rpm-macros
BuildRequires:  systemd-rpm-macros
%{?systemd_requires}

Requires:       %{name}-server = %{version}-%{release}
Requires:       ibus
Requires:       pipewire
Requires:       dconf

%description
Myna types what you say into the focused text field. Press the shortcut, speak, press it again. The recognised text
is committed through IBus. Recognition runs on this computer.

This package is the dictation daemon, myna-desktop.

%package        server
Summary:        Speech recognition server for Myna
BuildArch:      noarch
Requires:       python3-numpy
Requires:       python3-websockets
Requires:       python3-huggingface-hub
Requires:       python3-tqdm

%description    server
The server myna-desktop talks to over a Unix socket. It loads a recognition model on the first dictation and drops it
again after a while idle. The recognition engines are in the myna-server-* packages.

%package        server-openvino
Summary:        Intel NPU and OpenVINO engine for the Myna server
BuildArch:      noarch
Requires:       %{name}-server = %{version}-%{release}
Requires:       python3-openvino
Requires:       python3-openvino-genai
Requires:       libopenvino-intel-cpu-plugin
# The NPU: its plugin, the compiler it needs, and the kernel driver's user-space half
Requires:       libopenvino-intel-npu-plugin
Requires:       intel-npu-compiler
Requires:       intel-npu-driver

%description    server-openvino
Runs Whisper through OpenVINO GenAI: on the Intel NPU when the computer has one, else on the CPU. Models are
Intel's pre-converted OpenVINO ones. Start the server with --adapter openvino.

%package        server-whisper
Summary:        Whisper engine (CPU and NVIDIA GPU) for the Myna server
BuildArch:      noarch
Requires:       %{name}-server = %{version}-%{release}
Requires:       python3-faster-whisper
# NVIDIA GPUs: CTranslate2 loads cuBLAS when it first uses the GPU (negativo17's package, installed by the image)
Suggests:       libcublas

%description    server-whisper
Runs Whisper through faster-whisper and CTranslate2: on an NVIDIA GPU when the computer has one and it is on mains power,
else on the CPU. Start the server with --adapter oculus (power-aware) or --adapter whisper.

%prep
%autosetup -p1 -n myna-%{commit}
echo %{version} > client/.version
sed -i 's/^version = "0.0.0"/version = "%{version}"/' server/pyproject.toml
cd client
%cargo_prep

%generate_buildrequires
cd client
%cargo_generate_buildrequires
cd ../server
%pyproject_buildrequires

%build
cd client
%cargo_build -- -p myna-desktop
%{cargo_license_summary}
%{cargo_license} > ../LICENSE.dependencies
cd ../server
%pyproject_wheel

%install
install -Dm755 client/target/rpm/myna-desktop %{buildroot}%{_bindir}/myna-desktop
install -Dm644 client/data/glib-2.0/schemas/com.canonical.Myna.Dictation.gschema.xml \
    %{buildroot}%{_datadir}/glib-2.0/schemas/com.canonical.Myna.Dictation.gschema.xml
for po in client/myna-desktop/po/*.po; do
    lang=$(basename "$po" .po)
    install -d %{buildroot}%{_datadir}/locale/$lang/LC_MESSAGES
    msgfmt "$po" -o %{buildroot}%{_datadir}/locale/$lang/LC_MESSAGES/myna-desktop.mo
done
install -Dm644 %{SOURCE1} %{buildroot}%{_userunitdir}/myna.service
install -Dm644 %{SOURCE2} %{buildroot}%{_userunitdir}/myna-server.service
install -Dm755 %{SOURCE4} %{buildroot}%{_bindir}/oculus-myna-models
install -Dm644 %{SOURCE5} %{buildroot}%{_userunitdir}/myna-models-update.service
install -Dm644 %{SOURCE6} %{buildroot}%{_userunitdir}/myna-models-update.timer
install -Dm644 %{SOURCE3} %{buildroot}%{_prefix}/lib/systemd/user-preset/90-myna.preset
cd server
%pyproject_install
%pyproject_save_files -L myna

%check
cd server
PYTHONPATH=%{buildroot}%{python3_sitelib} %{python3} -c 'import myna.server.cli'

%files
%license LICENSE LICENSE.dependencies
%doc README.md
%{_bindir}/myna-desktop
%{_datadir}/glib-2.0/schemas/com.canonical.Myna.Dictation.gschema.xml
%{_datadir}/locale/*/LC_MESSAGES/myna-desktop.mo
%{_userunitdir}/myna.service
%{_prefix}/lib/systemd/user-preset/90-myna.preset

%files server -f %{pyproject_files}
%license LICENSE
%{_bindir}/myna-server
%{_bindir}/oculus-myna-models
%{_userunitdir}/myna-server.service
%{_userunitdir}/myna-models-update.service
%{_userunitdir}/myna-models-update.timer

%files server-openvino
# The adapter module lives in the server package; this one only brings the engine's dependencies

%files server-whisper
# The adapter module lives in the server package; this one only brings the engine's dependencies

%changelog
* Mon Dec 21 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 0.3.3-1.oculus1
- Initial package

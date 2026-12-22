# faster-whisper: Whisper on CTranslate2. It is Myna's whisper engine for the CPU and CUDA paths. Fedora does not ship it.
# The lines below are kept by scripts/follow-upstream-release.sh.
%global tag v1.2.1
%global commit 65882eee9f5cdbeeb2d877f1131d48cf241b327d

Name:           python-faster-whisper
Version:        1.2.1
Release:        1.oculus1%{?dist}
Summary:        Faster Whisper transcription with CTranslate2
License:        MIT
URL:            https://github.com/SYSTRAN/faster-whisper
Source0:        %{url}/archive/%{commit}/faster-whisper-%{commit}.tar.gz
BuildArch:      noarch

BuildRequires:  python3-devel
BuildRequires:  python3-pip
BuildRequires:  python3-setuptools
BuildRequires:  python3-wheel
# For %%check (the import), and so the dependency resolver knows the order
BuildRequires:  python3-ctranslate2
BuildRequires:  python3-av
BuildRequires:  python3-huggingface-hub
BuildRequires:  python3-tokenizers
BuildRequires:  python3-onnxruntime
BuildRequires:  python3-tqdm

%global _description %{expand:
faster-whisper is a reimplementation of OpenAI's Whisper model on CTranslate2, up to four times faster with less memory.}

%description %_description

%package -n python3-faster-whisper
Summary:        %{summary}

%description -n python3-faster-whisper %_description

%prep
%autosetup -p1 -n faster-whisper-%{commit}

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -L faster_whisper

%check
%pyproject_check_import

%files -n python3-faster-whisper -f %{pyproject_files}
%license LICENSE

%changelog
* Tue Dec 22 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 1.2.1-1.oculus1
- Initial package: Myna's Whisper engine for CPU and CUDA

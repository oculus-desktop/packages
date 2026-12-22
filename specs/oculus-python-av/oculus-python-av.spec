# PyAV: FFmpeg bindings. faster-whisper imports it to decode audio files. Fedora does not ship it.
# Pinned to 18.x on purpose, so there is no UPSTREAM marker: from 19.0 PyAV's sources are written in Nim and need the Nim
# toolchain, which Fedora does not have. 18.1 builds from source against Fedora's FFmpeg 9 and Cython 3.2.
# Move to the newest release when Fedora (or Rawhide, with a RAWHIDE marker) ships PyAV itself: the FEDORA marker watches for that.
%global srcname av

Name:           python-av
Version:        18.1.1
Release:        1.oculus1%{?dist}
Summary:        Pythonic bindings for FFmpeg
License:        BSD-3-Clause
URL:            https://github.com/PyAV-Org/PyAV
Source0:        %{url}/archive/refs/tags/v%{version}/PyAV-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  python3-devel
BuildRequires:  python3-pip
BuildRequires:  python3-setuptools >= 77
BuildRequires:  python3-wheel
BuildRequires:  python3-cython >= 3.1
BuildRequires:  pkgconfig(libavcodec)
BuildRequires:  pkgconfig(libavdevice)
BuildRequires:  pkgconfig(libavfilter)
BuildRequires:  pkgconfig(libavformat)
BuildRequires:  pkgconfig(libavutil)
BuildRequires:  pkgconfig(libswresample)
BuildRequires:  pkgconfig(libswscale)

%global _description %{expand:
PyAV is a Pythonic binding for the FFmpeg libraries: it decodes, encodes and filters audio and video.}

%description %_description

%package -n python3-av
Summary:        %{summary}

%description -n python3-av %_description

%prep
%autosetup -p1 -n PyAV-%{version}

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -L av
# A Python file among the licence files would be byte-compiled and its bytecode left unpackaged
find %{buildroot}%{python3_sitearch}/av-%{version}.dist-info/licenses -name '*.py' -delete
rm -rf %{buildroot}%{python3_sitearch}/av-%{version}.dist-info/licenses/__pycache__
sed -i '/licenses\/AUTHORS.py/d' %{pyproject_files}

%check
%pyproject_check_import

%files -n python3-av -f %{pyproject_files}
%license LICENSE.txt AUTHORS.rst
%{_bindir}/pyav

%changelog
* Tue Dec 22 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 18.1.1-1.oculus1
- Initial package: faster-whisper needs it to import

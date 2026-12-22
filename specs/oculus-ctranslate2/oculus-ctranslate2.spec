# CTranslate2: the inference engine behind faster-whisper (Myna's Whisper engine). Fedora does not ship it.
# One build serves every PC: the CUDA kernels are in it, and cuBLAS is loaded at run time (CUDA_DYNAMIC_LOADING), so a PC
# without an NVIDIA GPU never needs it. The lines below are kept by scripts/follow-upstream-release.sh.
%global tag v4.9.4
%global commit b2dc7a95117021d02025914bc5d98c4692e385e5
# git submodule third_party/cpu_features
# submodule-path: cpufeatures third_party/cpu_features
%global cpufeatures_commit 8a494eb1e158ec2050e5f699a504fbc9b896a43b

# Turing, Ampere (consumer), Ada and Blackwell, with PTX for later cards
%global cuda_archs 75-real;86-real;89-real;120-real;120-virtual

Name:           ctranslate2
Version:        4.9.4
Release:        1.oculus1%{?dist}
Summary:        Fast inference engine for Transformer models
License:        MIT AND BSD-3-Clause AND Apache-2.0
URL:            https://github.com/OpenNMT/CTranslate2
Source0:        %{url}/archive/%{commit}/CTranslate2-%{commit}.tar.gz
Source1:        https://github.com/google/cpu_features/archive/%{cpufeatures_commit}/cpu_features-%{cpufeatures_commit}.tar.gz
# spdlog, thrust/cub and pybind11 come from Fedora and the CUDA toolkit
Patch:          oculus-ctranslate2-system-libs.patch

BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  ninja-build
BuildRequires:  openblas-devel
BuildRequires:  onednn-devel
BuildRequires:  spdlog-devel
# The CUDA toolkit is built from negativo17's specs (specs/oculus-cuda-*, NEGATIVO17)
BuildRequires:  cuda-nvcc
BuildRequires:  cuda-cudart-devel
BuildRequires:  cuda-cudart-static
BuildRequires:  cccl-devel
BuildRequires:  libcurand-devel
BuildRequires:  libcublas-devel
BuildRequires:  python3-devel
BuildRequires:  python3-pip
BuildRequires:  python3-setuptools
BuildRequires:  python3-wheel
BuildRequires:  python3-pybind11
BuildRequires:  patchelf

Provides:       bundled(cpu_features) = 0.9

%description
CTranslate2 is a C++ and Python library for efficient inference with Transformer models, such as Whisper. It runs on
the CPU (int8 and float, with oneDNN and OpenBLAS) and on NVIDIA GPUs. The GPU path loads cuBLAS when it is first used
and is not needed on a PC without an NVIDIA GPU.

%package devel
Summary:        Development files for CTranslate2
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       json-devel
Provides:       bundled(half) = 2.2

%description devel
Headers and CMake files for building against CTranslate2.

%package -n python3-ctranslate2
Summary:        Python bindings for CTranslate2
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       python3dist(numpy)
Requires:       python3dist(pyyaml)

%description -n python3-ctranslate2
Python bindings for CTranslate2.

%prep
%autosetup -p1 -n CTranslate2-%{commit}
tar -xzf %{SOURCE1} --strip-components=1 -C third_party/cpu_features

%build
%cmake -G Ninja \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
    -DOPENBLAS_INCLUDE_DIR=%{_includedir}/openblas \
    -DBUILD_CLI=OFF -DBUILD_TESTS=OFF \
    -DOPENMP_RUNTIME=COMP \
    -DWITH_MKL=OFF -DWITH_OPENBLAS=ON -DWITH_DNNL=ON \
    -DWITH_CUDA=ON -DCUDA_DYNAMIC_LOADING=ON -DWITH_CUDNN=OFF \
    -DCMAKE_CUDA_ARCHITECTURES="%{cuda_archs}"
%cmake_build

%install
%cmake_install
# A bundled copy of nlohmann/json is installed too; Fedora's json-devel provides it
rm -rf %{buildroot}%{_includedir}/nlohmann
# The extension is linked against a staging copy, so no build root path is recorded in it
DESTDIR=$PWD/stage cmake --install %{__cmake_builddir}
export CTRANSLATE2_ROOT=$PWD/stage%{_prefix}
cd python
%pyproject_wheel
%pyproject_install
%pyproject_save_files -L ctranslate2
# setup.py adds the build root's library directory as an rpath
find %{buildroot}%{python3_sitearch} -name '*.so' -exec patchelf --remove-rpath {} +

%files
%license LICENSE
%{_libdir}/libctranslate2.so.*

%files devel
%{_includedir}/ctranslate2/
%{_includedir}/half_float/
%{_libdir}/libctranslate2.so
%{_libdir}/cmake/ctranslate2/

%files -n python3-ctranslate2 -f %{pyproject_files}
%{_bindir}/ct2-*

%changelog
* Tue Dec 22 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 4.9.4-1.oculus1
- Initial package: the Whisper engine for Myna's CPU and CUDA paths

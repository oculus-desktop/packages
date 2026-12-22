# acestep.cpp: ACE-Step 1.5 music generation on GGML, used by oculus-models (Drift). Fedora does not ship it.
# It builds against its own patched GGML fork (GGML_OP_SNAKE and others), which cannot be the llama-cpp package's
# libggml, so everything is private: libraries and backend modules sit in %%{_libdir}/acestep. As in llama-cpp the
# backends are modules (a CPU module per instruction set, CUDA in the -cuda subpackage). The project has no
# releases, so both commits are pinned here and moved by hand.
%global commit dea01b490beb0a58dfd6d4b8d37bfb8392236176
%global ggml_commit 9b044a1dabb929ba14444fab3fdff5ddebe067ee
%global shortcommit %(c=%{commit}; echo ${c:0:7})

# Turing, Ampere (consumer), Ada and Blackwell, with PTX for later cards (as in ctranslate2 and llama-cpp)
%global cuda_archs 75-real;86-real;89-real;120-real;120-virtual

Name:           acestep-cpp
Version:        0^20261222git%{shortcommit}
Release:        1.oculus1%{?dist}
Summary:        ACE-Step 1.5 music generation on GGML
License:        MIT
URL:            https://github.com/ServeurpersoCom/acestep.cpp
Source0:        %{url}/archive/%{commit}/acestep.cpp-%{commit}.tar.gz
Source1:        https://github.com/ServeurpersoCom/ggml/archive/%{ggml_commit}/ggml-%{ggml_commit}.tar.gz

ExclusiveArch:  x86_64

BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  ninja-build
# The CUDA toolkit comes from our own packages (specs/oculus-cuda-*, from negativo17's specs)
BuildRequires:  cuda-nvcc
BuildRequires:  cuda-cudart-devel
BuildRequires:  cuda-cudart-static
BuildRequires:  cccl-devel
BuildRequires:  libcublas-devel
# ggml's CUDA backend includes nvml.h and loads the driver's library when it runs
BuildRequires:  cuda-nvml-devel

Provides:       bundled(ggml) = 0.9
Provides:       bundled(cpp-httplib)
Provides:       bundled(yyjson)
Provides:       bundled(minimp3)

%description
acestep.cpp runs ACE-Step 1.5, a text to music model, with GGML: a language model writes lyrics and audio codes from a
description, a diffusion model and a decoder render them. It runs on the processor and, with acestep-cpp-cuda, on an
NVIDIA GPU. oculus-models starts ace-server for Drift and the other apps; the model files are downloaded on demand and
are not part of this package.

%package cuda
Summary:        CUDA backend for acestep.cpp
Requires:       %{name}%{?_isa} = %{version}-%{release}
Supplements:    (%{name} and kmod-nvidia)

%description cuda
The NVIDIA GPU backend for acestep.cpp, loaded as a module when ace-server starts. cuBLAS and the CUDA runtime come in
as dependencies. Without a driver the module is skipped.

%prep
%setup -q -n acestep.cpp-%{commit}
rm -rf ggml
tar -xzf %{SOURCE1}
mv ggml-%{ggml_commit} ggml
find . -name '.gitignore' -delete

%build
# -Bsymbolic: the modules use their own copies of ggml's helper functions
# The RPATH is the private directory, where libggml and the backend modules are
%cmake -G Ninja \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_RPATH=%{_libdir}/acestep \
    -DCMAKE_BUILD_WITH_INSTALL_RPATH=ON \
    -DCMAKE_MODULE_LINKER_FLAGS=-Wl,-Bsymbolic \
    -DCMAKE_SHARED_LINKER_FLAGS=-Wl,-Bsymbolic \
    -DGGML_BACKEND_DL=ON \
    -DGGML_BACKEND_DIR=%{_libdir}/acestep \
    -DGGML_CPU_ALL_VARIANTS=ON \
    -DGGML_NATIVE=OFF \
    -DGGML_CUDA=ON \
    -DGGML_CUDA_NO_VMM=ON \
    -DCMAKE_CUDA_ARCHITECTURES="%{cuda_archs}" \
    -DCMAKE_CUDA_FLAGS="-Xcompiler=-fPIC"
%cmake_build

%install
# The project has no install rules
mkdir -p %{buildroot}%{_bindir} %{buildroot}%{_libdir}/acestep
for b in ace-server ace-lm ace-synth ace-understand neural-codec mp3-codec; do
    install -p -m 0755 %{_vpath_builddir}/$b %{buildroot}%{_bindir}/$b
done
cp -a %{_vpath_builddir}/libggml*.so* %{buildroot}%{_libdir}/acestep/
rm -f %{buildroot}%{_libdir}/acestep/libggml.so %{buildroot}%{_libdir}/acestep/libggml-base.so

%files
%license LICENSE vendor/cpp-httplib/LICENSE
%doc README.md
%{_bindir}/ace-*
%{_bindir}/neural-codec
%{_bindir}/mp3-codec
%dir %{_libdir}/acestep
%{_libdir}/acestep/libggml.so.*
%{_libdir}/acestep/libggml-base.so.*
%{_libdir}/acestep/libggml-cpu-*.so

%files cuda
%{_libdir}/acestep/libggml-cuda.so

%changelog
* Tue Dec 22 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 0^20261222gitdea01b4-1.oculus1
- First package, from the commit in the spec

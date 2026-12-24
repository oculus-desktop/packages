# llama.cpp for Oculus Desktop: Fedora's llama-cpp with the backends loaded as modules at run time, so one build serves
# every PC. Fedora's build links ROCm into libggml and never loads modules, so an NVIDIA GPU cannot be used with it
# (see oculus-models). Here ggml is built with GGML_BACKEND_DL: the CPU code is one module per instruction set (the
# best one for the PC is picked at start) and the CUDA backend is a module in the llama-cpp-cuda subpackage, which
# only a PC with an NVIDIA GPU installs. llama.cpp releases a tag for every change, so there is no UPSTREAM marker and the
# tag is bumped by hand. It is ahead of Fedora's llama-cpp: the models oculus-models offers for debugging (Qwen3.8,
# Qwen4, Muse Glimmer) need a newer one.
%global tag b13689

# Turing, Ampere (consumer), Ada and Blackwell, with PTX for later cards (the same set as ctranslate2)
%global cuda_archs 75-real;86-real;89-real;120-real;120-virtual

Summary:        Port of Facebook's LLaMA model in C/C++
Name:           llama-cpp
Version:        %{tag}
# Sorts above Fedora's llama-cpp of the same version, so ours is the one installed
Release:        1.oculus1%{?dist}

License:        MIT AND Apache-2.0 AND LicenseRef-Fedora-Public-Domain
URL:            https://github.com/ggml-org/llama.cpp
Source0:        %{url}/archive/%{version}.tar.gz#/llama.cpp-%{version}.tar.gz

ExclusiveArch:  x86_64

BuildRequires:  cmake
BuildRequires:  ninja-build
BuildRequires:  gcc-c++
BuildRequires:  libcurl-devel
BuildRequires:  openssl-devel
BuildRequires:  pthreadpool-devel
# The CUDA toolkit comes from our own packages (specs/oculus-cuda-*, from negativo17's specs)
BuildRequires:  cuda-nvcc
BuildRequires:  cuda-cudart-devel
BuildRequires:  cuda-cudart-static
BuildRequires:  cccl-devel
BuildRequires:  libcublas-devel
# Header only: the CUDA module loads the driver's NVML when it runs
BuildRequires:  cuda-nvml-devel

Requires:       curl
Recommends:     numactl
# Replaces Fedora's llama-cpp, which has no CUDA and cannot load modules
Obsoletes:      llama-cpp < %{version}-%{release}

%description
llama.cpp runs LLaMA-family and other language models on the CPU and on GPUs, with 2- to 8-bit quantization. This
build loads its compute backends as modules. The CPU module for the best instruction set on the PC is used; the CUDA
module is in llama-cpp-cuda.

%package cuda
Summary:        CUDA backend for llama.cpp
Requires:       %{name}%{?_isa} = %{version}-%{release}
Supplements:    (%{name} and kmod-nvidia)

%description cuda
The NVIDIA GPU backend for ggml, as a module that llama.cpp loads when it starts. Install it only on a PC with an
NVIDIA GPU. cuBLAS and the CUDA runtime come in as dependencies. Without a driver the module is skipped.

%package devel
Summary:        Development files for llama.cpp
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
Headers, CMake files and the pkg-config file for building against llama.cpp and ggml.

%prep
%autosetup -p1 -n llama.cpp-%{version}
# gcc 15 include cstdint
sed -i '/#include <vector.*/a#include <cstdint>' src/llama-mmap.h
find . -name '.gitignore' -delete
# Sonames for the tool libraries, as Fedora's package has them
for t in batched-bench llama-bench cli completion fit-params perplexity quantize server; do
    sed -i -e 's@WINDOWS_EXPORT_ALL_SYMBOLS ON@WINDOWS_EXPORT_ALL_SYMBOLS ON VERSION ${LLAMA_VERSION_BASE} SOVERSION 0@' tools/$t/CMakeLists.txt
done

%build
# The CUDA objects must be position independent: the hardened Fedora link flags make PIE programs
# No VMM: the build has no libcuda stub to link against (the driver is the PC's), and the module then needs no driver
# library to load, only cudart and cuBLAS. The memory pool is the older one, a little less frugal.
# No web UI: building it downloads prebuilt assets from Hugging Face. The server's API is all oculus-models uses.
# -Bsymbolic: the modules use their own copies of ggml's helper functions, never another backend's of the same name
%cmake -G Ninja \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_LIBDIR=%{_lib} \
    -DCMAKE_SKIP_RPATH=ON \
    -DCMAKE_MODULE_LINKER_FLAGS=-Wl,-Bsymbolic \
    -DCMAKE_SHARED_LINKER_FLAGS=-Wl,-Bsymbolic \
    -DGGML_BACKEND_DL=ON \
    -DGGML_BACKEND_DIR=%{_libdir}/ggml \
    -DGGML_CPU_ALL_VARIANTS=ON \
    -DGGML_NATIVE=OFF \
    -DGGML_CUDA=ON \
    -DGGML_CUDA_NO_VMM=ON \
    -DCMAKE_CUDA_ARCHITECTURES="%{cuda_archs}" \
    -DCMAKE_CUDA_FLAGS="-Xcompiler=-fPIC" \
    -DLLAMA_BUILD_EXAMPLES=OFF \
    -DLLAMA_BUILD_TESTS=OFF \
    -DLLAMA_BUILD_UI=OFF \
    -DLLAMA_USE_PREBUILT_UI=OFF \
    -DLLAMA_BUILD_SERVER=ON \
    -DLLAMA_BUILD_TOOLS=ON
%cmake_build

%install
%cmake_install
rm -f %{buildroot}%{_libdir}/libggml_shared.*

%files
%license LICENSE
%{_libdir}/libllama.so.*
%{_libdir}/libllama-*-impl.so.*
%{_libdir}/libllama-common.so.*
%{_libdir}/libmtmd.so.*
%{_libdir}/libggml.so.*
%{_libdir}/libggml-base.so.*
# The CPU modules, one per instruction set
%dir %{_libdir}/ggml
%{_libdir}/ggml/libggml-cpu-*.so
%{_bindir}/llama
%{_bindir}/llama-*

%files cuda
%dir %{_libdir}/ggml
%{_libdir}/ggml/libggml-cuda.so

%files devel
%dir %{_libdir}/cmake/llama
%dir %{_libdir}/cmake/ggml
%doc README.md
%{_includedir}/gguf.h
%{_includedir}/ggml*.h
%{_includedir}/llama*.h
%{_includedir}/mtmd*.h
%{_libdir}/libllama.so
%{_libdir}/libllama-*-impl.so
%{_libdir}/libllama-common.so
%{_libdir}/libmtmd.so
%{_libdir}/libggml.so
%{_libdir}/libggml-base.so
%{_libdir}/cmake/llama/*.cmake
%{_libdir}/cmake/ggml/*.cmake
%{_libdir}/pkgconfig/llama.pc

%changelog
* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - b13689-1.oculus1
- Update to b13689 (Qwen4, Qwen3.8 and newer models)

* Tue Dec 22 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - b9840-2.oculus1
- Rebuild of Fedora's llama-cpp b9840-2 with run-time loaded backends, the CPU modules for each instruction set and a CUDA module (llama-cpp-cuda); no ROCm

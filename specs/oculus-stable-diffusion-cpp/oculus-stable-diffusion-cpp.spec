# stable-diffusion.cpp: image and video generation on GGML (FLUX.2, Z-Image, Wan, SD), used by oculus-models (Atelier).
# Fedora does not ship it. It builds against the project's own GGML fork, which cannot be the llama-cpp package's
# libggml, so libraries and backend modules are private in %%{_libdir}/stable-diffusion-cpp. As in llama-cpp the
# backends are modules (a CPU module per instruction set, CUDA in the -cuda subpackage). The project has no tagged
# releases, so all commits are pinned here and moved by hand.
%global commit addada676a2a1f23b49c69ad416185b72b74084d
%global ggml_commit a40bdf1511f543cf722e34be2378e80351c90835
%global webp_commit 0c9546f7efc61eac7f79ae115c3f99c91c21c443
%global webm_commit 5bf12267eea773a32fcf4949de52b0add158a8d5
%global cutlass_commit ad7b2f5e84fcfa124cb02b91d5bd26d238c0459e
%global shortcommit %(c=%{commit}; echo ${c:0:7})
%global privlib %{_libdir}/stable-diffusion-cpp

# Turing, Ampere (consumer), Ada and Blackwell, with PTX for later cards (as in llama-cpp and acestep-cpp)
%global cuda_archs 75-real;86-real;89-real;120-real;120-virtual

Name:           stable-diffusion-cpp
Version:        0^20261222git%{shortcommit}
Release:        3.oculus1%{?dist}
Summary:        Image and video generation with GGML
License:        MIT
URL:            https://github.com/leejet/stable-diffusion.cpp
Source0:        %{url}/archive/%{commit}/stable-diffusion.cpp-%{commit}.tar.gz
Source1:        https://github.com/leejet/ggml/archive/%{ggml_commit}/ggml-%{ggml_commit}.tar.gz
Source2:        https://github.com/webmproject/libwebp/archive/%{webp_commit}/libwebp-%{webp_commit}.tar.gz
Source3:        https://github.com/webmproject/libwebm/archive/%{webm_commit}/libwebm-%{webm_commit}.tar.gz
# Headers only, used at build time for the CUDA attention and int8 kernels
Source4:        https://github.com/NVIDIA/cutlass/archive/%{cutlass_commit}/cutlass-%{cutlass_commit}.tar.gz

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
BuildRequires:  cuda-nvml-devel
BuildRequires:  patchelf

Provides:       bundled(ggml)
Provides:       bundled(libwebp)
Provides:       bundled(libwebm)

%description
stable-diffusion.cpp runs diffusion models for images and short videos (FLUX.2, Z-Image, Wan and Stable Diffusion
families) with GGML, on the processor and, with stable-diffusion-cpp-cuda, on an NVIDIA GPU, with offloading to system
memory for models larger than the card. oculus-models starts sd-server for Atelier; the model files are downloaded on
demand and are not part of this package.

# The driver's library comes with the NVIDIA driver, which is not a dependency of the package
%global __requires_exclude ^libcuda\\.so\\.1.*$

%package cuda
Summary:        NVIDIA GPU build of the stable-diffusion.cpp server
Requires:       %{name}%{?_isa} = %{version}-%{release}
Supplements:    (%{name} and kmod-nvidia)

%description cuda
sd-server-cuda, a build of the server whose CUDA kernels are part of the program (the project does not make them a
loadable module). oculus-models starts it instead of sd-server when an NVIDIA GPU is usable. cuBLAS comes in as a
dependency and the driver's libcuda is needed to run it.

%prep
%setup -q -n stable-diffusion.cpp-%{commit}
rm -rf ggml thirdparty/libwebp thirdparty/libwebm
tar -xzf %{SOURCE1}; mv ggml-%{ggml_commit} ggml
tar -xzf %{SOURCE2}; mv libwebp-%{webp_commit} thirdparty/libwebp
tar -xzf %{SOURCE3}; mv libwebm-%{webm_commit} thirdparty/libwebm
tar -xzf %{SOURCE4}; rm -rf thirdparty/cutlass; mv cutlass-%{cutlass_commit} thirdparty/cutlass
find . -name '.gitignore' -delete
# The program calls the driver (libcuda) directly, and the project links it by a CMake target that needs the driver's
# development stub, which is not in the toolkit packages and must not be in the build root. The link leaves the
# driver's functions open and the library is added as a runtime dependency in %%install.
# Left open on its own, the link resolves every driver call to address 0 (the executable gets no dynamic symbol for it), and
# the first call, a backend probe, crashes with a null call on every NVIDIA GPU (found on an RTX 4070 laptop). So the link
# also gets a stub libcuda.so.1 with the driver functions the program calls (the names are the ones cuda.h maps to, such
# as cuCtxPushCurrent_v2; list them again with nm -u on the objects when the project starts calling more); the real library replaces it at run time.
sed -i 's|target_link_libraries(${SD_LIB} PUBLIC CUDA::cuda_driver)|# driver library added after the link|' CMakeLists.txt

%build
mkdir cuda-stub
for fn in cuInit cuGetErrorString cuDeviceGetByPCIBusId cuDeviceGetAttribute \
          cuDevicePrimaryCtxRetain cuDevicePrimaryCtxRelease_v2 cuCtxGetCurrent cuCtxSetCurrent \
          cuCtxPushCurrent_v2 cuCtxPopCurrent_v2 cuMemHostRegister_v2 cuMemHostUnregister; do
    echo "int $fn(void) { return 1; }"
done > cuda-stub/stub.c
gcc -shared -fPIC -nostdlib -Wl,-soname,libcuda.so.1 -o cuda-stub/libcuda.so.1 cuda-stub/stub.c
# Two builds: the plain one with GGML's modules for each processor generation, and one with CUDA in the program
# -Bsymbolic: the modules use their own copies of ggml's helper functions
# The web interface needs pnpm and the network, and TLS is only for the downloader we do not use
%global sd_common -G Ninja -DCMAKE_BUILD_TYPE=Release -DSD_BUILD_EXAMPLES=ON -DSD_SERVER_BUILD_FRONTEND=OFF -DSD_OPENSSL=OFF -DGGML_NATIVE=OFF
%cmake %{sd_common} \
    -B build-cpu \
    -DCMAKE_INSTALL_RPATH=%{privlib} \
    -DCMAKE_BUILD_WITH_INSTALL_RPATH=ON \
    -DCMAKE_MODULE_LINKER_FLAGS=-Wl,-Bsymbolic \
    -DCMAKE_SHARED_LINKER_FLAGS=-Wl,-Bsymbolic \
    -DSD_BUILD_SHARED_GGML_LIB=ON \
    -DGGML_BACKEND_DL=ON \
    -DGGML_BACKEND_DIR=%{privlib} \
    -DGGML_CPU_ALL_VARIANTS=ON
cmake --build build-cpu %{?_smp_mflags}

%cmake %{sd_common} \
    -B build-cuda \
    -DCMAKE_INSTALL_RPATH=%{privlib} \
    -DCMAKE_BUILD_WITH_INSTALL_RPATH=ON \
    -DSD_CUDA=ON \
    -DCMAKE_EXE_LINKER_FLAGS=-Wl,--unresolved-symbols=ignore-in-object-files \
    -DCMAKE_CXX_STANDARD_LIBRARIES="-Wl,--no-as-needed $PWD/cuda-stub/libcuda.so.1" \
    -DGGML_CUDA_NO_VMM=ON \
    -DCMAKE_CUDA_ARCHITECTURES="%{cuda_archs}" \
    -DCMAKE_CUDA_FLAGS="-Xcompiler=-fPIC"
cmake --build build-cuda %{?_smp_mflags}

%install
mkdir -p %{buildroot}%{_bindir} %{buildroot}%{privlib}
install -p -m 0755 build-cpu/bin/sd-cli %{buildroot}%{_bindir}/sd-cli
install -p -m 0755 build-cpu/bin/sd-server %{buildroot}%{_bindir}/sd-server
install -p -m 0755 build-cuda/bin/sd-server %{buildroot}%{_bindir}/sd-server-cuda
patchelf --add-needed libcuda.so.1 %{buildroot}%{_bindir}/sd-server-cuda
find build-cpu -name 'libggml*.so*' -exec cp -a {} %{buildroot}%{privlib}/ \;
find build-cpu -name 'libwebm*.so*' -exec cp -a {} %{buildroot}%{privlib}/ \;
find %{buildroot}%{privlib} -name 'libggml.so' -delete
find %{buildroot}%{privlib} -name 'libggml-base.so' -delete

%files
%license LICENSE
%doc README.md
%{_bindir}/sd-cli
%{_bindir}/sd-server
%dir %{privlib}
%{privlib}/libggml.so.*
%{privlib}/libggml-base.so.*
%{privlib}/libggml-cpu-*.so
%{privlib}/libwebm*.so*

%files cuda
%{_bindir}/sd-server-cuda

%changelog
* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 0^20261222gitaddada6-3.oculus1
- Rebuild so that its debug symbols are published; they were too large for the package repository

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 0^20261222gitaddada6-2.oculus1
- Link the CUDA server against a libcuda stub so it starts on a PC with the driver installed

* Tue Dec 22 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 0^20261222gitaddada6-1.oculus1
- First package, from the commits in the spec

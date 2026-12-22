## START: Set by rpmautospec
## (rpmautospec version 0.8.5)
## RPMAUTOSPEC: autorelease, autochangelog
%define autorelease(e:s:pb:n) %{?-p:0.}%{lua:
    release_number = 4;
    base_release_number = tonumber(rpm.expand("%{?-b*}%{!?-b:1}"));
    print(release_number + base_release_number - 1);
}%{?-e:.%{-e*}}%{?-s:.%{-s*}}%{!?-n:%{?dist}}
## END: Set by rpmautospec

#
# Copyright (C) 2026 Intel Corporation
#
# Please submit issues or comments https://github.com/openvinotoolkit/openvino/issues

%global so_ver 2651

# GCC LTO fails to link the NPU compiler against its bundled LLVM/MLIR static libraries
%global _lto_cflags %{nil}

%global onednn_commit 12bc410b707814ea1e9082094cb2e930c9e6c319
%global mlas_commit d1bc25ec4660cddd87804fcf03b2411b5dfb2e94
%global onednn_gpu_commit ea401d0eac9f4b7abb2fc52a38eb59bc17fe6067
%global l0_npu_ext_commit b11dc98b48f9f0dbb8c3b44f73b42f295a32097f
%global ternocl_commit 43ce83e1cdec77ecf83bf5680b1d4393d1b1e7e6
# NPU Compiler 8.5.0 public sources for OpenVINO 2026.5.1
%global npu_compiler_commit 2504676f126743605ce9551f23d108775e32e262
%global npu_llvm_commit 980c1ca33aad7bda278934cbb1e03268b92cf64e
%global npu_llvm_shortcommit %{sub %{npu_llvm_commit} 1 7}
%global npu_costmodel_commit 13b2a659a49522738c2b5ca7ab77abe485f73b16
%global npu_elf_commit 5f0cf383811c2481fac8799b31bbe88d83e1562d

%global desc %{expand:OpenVINO is an open-source toolkit for optimizing and deploying deep learning
models from cloud to edge. It accelerates deep learning inference across
various use cases, such as generative AI, video, audio, and language with
models from popular frameworks like PyTorch, TensorFlow, ONNX, and more.}

Name:           openvino
Version:        2026.5.1
Release:        4.oculus1%{?dist}
Summary:        Toolkit for optimizing and deploying AI inference

# Most of the source code is Apache-2.0, with the following exceptions:
# src/core/reference/include/openvino/reference/deformable_psroi_pooling.hpp : MIT
# src/core/src/type/nf4.cpp : MIT
# src/plugins/intel_cpu/src/hash_builder.hpp : BSL-1.0
# src/core/reference/include/openvino/reference/interpolate_pil.hpp : HPND
# oneDNN: BSL-1.0, BSD-3-Clause, (GPL-2.0-only OR BSD-3-Clause), MIT
# TernOCL: BSD-3-Clause
# level-zero-npu-extensions: MIT
# npu-compiler-llvm: Apache-2.0 WITH LLVM-exception OR NCSA
License:        Apache-2.0 AND MIT AND BSL-1.0 AND HPND AND BSD-3-Clause AND (GPL-2.0-only OR BSD-3-Clause) AND (Apache-2.0 WITH LLVM-exception OR NCSA)
URL:            https://github.com/openvinotoolkit/openvino

Source0:        %{url}/archive/%{version}/%{name}-%{version}.tar.gz
Source1:        https://github.com/openvinotoolkit/oneDNN/archive/%{onednn_commit}/onednn-%{sub %{onednn_commit} 1 7}.tar.gz
Source2:        https://github.com/openvinotoolkit/mlas/archive/%{mlas_commit}/mlas-%{sub %{mlas_commit} 1 7}.tar.gz
Source3:        https://github.com/oneapi-src/oneDNN/archive/%{onednn_gpu_commit}/onednn-gpu-%{sub %{onednn_gpu_commit} 1 7}.tar.gz
Source4:        https://github.com/intel/level-zero-npu-extensions/archive/%{l0_npu_ext_commit}/level-zero-npu-extensions-%{sub %{l0_npu_ext_commit} 1 7}.tar.gz
Source5:        https://github.com/openvinotoolkit/npu_compiler/archive/%{npu_compiler_commit}/npu_compiler-%{sub %{npu_compiler_commit} 1 7}.tar.gz
Source6:        https://github.com/intel-staging/npu-compiler-llvm/archive/%{npu_llvm_commit}/npu-compiler-llvm-%{npu_llvm_shortcommit}.tar.gz
Source7:        https://github.com/intel/npu-nn-cost-model/archive/%{npu_costmodel_commit}/npu-nn-cost-model-%{sub %{npu_costmodel_commit} 1 7}.tar.gz
Source8:        https://github.com/openvinotoolkit/npu_compiler_elf/archive/%{npu_elf_commit}/npu_compiler_elf-%{sub %{npu_elf_commit} 1 7}.tar.gz
Source9:        https://github.com/libxsmm/TernOCL/archive/%{ternocl_commit}/TernOCL-%{sub %{ternocl_commit} 1 7}.tar.gz

Patch0:         protobuf_version.patch
Patch1:         xbyak-gflags-system-modules.patch
Patch2:         samples-system-gflags-json.patch
# Fedora ships ONNX 1.21
Patch3:         onnx_version.patch
# Use the system flatbuffers found by OpenVINO for the NPU compiler as well
Patch4:         npu-compiler-system-flatbuffers.patch
# Take the NPU compiler commit hash from the spec instead of git
Patch5:         npu-compiler-commit-hash.patch
# Do not configure the NPU driver compiler tests when ENABLE_TESTS is OFF
Patch6:         npu-compiler-driver-tests.patch
# Build the NPU plugin and compiler against system Level Zero
Patch7:         npu-system-level-zero.patch
# Keep the NPU compiler CiD/CiP components out of the CPack RPM settings
Patch8:         npu-compiler-cpack-components.patch
# Only add -Werror to the NPU compiler when CMAKE_COMPILE_WARNING_AS_ERROR is set
Patch9:         npu-compiler-no-werror.patch
# Keep CPU thread pinning inside the core list (an out-of-range read aborted under libstdc++ assertions)
Patch:          oculus-openvino-thread-pinning-bounds.patch

ExclusiveArch:  x86_64

BuildRequires:  cmake >= 3.26
BuildRequires:  flatbuffers-compiler
BuildRequires:  flatbuffers-devel
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  gflags-devel
BuildRequires:  git-core
BuildRequires:  glibc-devel
BuildRequires:  nlohmann-json-devel >= 3.9.0
BuildRequires:  oneapi-level-zero-devel
BuildRequires:  onnx-devel >= 1.21.0
BuildRequires:  opencl-headers
BuildRequires:  pkgconfig(OpenCL)
BuildRequires:  protobuf-devel >= 5.26.0
BuildRequires:  pugixml-devel
BuildRequires:  pybind11-devel >= 3.0.1
BuildRequires:  python3-devel >= 3.11
BuildRequires:  python3-numpy
BuildRequires:  python3-setuptools >= 77
BuildRequires:  python3-wheel
BuildRequires:  snappy-devel
BuildRequires:  tbb-devel
BuildRequires:  xbyak-devel
BuildRequires:  zlib-devel

Requires:       lib%{name}-ir-frontend = %{version}-%{release}
Requires:       lib%{name}-pytorch-frontend = %{version}-%{release}
Requires:       lib%{name}-onnx-frontend = %{version}-%{release}
Requires:       lib%{name}-paddle-frontend = %{version}-%{release}
Requires:       lib%{name}-tensorflow-frontend = %{version}-%{release}
Requires:       lib%{name}-tensorflow-lite-frontend = %{version}-%{release}
Requires:       lib%{name}-gguf-frontend = %{version}-%{release}
Recommends:     lib%{name}-auto-plugin = %{version}-%{release}
Recommends:     lib%{name}-auto-batch-plugin = %{version}-%{release}
Recommends:     lib%{name}-hetero-plugin = %{version}-%{release}
Recommends:     lib%{name}-intel-cpu-plugin = %{version}-%{release}
Recommends:     lib%{name}-intel-gpu-plugin = %{version}-%{release}
Recommends:     lib%{name}-intel-npu-plugin = %{version}-%{release}

%description
%{desc}


%package -n lib%{name}-devel
Summary:        Development files for %{name}
Provides:       %{name}-devel = %{version}-%{release}
Obsoletes:      %{name}-devel < 2025.1.0-14
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       tbb-devel
%description -n lib%{name}-devel
%{desc}
.
This package provides the headers and libraries for developing applications
with OpenVINO.


## Plugins ##

%package -n lib%{name}-auto-plugin
Summary:        Auto / Multi software plugin for OpenVINO
%description -n lib%{name}-auto-plugin
%{desc}
.
This package provides the Auto / Multi software plugin for OpenVINO.


%package -n lib%{name}-auto-batch-plugin
Summary:        Automatic batch software plugin for OpenVINO
%description -n lib%{name}-auto-batch-plugin
%{desc}
.
This package provides the automatic batch software plugin for OpenVINO.


%package -n lib%{name}-hetero-plugin
Summary:        Hetero plugin for OpenVINO
%description -n lib%{name}-hetero-plugin
%{desc}
.
This package provides the hetero plugin for OpenVINO.


%package -n lib%{name}-intel-cpu-plugin
Summary:        Intel CPU plugin for OpenVINO
# Forked version of OpenVINO oneDNN does not have a proper version
Provides:       bundled(onednn)
# Intel MLAS
Provides:       bundled(mlas)
%description -n lib%{name}-intel-cpu-plugin
%{desc}
.
This package provides the Intel CPU plugin for OpenVINO.


%package -n lib%{name}-intel-gpu-plugin
Summary:        Intel GPU plugin for OpenVINO
# Forked version of oneapi-src/oneDNN used by the GPU plugin
Provides:       bundled(onednn-gpu)
Provides:       bundled(ternocl)

%description -n lib%{name}-intel-gpu-plugin
%{desc}
.
This package provides the Intel GPU plugin for OpenVINO.


%package -n lib%{name}-intel-npu-plugin
Summary:        Intel NPU plugin for OpenVINO
License:        Apache-2.0 AND MIT
Requires:       %{name}%{?_isa} = %{version}-%{release}
# NPU graph extension headers, not packaged separately in Fedora
Provides:       bundled(level-zero-npu-extensions)
Recommends:     intel-npu-compiler%{?_isa} = %{version}-%{release}
Recommends:     intel-npu-driver%{?_isa}

%description -n lib%{name}-intel-npu-plugin
%{desc}
.
This package provides the Intel NPU plugin for OpenVINO.


## NPU Compiler ##

%package -n intel-npu-compiler
Summary:        Intel NPU compiler for OpenVINO and the NPU driver
License:        Apache-2.0 AND MIT AND (Apache-2.0 WITH LLVM-exception OR NCSA)
Requires:       %{name}%{?_isa} = %{version}-%{release}
# Intel fork of LLVM/MLIR that tracks LLVM main
Provides:       bundled(llvm) = 23.0.0~git%{npu_llvm_shortcommit}
Provides:       bundled(npu-nn-cost-model)
Provides:       bundled(npu_compiler_elf)

%description -n intel-npu-compiler
Intel NPU device is an AI inference accelerator integrated with Intel client
CPUs, starting from Intel Core Ultra generation of CPUs (formerly known as
Meteor Lake). It enables energy-efficient execution of artificial neural
network tasks.
.
This package provides the Intel NPU compiler used by the OpenVINO NPU plugin
and by the Intel NPU user mode driver.


## Frontend shared libraries ##

%package -n lib%{name}-ir-frontend
Summary:        OpenVINO IR Frontend
Requires:       %{name}%{?_isa} = %{version}-%{release}
%description -n lib%{name}-ir-frontend
%{desc}
.
This package provides the IR frontend for OpenVINO.


%package -n lib%{name}-onnx-frontend
Summary:        OpenVINO ONNX Frontend
Requires:       %{name}%{?_isa} = %{version}-%{release}
%description -n lib%{name}-onnx-frontend
%{desc}
.
This package provides the ONNX frontend for OpenVINO.


%package -n lib%{name}-paddle-frontend
Summary:        OpenVINO Paddle Frontend
Requires:       %{name}%{?_isa} = %{version}-%{release}
%description -n lib%{name}-paddle-frontend
%{desc}
.
This package provides the Paddle frontend for OpenVINO.


%package -n lib%{name}-pytorch-frontend
Summary:        OpenVINO PyTorch Frontend
Requires:       %{name}%{?_isa} = %{version}-%{release}
%description -n lib%{name}-pytorch-frontend
%{desc}
.
This package provides the PyTorch frontend for OpenVINO.


%package -n lib%{name}-tensorflow-frontend
Summary:        OpenVINO TensorFlow Frontend
Requires:       %{name}%{?_isa} = %{version}-%{release}
%description -n lib%{name}-tensorflow-frontend
%{desc}
.
This package provides the TensorFlow frontend for OpenVINO.


%package -n lib%{name}-tensorflow-lite-frontend
Summary:        OpenVINO TensorFlow Lite Frontend
Requires:       %{name}%{?_isa} = %{version}-%{release}
%description -n lib%{name}-tensorflow-lite-frontend
%{desc}
.
This package provides the TensorFlow Lite frontend for OpenVINO.


%package -n lib%{name}-gguf-frontend
Summary:        OpenVINO GGUF Frontend
Requires:       %{name}%{?_isa} = %{version}-%{release}
%description -n lib%{name}-gguf-frontend
%{desc}
.
This package provides the GGUF frontend for OpenVINO.


## Samples ##

%package -n %{name}-samples
Summary:        C and C++ samples for OpenVINO
BuildArch:      noarch
Requires:       lib%{name}-devel = %{version}-%{release}
Requires:       cmake
Requires:       gcc-c++
Requires:       gcc
Requires:       glibc-devel
Requires:       gflags-devel
Requires:       nlohmann-json-devel
Requires:       make
Requires:       pkgconf-pkg-config
Suggests:       opencv-devel >= 3.0
Suggests:       ocl-icd-devel
Suggests:       opencl-headers
%description -n %{name}-samples
%{desc}
.
This package provides C and C++ source code samples demonstrating how to
use OpenVINO runtime and APIs.


%package -n python3-%{name}
Summary:        OpenVINO Python API
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       python3-numpy
%description -n python3-%{name}
OpenVINO Python API allowing users to use the OpenVINO library in their Python
code. Python API provides bindings to basic and advanced APIs from OpenVINO
runtime.


%prep
%autosetup -N

# Fedora provides newer NumPy versions
sed -i -E 's/(numpy>=[0-9.]+),<[0-9.]+/\1/' pyproject.toml src/bindings/python/requirements.txt

# Intel CPU plugin thirdparty deps
tar -xf %{SOURCE1} -C src/plugins/intel_cpu/thirdparty/onednn --strip-components=1
tar -xf %{SOURCE2} -C src/plugins/intel_cpu/thirdparty/mlas --strip-components=1

# Intel GPU plugin thirdparty deps
tar -xf %{SOURCE3} -C src/plugins/intel_gpu/thirdparty/onednn_gpu --strip-components=1
tar -xf %{SOURCE9} -C src/plugins/intel_gpu/thirdparty/TernOCL --strip-components=1
cp -p src/plugins/intel_gpu/thirdparty/TernOCL/LICENSE.md LICENSE.TernOCL

# Intel NPU plugin thirdparty deps
tar -xf %{SOURCE4} -C src/plugins/intel_npu/thirdparty/level-zero-ext --strip-components=1
cp -p src/plugins/intel_npu/thirdparty/level-zero-ext/LICENSE.txt LICENSE.level-zero-npu-extensions

# Intel NPU compiler, built as an OpenVINO extra module
mkdir -p thirdparty/npu_compiler
tar -xf %{SOURCE5} -C thirdparty/npu_compiler --strip-components=1
pushd thirdparty/npu_compiler/thirdparty
tar -xf %{SOURCE6} -C llvm-project --strip-components=1 \
    npu-compiler-llvm-%{npu_llvm_commit}/cmake \
    npu-compiler-llvm-%{npu_llvm_commit}/llvm \
    npu-compiler-llvm-%{npu_llvm_commit}/mlir \
    npu-compiler-llvm-%{npu_llvm_commit}/third-party
tar -xf %{SOURCE7} -C vpucostmodel --strip-components=1
tar -xf %{SOURCE8} -C elf --strip-components=1
popd
cp -p thirdparty/npu_compiler/LICENSE LICENSE.npu_compiler
cp -p thirdparty/npu_compiler/thirdparty/llvm-project/llvm/LICENSE.TXT LICENSE.npu-compiler-llvm
cp -p thirdparty/npu_compiler/thirdparty/vpucostmodel/LICENSE LICENSE.npu-nn-cost-model
cp -p thirdparty/npu_compiler/thirdparty/elf/LICENCE LICENSE.npu_compiler_elf

%autopatch -p1

# Python bindings: remove openvino-telemetry (not in Fedora)
# It is present in both pyproject.toml (root) and src/bindings/python/requirements.txt
sed -i '/openvino-telemetry/d' pyproject.toml
sed -i '/openvino-telemetry/d' src/bindings/python/requirements.txt


%build
%cmake \
      -DCMAKE_BUILD_TYPE=RelWithDebInfo \
      -DCMAKE_POLICY_VERSION_MINIMUM="3.5.0" \
      -DCMAKE_CXX_FLAGS="%{optflags} -Wformat -Wformat-security -Wno-free-nonheap-object -Wno-array-bounds -Wno-stringop-overflow" \
      -DCMAKE_COMPILE_WARNING_AS_ERROR=OFF \
      -DCMAKE_NO_SYSTEM_FROM_IMPORTED=ON \
      -DENABLE_CLANG_FORMAT=OFF \
      -DENABLE_PRECOMPILED_HEADERS=OFF \
      -DBUILD_SHARED_LIBS=ON \
      -DCPACK_GENERATOR=RPM \
      -DENABLE_OV_ONNX_FRONTEND=ON \
      -DENABLE_OV_PADDLE_FRONTEND=ON \
      -DENABLE_OV_PYTORCH_FRONTEND=ON \
      -DENABLE_OV_IR_FRONTEND=ON \
      -DENABLE_OV_TF_FRONTEND=ON \
      -DENABLE_OV_TF_LITE_FRONTEND=ON \
      -DENABLE_OV_JAX_FRONTEND=OFF \
      -DENABLE_OV_GGUF_FRONTEND=ON \
      -DENABLE_INTEL_NPU=ON \
      %dnl This does not turn OFF the compiler, but
      %dnl this flag turns OFF the compiler download during build
      -DENABLE_INTEL_NPU_COMPILER=OFF \
      -DENABLE_INTEL_NPU_INTERNAL=OFF \
      -DOPENVINO_EXTRA_MODULES="$(pwd)/thirdparty/npu_compiler" \
      %dnl This flag does not download the compiler, it only sets the commit hash from the sources above
      -DNPU_COMPILER_COMMIT_HASH=%{npu_compiler_commit} \
      -DENABLE_PLUGINS_XML=ON \
      -DENABLE_TEMPLATE=OFF \
      -DENABLE_PROXY=OFF \
      -DENABLE_PYTHON=ON \
      -DPython3_EXECUTABLE=%{python3} \
      -DENABLE_WHEEL=OFF \
      -DENABLE_JS=OFF \
      -DENABLE_SAMPLES=ON \
      -DENABLE_TESTS=OFF \
      -DENABLE_PROFILING_ITT=OFF \
      -DENABLE_PKGCONFIG_GEN=ON \
      -DENABLE_SYSTEM_TBB=ON \
      -DENABLE_SYSTEM_OPENCL=ON \
      -DENABLE_SYSTEM_PUGIXML=ON \
      -DENABLE_SYSTEM_SNAPPY=ON \
      -DENABLE_SYSTEM_PROTOBUF=ON \
      -DProtobuf_USE_STATIC_LIBS=OFF \
      -DENABLE_SYSTEM_FLATBUFFERS=ON \
      -DENABLE_SYSTEM_LEVEL_ZERO=ON \
      -DTHREADING=TBB
%cmake_build


%install
%cmake_install

# Remove unnecessary files that may be installed
rm -rf %{buildroot}%{_prefix}/install_dependencies \
       %{buildroot}%{_prefix}/setupvars.sh
rm -rf %{buildroot}%{_datadir}/licenses/*
rm -rf %{buildroot}%{_datadir}/doc

# Install Python components directly (CPACK_GENERATOR=RPM marks them EXCLUDE_FROM_ALL
# for the default cmake install, but explicit --component bypasses that)
cmake --install %{__cmake_builddir} --prefix %{buildroot}%{_prefix} \
      --component pyopenvino_python%{python3_version}
cmake --install %{__cmake_builddir} --prefix %{buildroot}%{_prefix} \
      --component ovc
cmake --install %{__cmake_builddir} --prefix %{buildroot}%{_prefix} \
      --component benchmark_app

# Generate dist-info metadata (dist_info does not trigger cmake sub-builds)
WHEEL_VERSION=%{version} \
    %{python3} setup.py dist_info -o %{buildroot}%{python3_sitearch}

# Remove openvino-telemetry (not packaged in Fedora)
rm -rf %{buildroot}%{python3_sitearch}/openvino_telemetry*
rm -vf %{buildroot}%{python3_sitearch}/requirements.txt
rm -vf %{buildroot}%{python3_sitearch}/%{name}/preprocess/torchvision/requirements.txt

rm -rf %{buildroot}%{_prefix}/cid %{buildroot}%{_prefix}/cip

for lib in compiler compiler_loader vm_runtime; do
    mv %{buildroot}%{_libdir}/lib%{name}_intel_npu_${lib}.so %{buildroot}%{_libdir}/%{name}-%{version}/
done
for lib in compiler compiler_loader; do
    ln -s %{name}-%{version}/lib%{name}_intel_npu_${lib}.so %{buildroot}%{_libdir}/lib%{name}_intel_npu_${lib}.so
done


%check
LD_LIBRARY_PATH=%{buildroot}%{_libdir} PYTHONPATH=%{buildroot}%{python3_sitearch} \
    %{python3} samples/python/hello_query_device/hello_query_device.py
LD_LIBRARY_PATH=%{buildroot}%{_libdir} PYTHONPATH=%{buildroot}%{python3_sitearch} \
    %{python3} samples/python/model_creation_sample/model_creation_sample.py \
    samples/python/model_creation_sample/lenet.bin CPU


%ldconfig_scriptlets
%ldconfig_scriptlets -n lib%{name}-ir-frontend
%ldconfig_scriptlets -n lib%{name}-onnx-frontend
%ldconfig_scriptlets -n lib%{name}-paddle-frontend
%ldconfig_scriptlets -n lib%{name}-pytorch-frontend
%ldconfig_scriptlets -n lib%{name}-tensorflow-frontend
%ldconfig_scriptlets -n lib%{name}-tensorflow-lite-frontend
%ldconfig_scriptlets -n lib%{name}-gguf-frontend


%files
%license LICENSE
%doc README.md
%{_libdir}/lib%{name}.so.%{version}
%{_libdir}/lib%{name}.so.%{so_ver}
%{_libdir}/lib%{name}_c.so.%{version}
%{_libdir}/lib%{name}_c.so.%{so_ver}
%dir %{_libdir}/%{name}-%{version}
%{_libdir}/%{name}-%{version}/plugins.xml

%files -n lib%{name}-devel
%{_includedir}/%{name}/
%{_libdir}/cmake/%{name}%{version}/
%{_libdir}/lib%{name}.so
%{_libdir}/lib%{name}_c.so
%{_libdir}/lib%{name}_*_frontend.so
%{_libdir}/pkgconfig/%{name}.pc

## Plugins

%files -n lib%{name}-auto-plugin
%{_libdir}/%{name}-%{version}/lib%{name}_auto_plugin.so

%files -n lib%{name}-auto-batch-plugin
%{_libdir}/%{name}-%{version}/lib%{name}_auto_batch_plugin.so

%files -n lib%{name}-hetero-plugin
%{_libdir}/%{name}-%{version}/lib%{name}_hetero_plugin.so

%files -n lib%{name}-intel-cpu-plugin
%{_libdir}/%{name}-%{version}/lib%{name}_intel_cpu_plugin.so

%files -n lib%{name}-intel-gpu-plugin
%license LICENSE.TernOCL
%{_libdir}/%{name}-%{version}/lib%{name}_intel_gpu_plugin.so
%{_libdir}/%{name}-%{version}/cache.json

%files -n lib%{name}-intel-npu-plugin
%license LICENSE.level-zero-npu-extensions
%{_libdir}/%{name}-%{version}/lib%{name}_intel_npu_plugin.so

%files -n intel-npu-compiler
%license LICENSE.npu_compiler LICENSE.npu-compiler-llvm LICENSE.npu-nn-cost-model LICENSE.npu_compiler_elf
%{_libdir}/%{name}-%{version}/lib%{name}_intel_npu_compiler.so
%{_libdir}/%{name}-%{version}/lib%{name}_intel_npu_compiler_loader.so
%{_libdir}/%{name}-%{version}/lib%{name}_intel_npu_vm_runtime.so
%{_libdir}/lib%{name}_intel_npu_compiler.so
%{_libdir}/lib%{name}_intel_npu_compiler_loader.so

## Frontends

%files -n lib%{name}-ir-frontend
%{_libdir}/lib%{name}_ir_frontend.so.*

%files -n lib%{name}-onnx-frontend
%{_libdir}/lib%{name}_onnx_frontend.so.*

%files -n lib%{name}-paddle-frontend
%{_libdir}/lib%{name}_paddle_frontend.so.*

%files -n lib%{name}-pytorch-frontend
%{_libdir}/lib%{name}_pytorch_frontend.so.*

%files -n lib%{name}-tensorflow-frontend
%{_libdir}/lib%{name}_tensorflow_frontend.so.*

%files -n lib%{name}-tensorflow-lite-frontend
%{_libdir}/lib%{name}_tensorflow_lite_frontend.so.*

%files -n lib%{name}-gguf-frontend
%{_libdir}/lib%{name}_gguf_frontend.so.*

## Samples

%files -n %{name}-samples
%{_datadir}/openvino/samples/

%files -n python3-%{name}
%{python3_sitearch}/%{name}
%{python3_sitearch}/%{name}-%{version}.dist-info


%changelog
* Tue Dec 22 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 2026.5.1-4.oculus1
- Rebuild of Fedora Rawhide's openvino 2026.5.1-4

## START: Generated by rpmautospec
* Thu Dec 10 2026 Artyom Anokhov <artyom.anokhov@intel.com> - 2026.5.1-4
- Fix rpmlint filter for sample build dependency

* Wed Dec 09 2026 aanokhov <artyom.anokhov@intel.com> - 2026.5.1-3
- Fix trailing newline in protobuf patch

* Wed Dec 09 2026 aanokhov <artyom.anokhov@intel.com> - 2026.5.1-2
- Upload source archives for OpenVINO 2026.5.1

* Wed Dec 09 2026 Artyom Anokhov <artyom.anokhov@intel.com> - 2026.5.1-1
- Initial commit OpenVINO 2026.5.1

* Wed Nov 18 2026 Pavel Androniychuk <pavel.androniychuk@intel.com> - 2026.4.1-1
- Update to 2026.4.1 and build the NPU compiler from source
- Build npu_compiler (37a2ec1) as an OpenVINO extra module
- Add intel-npu-plugin, intel-npu-compiler and gguf-frontend subpackages
- Use system flatbuffers and Level Zero; bundle the NPU LLVM fork
- Disable LTO via _lto_cflags
- Add xml flag and files to base
- Keep ownership of %%{_libdir}/%%{name}-%%{version} to base pkg

* Fri Oct 30 2026 Aaron Chan <aaron.chun.yew.chan@intel.com> - 2026.0.0-23
- remove level-zero sources
- update level-zero provided by distro
- remove and cleanup level-zero sources
- add oneapi-level-zero-devel build deps

* Thu Oct 29 2026 Aaron Chan <aaron.chun.yew.chan@intel.com> - 2026.0.0-22
- Add namespace to NPU devel & tools packages
- move NPU devel libs to %%{_includedir}/%%{name}
- move NPU tools to %%{_libexecdir}/%%{name}
- remove chrpaths which installs npu tools into custom paths
- add LICENSE file into intel-npu-compiler package

* Wed Oct 28 2026 Aaron Chan <aaron.chun.yew.chan@intel.com> - 2026.0.0-21
- Cleanup %%prep using git fetch operations
- remove git fetch ops for NPU compiler and its deps
- add patch to unblock npu compiler build error due to git-rev
- reorder patches in sequence

* Mon Oct 26 2026 Aaron Chan <aaron.chun.yew.chan@intel.com> - 2026.0.0-20
- Add NPU Compiler/Plugin patches

* Mon Oct 26 2026 Aaron Chan <aaron.chun.yew.chan@intel.com> - 2026.0.0-19
- Update sources for Compiler in Driver and NPU plugins

* Thu Oct 22 2026 Aaron Chan <aaron.chun.yew.chan@intel.com> - 2026.0.0-18
- Update OpenVINO NPU Compiler npu_ud_2026_12_rc1
- VPUXCompilerL0 7.6.0 Changelog: https://github.com/openvinotoolkit/npu_co
  mpiler/blob/npu_ud_2026_12_rc1/src/vpux_driver_compiler/CHANGES.txt

* Fri Sep 25 2026 Benjamin A. Beasley <code@musicinmybrain.net> - 2026.0.0-17
- Rebuilt for abseil-cpp 20260817.0

* Thu Sep 17 2026 Artem Anokhov <artyom.anokhov@intel.com> - 2026.0.0-16
- Remove upper NumPy version bound

* Thu Aug 27 2026 Ali Erdinc Koroglu <ali.koroglu@oss.qualcomm.com> - 2026.0.0-15
- FTBFS fix (rhbz#2505460)

* Sat Aug 01 2026 Diego Herrera <dherrera@redhat.com> - 2026.0.0-14
- Build with onnx-1.21.0 and protobuf6

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 2026.0.0-13
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Fri Jun 19 2026 Python Maint <python-maint@redhat.com> - 2026.0.0-12
- Rebuilt for Python 3.15

* Thu Jun 11 2026 Androniychuk, Pavel <pavel.androniychuk@intel.com> - 2026.0.0-11
- Spec file edits

* Thu Jun 11 2026 aanokhov <artyom.anokhov@intel.com> - 2026.0.0-9
- Added patch for newest pybind11

* Thu Jun 11 2026 aanokhov <artyom.anokhov@intel.com> - 2026.0.0-8
- Added condition for protobuf

* Mon Jun 08 2026 aanokhov <artyom.anokhov@intel.com> - 2026.0.0-7
- Added sources file

* Mon Jun 08 2026 aanokhov <artyom.anokhov@intel.com> - 2026.0.0-6
- Added pybind11-call_guard-compat.patch

* Fri Jun 05 2026 aanokhov <artyom.anokhov@intel.com> - 2026.0.0-5
- Add python3-openvino subpackage with Python bindings

* Mon May 11 2026 aanokhov <artyom.anokhov@intel.com> - 2026.0.0-4
- Renamed openvino-dev. Added small check. Removed set global debug_package
  to nil

* Thu Apr 23 2026 aanokhov <artyom.anokhov@intel.com> - 2026.0.0-3
- Use %%autochangelog instead of manual changelog entry

* Thu Apr 16 2026 aanokhov <artyom.anokhov@intel.com> - 2026.0.0-2
- Enabled samples.

* Thu Apr 09 2026 aanokhov <artyom.anokhov@intel.com> - 2026.0.0-1
- Initial commit for enabling 2026.0.0 with redesigning SPEC file to align
  it with our YUM architecture.

* Thu Jan 29 2026 Nicolas Chauvet <kwizart@gmail.com> - 2025.1.0-14
- Rebuilt for OpenCV 4.13

* Fri Jan 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 2025.1.0-13
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Thu Dec 11 2025 Nicolas Chauvet <kwizart@gmail.com> - 2025.1.0-12
- Rebuilt for OpenCV-4.12

* Fri Nov 14 2025 Adam Jackson <ajax@redhat.com> - 2025.1.0-11
- Use pkgconfig(OpenCL)

* Fri Sep 19 2025 Python Maint <python-maint@redhat.com> - 2025.1.0-10
- Rebuilt for Python 3.14.0rc3 bytecode

* Thu Aug 21 2025 Jerry James <loganjerry@gmail.com> - 2025.1.0-9
- Rebuild for tbb 2022.2.0

* Sun Aug 17 2025 Ali Erdinc Koroglu <aekoroglu@linux.intel.com> - 2025.1.0-8
- enable intel-npu-compiler

* Fri Aug 15 2025 Python Maint <python-maint@redhat.com> - 2025.1.0-7
- Rebuilt for Python 3.14.0rc2 bytecode

* Sun Jul 27 2025 Alexander F. Lent <lx@xanderlent.com> - 2025.1.0-6
- Remove upper version bound on numpy (fixes RHBZ#2374828)

* Thu Jul 24 2025 Fedora Release Engineering <releng@fedoraproject.org> - 2025.1.0-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Tue Jun 17 2025 Python Maint <python-maint@redhat.com> - 2025.1.0-4
- Rebuilt for Python 3.14

* Sat Apr 26 2025 Ali Erdinc Koroglu <aekoroglu@linux.intel.com> - 2025.1.0-3
- disable JAX/Flax support

* Fri Apr 25 2025 Ali Erdinc Koroglu <aekoroglu@linux.intel.com> - 2025.1.0-2
- enable all frontend plugins

* Fri Apr 25 2025 Ali Erdinc Koroglu <aekoroglu@linux.intel.com> - 2025.1.0-1
- Update to 2025.1.0 (RHBZ#2358787)

* Wed Mar 26 2025 Ali Erdinc Koroglu <aekoroglu@linux.intel.com> - 2025.0.0-4
- disable experimental JAX/Flax support (RHBZ#2350885)

* Mon Mar 17 2025 Ali Erdinc Koroglu <aekoroglu@linux.intel.com> - 2025.0.0-3
- enable intel_gpu plugin

* Mon Mar 10 2025 Ali Erdinc Koroglu <aekoroglu@linux.intel.com> - 2025.0.0-2
- Enable intel_npu protopipe and single-image-test tools (req. OpenCV
  G-API)

* Fri Mar 07 2025 Ali Erdinc Koroglu <aekoroglu@linux.intel.com> - 2025.0.0-1
- Update to 2025.0.0

* Mon Mar 03 2025 Ali Erdinc Koroglu <aekoroglu@linux.intel.com> - 2024.6.0-3
- yet another source fix :(

* Mon Mar 03 2025 Ali Erdinc Koroglu <aekoroglu@linux.intel.com> - 2024.6.0-2
- missing tarball fix

* Mon Mar 03 2025 Ali Erdinc Koroglu <aekoroglu@linux.intel.com> - 2024.6.0-1
- Update to 2024.6.0

* Mon Mar 03 2025 Alexander F. Lent <lx@xanderlent.com> - 2024.5.0-9
- Fix build against CMake 4.0.0 and later in rawhide

* Mon Mar 03 2025 Alexander F. Lent <lx@xanderlent.com> - 2024.5.0-8
- Enable ONNX Frontend

* Fri Feb 14 2025 Adam Jackson <ajax@fedoraproject.org> - 2024.5.0-7
- Don't BuildRequires: ShellCheck

* Thu Jan 30 2025 Ali Erdinc Koroglu <aekoroglu@linux.intel.com> - 2024.5.0-6
- source file typo fix

* Thu Jan 30 2025 Ali Erdinc Koroglu <aekoroglu@linux.intel.com> - 2024.5.0-5
- intel_npu plugin enabled

* Tue Jan 28 2025 Tom Rix <Tom.Rix@amd.com> - 2024.5.0-4
- gcc 15 cstdint include

* Fri Jan 17 2025 Fedora Release Engineering <releng@fedoraproject.org> - 2024.5.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Thu Dec 19 2024 Orion Poplawski <orion@nwra.com> - 2024.5.0-2
- Apply upstream patch for numpy 2.2 support

* Thu Nov 28 2024 Ali Erdinc Koroglu <aekoroglu@linux.intel.com> - 2024.5.0-1
- 1st release
## END: Generated by rpmautospec

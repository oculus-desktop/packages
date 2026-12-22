# OpenVINO GenAI (Whisper speech recognition on the Intel NPU for Myna). Fedora does not ship it. It is followed from upstream
# releases (scripts/follow-upstream-release.sh), together with the openvino_tokenizers submodule the release pins.
# The three lines below are kept by that script.
%global tag 2026.5.1.0
%global commit bda821b6f4fb26872878624fcf503cf1d0e1317e
# git submodule thirdparty/openvino_tokenizers
# submodule-path: tokenizers thirdparty/openvino_tokenizers
%global tokenizers_commit 56bb86d9e53c371502a2ac4c1836f642cdce83fa

# Header-only or static dependencies the build would otherwise download; their sources are listed as Source2-5
%global sentencepiece_version 0.2.1
%global pcre2_version 10.48
%global minja_rev 3e4c61c616eda133cfb1e440fc7a14bf1729bbee
%global safetensors_rev 974a85d7dfd6e010558353226638bb26d6b9d756

Name:           openvino-genai
Version:        2026.5.1.0
Release:        1.oculus1%{?dist}
Summary:        OpenVINO GenAI pipelines and tokenizers
License:        Apache-2.0 AND MIT AND BSD-3-Clause AND BSD-2-Clause
URL:            https://github.com/openvinotoolkit/openvino.genai
Source0:        %{url}/archive/%{commit}/openvino.genai-%{commit}.tar.gz
Source1:        https://github.com/openvinotoolkit/openvino_tokenizers/archive/%{tokenizers_commit}/openvino_tokenizers-%{tokenizers_commit}.tar.gz
Source2:        https://github.com/google/sentencepiece/releases/download/v%{sentencepiece_version}/sentencepiece-%{sentencepiece_version}.tar.gz
Source3:        https://github.com/PCRE2Project/pcre2/releases/download/pcre2-%{pcre2_version}/pcre2-%{pcre2_version}.tar.gz
Source4:        https://github.com/google/minja/archive/%{minja_rev}/minja-%{minja_rev}.tar.gz
Source5:        https://github.com/hsnyder/safetensors.h/archive/%{safetensors_rev}/safetensors.h-%{safetensors_rev}.tar.gz
# nlohmann_json and pybind11 come from Fedora
Patch:          oculus-openvino-genai-system-libs.patch

# openvino 2026.5 is Rawhide's (oculus-openvino follows it)
BuildRequires:  cmake >= 3.26
BuildRequires:  gcc-c++
BuildRequires:  ninja-build
BuildRequires:  libopenvino-devel = 2026.5.1
BuildRequires:  python3-devel
BuildRequires:  pybind11-devel >= 3
BuildRequires:  json-devel
BuildRequires:  tbb-devel

Requires:       libopenvino-intel-cpu-plugin = 2026.5.1
Requires:       openvino-tokenizers%{?_isa} = %{version}-%{release}

Provides:       bundled(sentencepiece) = %{sentencepiece_version}
Provides:       bundled(pcre2) = %{pcre2_version}
Provides:       bundled(minja)
Provides:       bundled(safetensors.h)

%description
Pipelines for generative AI models on OpenVINO, including Whisper speech recognition, and the OpenVINO tokenizers
extension they load.

%package -n openvino-tokenizers
Summary:        OpenVINO tokenizers extension

%description -n openvino-tokenizers
The extension that runs tokenizers as OpenVINO models. OpenVINO GenAI loads it from the directory it is installed in.

%package -n python3-openvino-genai
Summary:        Python bindings for OpenVINO GenAI
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       python3-openvino = 2026.5.1

%description -n python3-openvino-genai
Python bindings for OpenVINO GenAI (openvino_genai).

%prep
%autosetup -p1 -n openvino.genai-%{commit}
# The submodule's sources are not in GitHub's archive
tar -xzf %{SOURCE1} --strip-components=1 -C thirdparty/openvino_tokenizers
mkdir -p %{_vpath_builddir}/deps
for src in %{SOURCE2}:sentencepiece %{SOURCE3}:pcre2 %{SOURCE4}:minja %{SOURCE5}:safetensors.h; do
    mkdir -p %{_vpath_builddir}/deps/${src##*:}
    tar -xzf ${src%%:*} --strip-components=1 -C %{_vpath_builddir}/deps/${src##*:}
done

%build
%cmake -G Ninja \
    -DCMAKE_BUILD_TYPE=Release \
    -DENABLE_SAMPLES=OFF -DENABLE_TESTS=OFF -DENABLE_TOOLS=OFF \
    -DENABLE_GGUF=OFF -DENABLE_XGRAMMAR=OFF -DENABLE_JS=OFF \
    -DENABLE_PYTHON=ON \
    -DFETCHCONTENT_FULLY_DISCONNECTED=ON \
    -DFETCHCONTENT_SOURCE_DIR_SENTENCEPIECE=$PWD/%{_vpath_builddir}/deps/sentencepiece \
    -DFETCHCONTENT_SOURCE_DIR_PCRE2=$PWD/%{_vpath_builddir}/deps/pcre2 \
    -DFETCHCONTENT_SOURCE_DIR_MINJA=$PWD/%{_vpath_builddir}/deps/minja \
    -DFETCHCONTENT_SOURCE_DIR_SAFETENSORS.H=$PWD/%{_vpath_builddir}/deps/safetensors.h
%cmake_build

%install
%cmake_install
# The upstream layout is runtime/lib/intel64 and python/; Fedora's is %%{_libdir} and site-packages
install -d %{buildroot}%{_libdir} %{buildroot}%{python3_sitearch}
mv %{buildroot}%{_prefix}/runtime/lib/*/lib*.so* %{buildroot}%{_libdir}/
mv %{buildroot}%{_prefix}/python/openvino_genai %{buildroot}%{python3_sitearch}/
rm -rf %{buildroot}%{_prefix}/runtime %{buildroot}%{_prefix}/python %{buildroot}%{_prefix}/docs
# No development package: the unversioned links, and the samples, are not shipped
rm -rf %{buildroot}%{_prefix}/samples
rm -f %{buildroot}%{_libdir}/libopenvino_genai.so %{buildroot}%{_libdir}/libopenvino_genai_c.so

%files
%license LICENSE third-party-programs.txt
%{_libdir}/libopenvino_genai.so.*
%{_libdir}/libopenvino_genai_c.so.*

%files -n openvino-tokenizers
%license thirdparty/openvino_tokenizers/LICENSE
%{_libdir}/libopenvino_tokenizers.so

%files -n python3-openvino-genai
%{python3_sitearch}/openvino_genai/

%changelog
* Mon Dec 21 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 2026.5.1.0-1.oculus1
- Initial package: needed for the Intel NPU engine of Myna's server

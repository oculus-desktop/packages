%if 0%{?rhel}
# Zig depends on a C compiler (gcc) during bootstraping
# older versions of gcc fail to compile the transpiled source so we limit it to x86_64
%global         zig_arches x86_64
%else
# https://ziglang.org/download/VERSION/release-notes.html#Support-Table
%global         zig_arches x86_64 aarch64 riscv64 %{mips64}
%endif
# Signing key from https://ziglang.org/download/
%global         public_key RWSGOq2NVecA2UPNdBUZykf1CCb147pkmdtYxgb3Ti+JO/wCYvhbAb/U

# note here at which Fedora or EL release we need to use compat LLVM packages
%if 0%{?fedora} >= 44 || 0%{?rhel} >= 11
%global         llvm_compat 22
%endif

%global         llvm_version 22.1.8

%bcond bootstrap 0
%bcond docs      %{without bootstrap}
%bcond macro     %{without bootstrap}
%bcond test      1

# GCC < 16.0 miscompiles on RISC-V 
%ifarch riscv64
%if 0%{?fedora} < 44
%bcond toolchain_clang 1
%endif
%endif

%if %{with toolchain_clang}
%global toolchain clang
%endif

%global zig_cache_dir %{_builddir}/zig-%{version}/%{_vpath_builddir}/zig-cache

%global zig_build_options %{shrink: \
    --verbose \
    --release=fast \
    --summary all \
    \
    -Dtarget=native \
    -Dcpu=baseline \
    --build-id=sha1 \
    \
    --cache-dir "%{zig_cache_dir}" \
    \
    -Dversion-string="%{version}" \
    -Dstatic-llvm=false \
    -Denable-llvm=true \
    -Dno-langref=true \
    -Dstd-docs=false \
    -Dpie \
    -Dconfig_h="%{_builddir}/zig-%{version}/%{__cmake_builddir}/config.h" \
}
%global zig_install_options %zig_build_options %{shrink: \
    --prefix "%{_prefix}" \
}

# Oculus rebuild of Fedora's zig at 0.17.0: libghostty-vt requires Zig >= 0.17 and Fedora 45 ships 0.16.
# Drop this package (and its Provides/Obsoletes) once Fedora ships Zig >= 0.17.
Name:           oculus-zig
Version:        0.17.0
Release:        1.oculus1%{?dist}
Summary:        Programming language for maintaining robust, optimal, and reusable software
# The minisign file references a specific archive name so we store for ease of use
%global         archive_name zig-%{version}.tar.xz

License:        MIT AND NCSA AND LGPL-2.1-or-later AND LGPL-2.1-or-later WITH GCC-exception-2.0 AND GPL-2.0-or-later AND GPL-2.0-or-later WITH GCC-exception-2.0 AND BSD-3-Clause AND Inner-Net-2.0 AND ISC AND LicenseRef-Fedora-Public-Domain AND GFDL-1.1-or-later AND ZPL-2.1
URL:            https://ziglang.org
Source0:        %{url}/download/%{version}/%{archive_name}
Source1:        %{url}/download/%{version}/%{archive_name}.minisig
Source2:        macros.zig
# Remove native lib directories from rpath
# this is unlikely to be upstreamed in its current state because upstream
# wants to work around the shortcomings of NixOS
# Rebased onto 0.17.0 (hunk moved; same change as Fedora's patch)
Patch0:         0001-remove-native-lib-directories-from-rpath.patch
# LLVM on RHEL/EPEL only provides fewer targets so we patch the required targets down
# Targets come from https://src.fedoraproject.org/rpms/llvm/blob/rawhide/f/llvm.spec
Patch1:         0002-Remove-unsupported-LLVM-targets-for-EPEL.patch

%if %{without toolchain_clang}
BuildRequires:  gcc
BuildRequires:  gcc-c++
%else
BuildRequires:  clang
%endif
BuildRequires:  cmake
BuildRequires:  llvm%{?llvm_compat}-devel
BuildRequires:  clang%{?llvm_compat}-devel
BuildRequires:  lld%{?llvm_compat}-devel
BuildRequires:  zlib-devel
BuildRequires:  libxml2-devel
# for man page generation
BuildRequires:  help2man
# for signature verification
BuildRequires:  minisign


%if %{with test}
# for testing
BuildRequires:  elfutils-libelf-devel
BuildRequires:  libstdc++-static
%endif

Requires:       %{name}-libs = %{version}-%{release}
Provides:       zig = %{version}-%{release}
Obsoletes:      zig < %{version}-%{release}

# These packages are bundled as source

# Apache-2.0 WITH LLVM-exception OR NCSA OR MIT
Provides: bundled(compiler-rt) = %{llvm_version}
# LGPL-2.1-or-later AND SunPro AND LGPL-2.1-or-later WITH GCC-exception-2.0 AND BSD-3-Clause AND GPL-2.0-or-later AND LGPL-2.1-or-later WITH GNU-compiler-exception AND GPL-2.0-only AND ISC AND LicenseRef-Fedora-Public-Domain AND HPND AND CMU-Mach AND LGPL-2.0-or-later AND Unicode-3.0 AND GFDL-1.1-or-later AND GPL-1.0-or-later AND FSFUL AND MIT AND Inner-Net-2.0 AND X11 AND GPL-2.0-or-later WITH GCC-exception-2.0 AND GFDL-1.3-only AND GFDL-1.1-only
Provides: bundled(glibc) = 2.44
# Apache-2.0 WITH LLVM-exception OR MIT OR NCSA
Provides: bundled(libcxx) = %{llvm_version}
# Apache-2.0 WITH LLVM-exception OR MIT OR NCSA
Provides: bundled(libcxxabi) = %{llvm_version}
# NCSA
Provides: bundled(libunwind) = %{llvm_version}
# BSD, LGPG, ZPL
Provides: bundled(mingw) = 31bd54ab7d5fe03c67ed2bb1a57e531b9c7f8cc4
# MIT
Provides: bundled(musl) = 1.2.5
# Apache-2.0 WITH LLVM-exception AND Apache-2.0 AND MIT AND BSD-2-Clause
Provides: bundled(wasi-libc) = c89896107d7b57aef69dcadede47409ee4f702ee

ExclusiveArch: %{zig_arches}

%description
Zig is an open-source programming language designed for robustness, optimality,
and clarity. This package provides the zig compiler and the associated runtime.

# The Zig stdlib only contains uncompiled code
%package libs
Summary:        Zig Standard Library
BuildArch:      noarch
Provides:       zig-libs = %{version}-%{release}
Obsoletes:      zig-libs < %{version}-%{release}

%description libs
Zig Standard Library

%if %{with docs}
%package doc
Summary:        Documentation for Zig
BuildArch:      noarch
Requires:       %{name} = %{version}-%{release}
Provides:       zig-doc = %{version}-%{release}
Obsoletes:      zig-doc < %{version}-%{release}

%description doc
Documentation for Zig. For more information, visit %{url}
%endif

%if %{with macro}
%package        rpm-macros
Summary:        Common RPM macros for Zig
Requires:       rpm
BuildArch:      noarch
Provides:       zig-rpm-macros = %{version}-%{release}
Obsoletes:      zig-rpm-macros < %{version}-%{release}

%description    rpm-macros
This package contains common RPM macros for Zig.
%endif

%prep
/usr/bin/minisign -V -m %{SOURCE0} -x %{SOURCE1} -P %{public_key} -Q | grep -F "file:%{archive_name}"

%autosetup -N -n zig-%{version}
%patch 0 -p1
%if 0%{?rhel}
%patch 1 -p1
%endif

# Zig 0.17 cannot be built by Fedora's zig 0.16, so bootstrap from the bundled stage1/zig1.wasm (cmake stage3),
# then use that stage3 compiler for the packaged build, docs and man page.

%build

# Fedora supports using ccache systemwide
# Zig generates a large C file for bootstrapping which does not
# behave well with ccache so we explicitly disable it.
export CCACHE_DISABLE=1

# zig doesn't know how to dynamically link llvm on its own so we need cmake to generate a header ahead of time
# if we provide the header we need to also build zigcpp

# The wasm2c-generated zig2.c is millions of lines; compiling it with the distro flags (-O2, -g, LTO,
# annobin) needs far more memory than a 16 GB CI runner has (cc1 gets OOM-killed). It is only the
# bootstrap compiler, so build it with light flags.
export CFLAGS="-O1 -pipe -fPIE -Wno-unused"
export CXXFLAGS="-O1 -pipe -fPIE -Wno-unused"

# C_FLAGS: wasm2c output generates a lot of noise with -Wunused.
# EXTRA_BUILD_ARGS: explicitly specify a build-id
%cmake \
    -DCMAKE_BUILD_TYPE:STRING=RelWithDebInfo \
    -DCMAKE_C_FLAGS_RELWITHDEBINFO:STRING="-DNDEBUG -Wno-unused" \
    -DCMAKE_CXX_FLAGS_RELWITHDEBINFO:STRING="-DNDEBUG -Wno-unused" \
    \
    -DZIG_EXTRA_BUILD_ARGS:STRING="--verbose;--build-id=sha1" \
    -DZIG_SHARED_LLVM:BOOL=true \
    -DZIG_PIE:BOOL=true \
    \
    -DZIG_TARGET_MCPU:STRING=baseline \
    -DZIG_TARGET_TRIPLE:STRING=native \
    \
    -DZIG_VERSION:STRING="%{version}"

%if %{with bootstrap}
%cmake_build --target stage3
%else
%cmake_build --target stage3
%global stage3_zig %{_builddir}/zig-%{version}/%{__cmake_builddir}/stage3/bin/zig
# Zig 0.17 `zig build` takes the lib and global cache dirs from the environment, not flags
export ZIG_LIB_DIR=%{_builddir}/zig-%{version}/lib
export ZIG_GLOBAL_CACHE_DIR=%{zig_cache_dir}
%{stage3_zig} build %{zig_build_options}

# Zig has no official manpage
# https://github.com/ziglang/zig/issues/715
help2man --no-discard-stderr --no-info "./zig-out/bin/zig" --version-option=version --output=zig.1
%endif


%if %{with docs}
# Use the newly made stage 3 compiler to generate docs 
%{stage3_zig} build docs %{zig_build_options}
%endif

%install
%if %{with bootstrap}
%cmake_install
%else
export ZIG_LIB_DIR=%{_builddir}/zig-%{version}/lib
export ZIG_GLOBAL_CACHE_DIR=%{zig_cache_dir}
DESTDIR="%{buildroot}" %{stage3_zig} build install %{zig_install_options}

install -D -pv -m 0644 -t %{buildroot}%{_mandir}/man1/ zig.1
%endif


%if %{with macro}
install -D -pv -m 0644 %{SOURCE2} %{buildroot}%{_rpmmacrodir}/macros.zig
%endif

%if %{with test}
%check
# Run reduced set of tests, based on the Zig CI
"%{buildroot}%{_bindir}/zig" test test/behavior.zig -Itest
%endif

%files
%license LICENSE
%{_bindir}/zig
%if %{without bootstrap}
%{_mandir}/man1/zig.1.*
%endif

%files libs
%{_prefix}/lib/zig

%if %{with docs}
%files doc
%doc README.md
%doc zig-out/doc/langref.html
%doc zig-out/doc/std
%endif

%if %{with macro}
%files rpm-macros
%{_rpmmacrodir}/macros.zig
%endif

%changelog
* Sun Dec 06 2026 Oculus Desktop <oculus-desktop@users.noreply.github.com> - 0.17.0-1.oculus1
- Rebuild of Fedora zig at 0.17.0 (needed by libghostty-vt); LLVM 22 compat
- Renamed oculus-zig; Provides/Obsoletes zig, zig-libs, zig-doc, zig-rpm-macros
- Rebase rpath patch onto 0.17.0

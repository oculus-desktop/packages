# libghostty-vt: Ghostty's terminal emulation core as a C library (no rendering, PTY or windowing).
# Packaged from the upstream release tarballs. It needs Zig 0.17, which Fedora 45 does not ship, so
# the build uses oculus-zig (Provides: zig). Drop the Zig dependency note once Fedora has Zig >= 0.17.
# libghostty-vt.a has Zig-built members with path-style names (.zig-cache/o/.../x.o) that binutils strip
# cannot extract, so skip the LTO-strip step for static archives (they contain no LTO objects anyway).
%global __brp_strip_lto %{nil}
Name:           libghostty-vt
Version:        1.0.2
Release:        1.oculus1%{?dist}
Summary:        Ghostty terminal emulation core library

License:        MIT
URL:            https://ghostty.org
Source0:        https://release.files.ghostty.org/libghostty-vt/%{version}/libghostty-vt-%{version}.tar.gz
Source1:        https://release.files.ghostty.org/libghostty-vt/%{version}/libghostty-vt-%{version}-deps.tar.gz

# Zig 0.17.x is required (minimum_zig_version in build.zig.zon); 0.16 and 0.18 do not work.
BuildRequires:  (zig >= 0.17 with zig < 0.18)
BuildRequires:  gcc
BuildRequires:  gcc-c++

# Vendored via the deps tarball (see deps/libghostty-vt.txt in the source)
Provides:       bundled(simdutf)
Provides:       bundled(highway)
Provides:       bundled(uucode)

%description
libghostty-vt is a zero-dependency C library that parses terminal escape
sequences and tracks terminal state (screen, scrollback, cursor, modes). It
does not render, spawn processes or manage windows. It is the engine that
powers the Ghostty terminal emulator.

%package devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
Headers, pkg-config and CMake files, and the static library for developing
against libghostty-vt.

%prep
echo "c56156dbea82fdf71f13bf0d704cdf4393b6a04208d7f9691e0d7f60c7f9ca4d  %{SOURCE1}" | sha256sum -c -
echo "1dcafa8a3357f3a6bbf4f2696e61de611400c5469518716793dfffd35f008b3e  %{SOURCE0}" | sha256sum -c -
%setup -q -n libghostty-vt-%{version} -a 1

%build
# A fresh, empty cache is mandatory: a populated one can crash Zig 0.17 ("reached unreachable code").
export ZIG_GLOBAL_CACHE_DIR=%{_builddir}/zig-cache
rm -rf "$ZIG_GLOBAL_CACHE_DIR"
zig build \
  --system libghostty-vt-%{version}-deps \
  --prefix %{_prefix} --prefix-lib-dir %{_lib} \
  --build-id=sha1 \
  -Doptimize=ReleaseFast \
  -Dcpu=baseline \
  --summary all

%install
export ZIG_GLOBAL_CACHE_DIR=%{_builddir}/zig-cache
DESTDIR=%{buildroot} zig build install \
  --system libghostty-vt-%{version}-deps \
  --prefix %{_prefix} --prefix-lib-dir %{_lib} \
  --build-id=sha1 \
  -Doptimize=ReleaseFast \
  -Dcpu=baseline

%files
%license LICENSE
%{_libdir}/libghostty-vt.so.1
%{_libdir}/libghostty-vt.so.%{version}

%files devel
%{_includedir}/ghostty/
%{_libdir}/libghostty-vt.so
%{_libdir}/libghostty-vt.a
%{_libdir}/pkgconfig/libghostty-vt.pc
%{_libdir}/pkgconfig/libghostty-vt-static.pc
%{_libdir}/cmake/ghostty-vt/

%changelog
* Sun Dec 06 2026 Oculus Desktop <oculus-desktop@users.noreply.github.com> - 1.0.2-1.oculus1
- Initial package (libghostty-vt 1.0.2), built with oculus-zig 0.17

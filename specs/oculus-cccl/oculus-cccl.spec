%global real_name cccl

%global debug_package %{nil}
%global major_package_version 13-1

Name:           %(echo %real_name | tr '_' '-')
Epoch:          1
Version:        13.3.5.0.6
Release:        3%{?dist}
Summary:        CXX Core Compute Libraries
License:        Apache-2.0 AND Apache-2.0 WITH LLVM-exception AND (NCSA OR MIT) AND BSL-1.0 AND BSD-2-Clause AND BSD-3-Clause
URL:            https://developer.nvidia.com/cuda-toolkit
ExclusiveArch:  x86_64 aarch64

Source0:        https://developer.download.nvidia.com/compute/cuda/redist/%{real_name}/linux-x86_64/%{real_name}-linux-x86_64-%{version}-archive.tar.xz
Source1:        https://developer.download.nvidia.com/compute/cuda/redist/%{real_name}/linux-sbsa/%{real_name}-linux-sbsa-%{version}-archive.tar.xz

Requires:       cmake-filesystem
Conflicts:      %{name}-%{major_package_version} < %{?epoch:%{epoch}:}%{version}

Obsoletes:      cuda-cccl-devel < %{?epoch:%{epoch}:}%{version}-%{release}
Provides:       cuda-cccl-devel = %{?epoch:%{epoch}:}%{version}-%{release}

%description
CXX Core Compute Libraries.

%package devel
Summary:        CXX Core Compute Libraries development files

%description devel
CXX Core Compute Libraries development files.

%prep
%ifarch x86_64
%setup -q -n %{real_name}-linux-x86_64-%{version}-archive
%endif

%ifarch aarch64
%setup -q -T -b 1 -n %{real_name}-linux-sbsa-%{version}-archive
%endif

%install
mkdir -p %{buildroot}%{_includedir}
mkdir -p %{buildroot}%{_libdir}/cmake

cp -fr include/* %{buildroot}%{_includedir}/

cp -fr lib/cmake/* %{buildroot}%{_libdir}/cmake
rm -f %{buildroot}%{_libdir}/cmake/thrust/README.md

%files devel
%license LICENSE
%doc lib/cmake/thrust/README.md
%{_includedir}/*
%{_libdir}/cmake/*

%changelog
* Fri Dec 11 2026 Simone Caronni <negativo17@gmail.com> - 1:13.3.5.0.6-3
- Add Obsolete/Provides for cuda-cccl-devel (#3).

* Sat Nov 28 2026 Simone Caronni <negativo17@gmail.com> - 1:13.3.5.0.6-2
- Fix license.

* Sat Nov 28 2026 Simone Caronni <negativo17@gmail.com> - 1:13.3.5.0.6-1
- Update to 13.3.5.0.6.

* Tue Sep 29 2026 Simone Caronni <negativo17@gmail.com> - 1:13.3.4.2.1-1
- Update to 13.3.4.2.1.

* Fri Aug 07 2026 Simone Caronni <negativo17@gmail.com> - 1:13.3.3.4.1-1
- Update to 13.3.3.4.1.

* Thu Mar 19 2026 Simone Caronni <negativo17@gmail.com> - 1:13.2.27-1
- Update to 13.2.27.

* Mon Feb 02 2026 Simone Caronni <negativo17@gmail.com> - 1:13.1.115-1
- Update to 13.1.115.

* Fri Oct 31 2025 Simone Caronni <negativo17@gmail.com> - 1:13.0.85-3
- Restore headers location.

* Fri Oct 31 2025 Simone Caronni <negativo17@gmail.com> - 1:13.0.85-2
- Adjust build for nested include directory.

* Sun Oct 26 2025 Simone Caronni <negativo17@gmail.com> - 1:13.0.85-1
- Update to 13.0.85.

* Mon Aug 25 2025 Simone Caronni <negativo17@gmail.com> - 1:13.0.50-1
- Update to 13.0.50.

* Fri Feb 07 2025 Simone Caronni <negativo17@gmail.com> - 1:12.8.55-1
- Update to 12.8.55.

* Fri Dec 13 2024 Simone Caronni <negativo17@gmail.com> - 1:12.6.77-1
- Update to 12.6.77.

* Thu Sep 19 2024 Simone Caronni <negativo17@gmail.com> - 1:12.6.37-1
- Update to 12.6.37.

* Thu Jul 11 2024 Simone Caronni <negativo17@gmail.com> - 1:12.5.39-1
- Update to 12.5.39.

* Tue Mar 12 2024 Simone Caronni <negativo17@gmail.com> - 1:12.4.99-1
- Update to 12.4.99.
- Drop ppc64le.

* Mon Jan 22 2024 Simone Caronni <negativo17@gmail.com> - 1:12.3.101-2
- Move /usr/include/thrust to /usr/include/cuda/thrust to avoid conflict with
  rocthrust-devel (#2).

* Tue Nov 28 2023 Simone Caronni <negativo17@gmail.com> - 1:12.3.101-1
- Update to 12.3.101.

* Thu Sep 28 2023 Simone Caronni <negativo17@gmail.com> - 1:12.2.140-1
- Update to 12.2.140.

* Tue Jul 11 2023 Simone Caronni <negativo17@gmail.com> - 1:12.2.53-1
- Update to 12.2.53.

* Thu Jun 08 2023 Simone Caronni <negativo17@gmail.com> - 1:12.1.109-1
- Update to 12.1.109.

* Tue Apr 11 2023 Simone Caronni <negativo17@gmail.com> - 1:12.1.55-1
- Update to 12.1.55.

* Sat Feb 25 2023 Simone Caronni <negativo17@gmail.com> - 1:12.0.140-1
- Update to 12.0.140.

* Tue Dec 13 2022 Simone Caronni <negativo17@gmail.com> - 1:12.0.90-1
- Update to 12.0.90.

* Fri Nov 11 2022 Simone Caronni <negativo17@gmail.com> - 1:11.8.89-1
- Update to 11.8.89.
- Use aarch64 archive in place of sbsa.

* Sun Sep 04 2022 Simone Caronni <negativo17@gmail.com> - 1:11.7.91-1
- Update to 11.7.91.

* Thu Jun 23 2022 Simone Caronni <negativo17@gmail.com> - 1:11.7.58-1
- Update to 11.7.58.

* Tue Jan 25 2022 Simone Caronni <negativo17@gmail.com> - 11.6.55-1
- First build with the new tarball components.


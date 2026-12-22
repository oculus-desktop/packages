%global real_name cuda_nvcc

%global debug_package %{nil}
%global __strip /bin/true
%global _missing_build_ids_terminate_build 0
%global _build_id_links none
%global major_package_version 13-1

Name:           %(echo %real_name | tr '_' '-')
Epoch:          1
Version:        13.5.79
Release:        1%{?dist}
Summary:        CUDA Compiler (NVCC)
License:        CUDA Toolkit
URL:            https://developer.nvidia.com/cuda-toolkit
ExclusiveArch:  x86_64 aarch64

Source0:        https://developer.download.nvidia.com/compute/cuda/redist/%{real_name}/linux-x86_64/%{real_name}-linux-x86_64-%{version}-archive.tar.xz
Source1:        https://developer.download.nvidia.com/compute/cuda/redist/%{real_name}/linux-sbsa/%{real_name}-linux-sbsa-%{version}-archive.tar.xz
Source3:        nvcc.profile

Conflicts:      %{name}-%{major_package_version} < %{?epoch:%{epoch}:}%{version}-%{release}

# CUDA 13.0 does not support GCC 16+:
%if 0%{?fedora} >= 46
Requires:       cuda-gcc
%else
# But it supports GCC 14, so obsolete the wrapper in case of an upgrade:
Obsoletes:      cuda-gcc
Provides:       cuda-gcc
%endif

Requires:       cuda-crt
Requires:       cuda-cudart-devel
Requires:       libnvptxcompiler-devel
Requires:       libnvvm-devel

%description
The compilation trajectory involves several splitting, compilation,
preprocessing, and merging steps for each CUDA source file. It is the purpose of
nvcc, the CUDA compiler driver, to hide the intricate details of CUDA
compilation from developers. It accepts a range of conventional compiler
options, such as for defining macros and include/library paths, and for steering
the compilation process. All non-CUDA compilation steps are forwarded to a C++
host compiler that is supported by nvcc, and nvcc translates its options to
appropriate host compiler command line options.

%prep
%ifarch x86_64
%setup -q -n %{real_name}-linux-x86_64-%{version}-archive
%endif

%ifarch aarch64
%setup -q -T -b 1 -n %{real_name}-linux-sbsa-%{version}-archive
%endif

%install
mkdir -p %{buildroot}%{_bindir}
mkdir -p %{buildroot}%{_includedir}

cp -fr bin/* %{buildroot}%{_bindir}/
cp -fr include/* %{buildroot}%{_includedir}/

cp -f %{SOURCE3} %{buildroot}%{_bindir}/

# Set proper variables
sed -i \
    -e 's|PREFIX|%{_prefix}|g' \
    -e 's|BINDIR|%{_bindir}|g' \
    -e 's|LIBDIR|%{_libdir}|g' \
    -e 's|INCLUDE_DIR|%{_includedir}|g' \
    %{buildroot}/%{_bindir}/nvcc.profile

%files
%license LICENSE
%{_bindir}/__nvcc_device_query
%{_bindir}/bin2c
%dir %{_bindir}/crt/
%{_bindir}/crt/link.stub
%{_bindir}/crt/prelink.stub
%{_bindir}/cudafe++
%{_bindir}/fatbinary
%{_bindir}/nvcc
%{_bindir}/nvcc.profile
%{_bindir}/nvlink
%{_bindir}/ptxas
%{_includedir}/fatbinary_section.h

%changelog
* Fri Dec 11 2026 Simone Caronni <negativo17@gmail.com> - 1:13.5.79-1
- Update to 13.5.79.

* Sat Nov 28 2026 Simone Caronni <negativo17@gmail.com> - 1:13.5.37-1
- Update to 13.5.37.
- Drop cuda-gcc for Fedora >= 47.

* Tue Sep 29 2026 Simone Caronni <negativo17@gmail.com> - 1:13.4.59-1
- Update to 13.4.59.

* Wed Jul 22 2026 Simone Caronni <negativo17@gmail.com> - 1:13.3.73-1
- Update to 13.3.73.

* Thu Mar 19 2026 Simone Caronni <negativo17@gmail.com> - 1:13.2.51-1
- Update to 13.2.51.

* Mon Feb 02 2026 Simone Caronni <negativo17@gmail.com> - 1:13.1.115-1
- Update to 13.1.115.

* Fri Oct 31 2025 Simone Caronni <negativo17@gmail.com> - 1:13.0.88-4
- CUDA 13.0 supports GCC 15.
- Adjust nvcc profile for cccl.

* Fri Oct 31 2025 Simone Caronni <negativo17@gmail.com> - 1:13.0.88-3
- Fix INCLUDES in nvcc.profile.

* Fri Oct 31 2025 Simone Caronni <negativo17@gmail.com> - 1:13.0.88-2
- Require cudart.
- Adjust nvcc.profile for CMake nvvm/libdevice detection.

* Sun Oct 26 2025 Simone Caronni <negativo17@gmail.com> - 1:13.0.88-1
- Update to 13.0.88.

* Mon Aug 25 2025 Simone Caronni <negativo17@gmail.com> - 1:13.0.48-1
- Update to 13.0.48.

* Mon Mar 10 2025 Simone Caronni <negativo17@gmail.com> - 1:12.8.61-2
- Add cuda-gcc compat requirement for Fedora 42+.

* Fri Feb 07 2025 Simone Caronni <negativo17@gmail.com> - 1:12.8.61-1
- Update to 12.8.61.

* Fri Dec 13 2024 Simone Caronni <negativo17@gmail.com> - 1:12.6.85-1
- Update to 12.6.85.
- Require new cuda-gcc profile package.

* Thu Sep 19 2024 Simone Caronni <negativo17@gmail.com> - 1:12.6.68-1
- Update to 12.6.68.

* Thu Jul 11 2024 Simone Caronni <negativo17@gmail.com> - 1:12.5.82-1
- Update to 12.5.82.

* Thu Jul 11 2024 Simone Caronni <negativo17@gmail.com> - 1:12.4.99-1
- Update to 12.4.99.

* Fri Mar 22 2024 Simone Caronni <negativo17@gmail.com> - 1:12.4.99-2
- Correct GCC requirements.

* Tue Mar 12 2024 Simone Caronni <negativo17@gmail.com> - 1:12.4.99-1
- Update to 12.4.99.
- Drop ppc64le.

* Sat Jan 06 2024 Simone Caronni <negativo17@gmail.com> - 1:12.3.107-1
- Update to 12.3.107.

* Tue Nov 28 2023 Simone Caronni <negativo17@gmail.com> - 1:12.3.103-1
- Update to 12.3.103.

* Thu Sep 28 2023 Simone Caronni <negativo17@gmail.com> - 1:12.2.140-1
- Update to 12.2.140.

* Tue Jul 11 2023 Simone Caronni <negativo17@gmail.com> - 1:12.2.91-1
- Update to 12.2.91.

* Thu Jun 08 2023 Simone Caronni <negativo17@gmail.com> - 1:12.1.105-1
- Update to 12.1.105.

* Tue Apr 11 2023 Simone Caronni <negativo17@gmail.com> - 1:12.1.66-1
- Update to 12.1.66.

* Mon Mar 13 2023 Simone Caronni <negativo17@gmail.com> - 1:12.0.140-2
- Add requirement on cuda-gcc for Fedora 38+.

* Sat Feb 25 2023 Simone Caronni <negativo17@gmail.com> - 1:12.0.140-1
- Update to 12.0.140.

* Tue Dec 13 2022 Simone Caronni <negativo17@gmail.com> - 1:12.0.76-1
- Update to 12.0.76.

* Fri Nov 11 2022 Simone Caronni <negativo17@gmail.com> - 1:11.8.89-1
- Update to 11.8.89.
- Use aarch64 archive in place of sbsa.

* Sun Sep 04 2022 Simone Caronni <negativo17@gmail.com> - 1:11.7.99-1
- Update to 11.7.99.

* Thu Jun 23 2022 Simone Caronni <negativo17@gmail.com> - 1:11.7.64-1
- Update to 11.7.64.

* Thu Mar 31 2022 Simone Caronni <negativo17@gmail.com> - 1:11.6.124-1
- Update to 11.6.124 (CUDA 11.6.2).

* Tue Mar 08 2022 Simone Caronni <negativo17@gmail.com> - 1:11.6.112-1
- Update to 11.6.112 (CUDA 11.6.1).

* Fri Jan 28 2022 Simone Caronni <negativo17@gmail.com> - 1:11.6.55-1
- First build with the new tarball components.

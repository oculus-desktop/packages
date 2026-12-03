Name:           oculus-release
Version:        0.1
Release:        1%{?dist}
Summary:        Oculus Desktop release identity and default branding
License:        MIT
URL:            https://github.com/oculus-desktop/packages
BuildArch:      noarch
Source0:        os-release.in
# TODO(verify): conflicts/provides against fedora-release-identity-* packages.

%description
Provides the Oculus Desktop identity: os-release overrides, systemd presets
and default branding hooks.

%prep
# Nothing to unpack.

%build
sed -e 's/@VERSION@/%{version}/g' %{SOURCE0} > os-release

%install
install -Dpm0644 os-release %{buildroot}%{_prefix}/lib/os-release.oculus

%files
%{_prefix}/lib/os-release.oculus

%changelog
* Thu Dec 03 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 0.1-1
- Initial skeleton

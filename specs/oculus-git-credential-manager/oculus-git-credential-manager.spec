# Git Credential Manager: signs git in to Azure Repos (tenant per organization, tokens refreshed silently). Fedora has no
# package; this repacks upstream's release build. The four lines below are kept by scripts/follow-upstream-release.sh
# (.github/workflows/follow-upstream.yml).
%global tag v3.0.2
%global commit 0d95999b8fb39bd1045770fe1d69f6a2b07101d7
%global asset gcm-linux-x64-@VERSION@.tar.gz
%global sha256 b8e59e22a830006ca4d93e34513effbb2d9fc0c45d9ccf40395eaab7c4c1b97e

# A prebuilt .NET program: stripping it would damage it, and there are no sources to make debuginfo from
%global debug_package %{nil}
%global __strip /bin/true
%global _build_id_links none
# The bundled Microsoft library is built for Debian, whose libcurl versions its symbols; Fedora's does not, and loads it
# all the same. The plain libcurl.so.4 requirement stays.
%global __requires_exclude ^libcurl[.]so[.]4[(]CURL_OPENSSL_4[)].*$

Name:           git-credential-manager
Version:        3.0.2
Release:        2.oculus1%{?dist}
Summary:        Git credential helper for Azure Repos and other Git hosts
License:        MIT
URL:            https://github.com/git-ecosystem/git-credential-manager
Source0:        https://github.com/git-ecosystem/git-credential-manager/releases/download/%{tag}/gcm-linux-x64-%{version}.tar.gz
Source1:        https://raw.githubusercontent.com/git-ecosystem/git-credential-manager/%{commit}/LICENSE

ExclusiveArch:  x86_64
# for %%check, which runs the program
BuildRequires:  git-core
BuildRequires:  libicu
BuildRequires:  openssl-libs
Requires:       git-core
# loaded at run time, so rpm does not find them
Requires:       libicu
Requires:       openssl-libs
Requires:       libsecret

%description
Git Credential Manager signs in to Azure Repos (and other Git hosts) through the browser and keeps the tokens in the
desktop keyring.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c -
%setup -q -c
cp %{SOURCE1} LICENSE

%build

%install
# The program looks for its libraries next to itself
mkdir -p %{buildroot}%{_prefix}/lib/git-credential-manager %{buildroot}%{_bindir}
install -pm755 git-credential-manager *.so %{buildroot}%{_prefix}/lib/git-credential-manager/
ln -s ../lib/git-credential-manager/git-credential-manager %{buildroot}%{_bindir}/git-credential-manager

%check
# A release that cannot start here must not be published
HOME=$PWD %{buildroot}%{_prefix}/lib/git-credential-manager/git-credential-manager --version

%files
%license LICENSE NOTICE
%{_prefix}/lib/git-credential-manager/
%{_bindir}/git-credential-manager

%changelog
* Mon Dec 21 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 3.0.2-2.oculus1
- Drop the Debian libcurl symbol version from the requirements, which nothing in Fedora provides

* Mon Dec 21 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 3.0.2-1.oculus1
- Initial package

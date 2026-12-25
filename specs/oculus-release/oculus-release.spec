%global base_version %{?fedora}%{!?fedora:45}
# fedora-release-common requires "fedora-release-identity = <its own version-release>" (exact), so our
# Provides must track the installed fedora-release-common. Resolved at build time; rebuild this package
# whenever Fedora bumps fedora-release-common (CI hash includes this file, so touch the changelog).
%global identity_ver %(rpm -q --qf '%%{VERSION}-%%{RELEASE}' fedora-release-common 2>/dev/null || echo 45-14)
%global plymouth_dir %{_datadir}/plymouth/themes/oculus

Name:           oculus-release
Version:        27.0
Release:        11%{?dist}
Summary:        Oculus Desktop release identity and logos
License:        MIT
URL:            https://github.com/oculus-desktop/packages
BuildArch:      noarch

Source0:        os-release.in
Source1:        gen-assets.py
Source2:        oculus.plymouth
Source3:        oculus.xml
Source4:        upstream-os-release.in
Source5:        RPM-GPG-KEY-oculus-desktop
Source6:        fastfetch.jsonc

BuildRequires:  python3
BuildRequires:  librsvg2-tools
BuildRequires:  rsms-inter-fonts
BuildRequires:  /usr/bin/xmllint
BuildRequires:  fedora-release-common

# Replace the Fedora identity: os-release is owned here instead of by
# fedora-release-identity-basic; fedora-release-common keeps /etc/os-release
# (symlink to /usr/lib/os-release) and /usr/lib/issue.
Provides:       fedora-release-identity = %{identity_ver}
Obsoletes:      fedora-release-identity-basic < 100
Provides:       system-logos = %{version}-%{release}
Obsoletes:      fedora-logos < 100
# Official Fedora Remix mark (PNG artwork, shown with the modified-Fedora notice in Settings > System).
# Fedora's trademark terms for derivatives allow redistributing this package unmodified.
Requires:       fedora-remix-logos

%description
Provides the Oculus Desktop identity: /usr/lib/os-release (ID=oculus,
ID_LIKE=fedora) and the distributor logo in full colour and symbolic form for
the hicolor and elementary icon themes, so that About dialogs, System Settings,
the greeter and the installer show the Oculus iris mark. Also the system-wide
fastfetch configuration that shows it in a terminal.

%package -n oculus-backgrounds
Summary:        Oculus Desktop default wallpaper
# the old oculus-wallpapers shipped /usr/share/backgrounds/elementaryos-default
Conflicts:      oculus-wallpapers < 8.0.0-2

%description -n oculus-backgrounds
The default Oculus Desktop wallpaper (3840x2160) and its GNOME background
properties entry. Also points /usr/share/backgrounds/elementaryos-default, the
fallback used by the Pantheon greeter and Settings, at the Oculus wallpaper.

%package -n oculus-plymouth-theme
Summary:        Oculus Desktop Plymouth boot splash
Requires:       plymouth-plugin-two-step
Requires:       plymouth-scripts
Requires:       font(inter)

%description -n oculus-plymouth-theme
Plymouth theme "oculus" (two-step plugin): the firmware's (maker's) logo stays on
black, with the iris mark and its spinning ring below it. Select it with Theme=oculus in
/etc/plymouth/plymouthd.conf and regenerate the initramfs.

%prep
# Nothing to unpack: sources are vendored next to the spec.
cp -p %{SOURCE0} %{SOURCE1} %{SOURCE2} %{SOURCE3} %{SOURCE4} .

%build
python3 gen-assets.py art
sed -e 's/@VERSION@/%{version}/g' -e 's/@BASE_VERSION@/%{base_version}/g' os-release.in > os-release
sed -e 's/@BASE_VERSION@/%{base_version}/g' upstream-os-release.in > upstream-os-release
rsvg-convert -w 256 art/distributor-logo.svg -o art/oculus-logo.png
rsvg-convert -w 3840 -h 2160 art/oculus-wallpaper.svg -o art/default.png
rsvg-convert -w 256 -h 256 art/plymouth-logo.svg -o art/plymouth-logo.png
for f in art/throbber/throbber-*.svg art/plymouth/*.svg; do
    rsvg-convert "$f" -o "${f%.svg}.png"
done

%install
install -Dpm0644 os-release %{buildroot}%{_prefix}/lib/os-release
# System Settings > About shows "Built on <PRETTY_NAME>" from this file (elementary's upstream-os-release convention)
install -Dpm0644 upstream-os-release %{buildroot}%{_prefix}/lib/upstream-os-release

install -Dpm0644 art/distributor-logo.svg \
    %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/distributor-logo.svg
install -Dpm0644 art/distributor-logo-symbolic.svg \
    %{buildroot}%{_datadir}/icons/hicolor/symbolic/apps/distributor-logo-symbolic.svg
install -Dpm0644 art/distributor-logo-symbolic.svg \
    %{buildroot}%{_datadir}/icons/elementary/places/symbolic/distributor-logo-symbolic.svg
install -Dpm0644 art/distributor-logo.svg %{buildroot}%{_datadir}/pixmaps/fedora-logo-sprite.svg
install -Dpm0644 art/distributor-logo.svg %{buildroot}%{_datadir}/pixmaps/oculus-logo.svg
install -Dpm0644 art/oculus-logo.png %{buildroot}%{_datadir}/pixmaps/oculus-logo.png
install -Dpm0644 art/oculus-wordmark.svg %{buildroot}%{_datadir}/oculus-release/oculus-wordmark.svg
install -Dpm0644 art/oculus-wordmark-light.svg %{buildroot}%{_datadir}/oculus-release/oculus-wordmark-light.svg

install -Dpm0644 art/default.png %{buildroot}%{_datadir}/backgrounds/oculus/default.png
ln -s oculus/default.png %{buildroot}%{_datadir}/backgrounds/elementaryos-default
install -Dpm0644 %{SOURCE3} %{buildroot}%{_datadir}/gnome-background-properties/oculus.xml

# fastfetch has no logo of its own for ID=oculus and would draw Fedora's
install -Dpm0644 art/fastfetch-logo.txt %{buildroot}%{_datadir}/oculus-release/fastfetch-logo.txt
install -Dpm0644 %{SOURCE6} %{buildroot}%{_sysconfdir}/xdg/fastfetch/config.jsonc

# The key that signs the Oculus Desktop packages (see docs/adr/0034-signed-packages.md)
install -Dpm0644 %{SOURCE5} %{buildroot}%{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-oculus-desktop

install -Dpm0644 %{SOURCE2} %{buildroot}%{plymouth_dir}/oculus.plymouth
for n in bullet box entry lock watermark; do
    install -Dpm0644 art/plymouth/$n.png %{buildroot}%{plymouth_dir}/$n.png
done
for i in $(seq -f %04g 1 36); do
    install -Dpm0644 art/throbber/throbber-$i.png %{buildroot}%{plymouth_dir}/throbber-$i.png
done

%check
# Every shipped SVG/XML file must be well-formed.
for f in $(find %{buildroot} -name '*.svg' -o -name '*.xml'); do
    xmllint --noout "$f"
done
# os-release must parse and carry the identity keys.
( . %{buildroot}%{_prefix}/lib/os-release
  test "$ID" = oculus
  test "$ID_LIKE" = fedora
  test "$VERSION_ID" = %{version}
  test "$LOGO" = distributor-logo
  test "$HOME_URL" = https://oculusdesktop.com
  test "$PRETTY_NAME" = "Oculus Desktop %{version}" )
# upstream-os-release names the Fedora release we build on.
( . %{buildroot}%{_prefix}/lib/upstream-os-release
  test "$ID" = fedora
  test "$VERSION_ID" = %{base_version}
  test "$PRETTY_NAME" = "Fedora Linux %{base_version}" )
# Symbolic icon is a single flat #bebebe path in a 16x16 box.
grep -q 'viewBox="0 0 16 16"' %{buildroot}%{_datadir}/icons/hicolor/symbolic/apps/distributor-logo-symbolic.svg
grep -q 'fill="#bebebe"' %{buildroot}%{_datadir}/icons/hicolor/symbolic/apps/distributor-logo-symbolic.svg
# The fastfetch config points at the logo that is shipped, and the logo has all three arms.
grep -qF '"source": "%{_datadir}/oculus-release/fastfetch-logo.txt"' %{buildroot}%{_sysconfdir}/xdg/fastfetch/config.jsonc
test "$(wc -l < %{buildroot}%{_datadir}/oculus-release/fastfetch-logo.txt)" = 12
for n in 1 2 3; do grep -qF "\$$n" %{buildroot}%{_datadir}/oculus-release/fastfetch-logo.txt; done
# Plymouth frames and wallpaper rendered.
test "$(ls %{buildroot}%{plymouth_dir}/throbber-*.png | wc -l)" = 36
test -s %{buildroot}%{_datadir}/backgrounds/oculus/default.png
test "$(readlink %{buildroot}%{_datadir}/backgrounds/elementaryos-default)" = oculus/default.png

%files
%{_prefix}/lib/os-release
%{_prefix}/lib/upstream-os-release
%{_datadir}/icons/hicolor/scalable/apps/distributor-logo.svg
%{_datadir}/icons/hicolor/symbolic/apps/distributor-logo-symbolic.svg
%{_datadir}/icons/elementary/places/symbolic/distributor-logo-symbolic.svg
%{_datadir}/pixmaps/fedora-logo-sprite.svg
%{_datadir}/pixmaps/oculus-logo.svg
%{_datadir}/pixmaps/oculus-logo.png
%{_datadir}/oculus-release/oculus-wordmark.svg
%{_datadir}/oculus-release/oculus-wordmark-light.svg
%{_datadir}/oculus-release/fastfetch-logo.txt
%dir %{_sysconfdir}/xdg/fastfetch
%config(noreplace) %{_sysconfdir}/xdg/fastfetch/config.jsonc
%{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-oculus-desktop

%files -n oculus-backgrounds
%{_datadir}/backgrounds/elementaryos-default
%{_datadir}/backgrounds/oculus/default.png
%{_datadir}/gnome-background-properties/oculus.xml

%files -n oculus-plymouth-theme
%{plymouth_dir}/oculus.plymouth
%{plymouth_dir}/bullet.png
%{plymouth_dir}/box.png
%{plymouth_dir}/entry.png
%{plymouth_dir}/lock.png
%{plymouth_dir}/watermark.png
%{lua:
for i = 1, 36 do
  print(rpm.expand("%{plymouth_dir}") .. string.format("/throbber-%04d.png\n", i))
end}

%changelog
* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-11
- fastfetch: a system-wide config with the Oculus mark as its logo, and the names Pantheon (Oculus Desktop) and
  Oculus Terminal

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-10
- Plymouth theme: black background that keeps the firmware's logo, spinner and name below it

* Mon Dec 21 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-9
- Ship the public key that signs the Oculus Desktop packages (/etc/pki/rpm-gpg/RPM-GPG-KEY-oculus-desktop)

* Mon Dec 21 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-8
- Show what is being downloaded and installed on the boot splash during updates
- Stop the title on the update screens covering the progress bar

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-7
- Require fedora-remix-logos (official Fedora Remix mark) for the Settings > System attribution

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-6
- os-release: HOME_URL, DOCUMENTATION_URL and new SUPPORT_URL point at oculusdesktop.com

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-5
- Ship /usr/lib/upstream-os-release (Fedora Linux <base release>) so System Settings > About shows
  "Built on Fedora Linux 45"

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-4
- Plymouth theme: use Inter again and require font(inter) (rsms-inter-fonts)

* Fri Dec 04 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-3
- Plymouth theme: drop watermark.png (it drew a second logo below the throbber)
  and use Cantarell instead of the uninstalled Inter

* Thu Dec 03 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-2
- oculus-backgrounds: point /usr/share/backgrounds/elementaryos-default at the Oculus
  wallpaper so the greeter (and Settings) fallback is branded; conflicts with
  oculus-wallpapers < 8.0.0-2, which no longer ships that symlink

* Thu Dec 03 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-1
- Complete identity: os-release (LOGO=distributor-logo), spiral iris logos (full
  colour, symbolic, wordmark), hicolor/elementary icon overrides
- Add oculus-backgrounds (3840x2160 default wallpaper) and oculus-plymouth-theme
- Replace fedora-release-identity-basic and fedora-logos via Obsoletes

#!/usr/bin/env python3
"""Generate skeleton RPM specs for the components that originated at elementary OS.

Reads components.tsv (name<TAB>version) and meson-cache/<name>.meson (copy of the
upstream meson.build). BuildRequires are emitted as pkgconfig(...) so they resolve
to Fedora packages or to our own COPR packages (granite-7, wingpanel-9, ...).
Specs are skeletons: review %files and BuildRequires before relying on them.

Existing specs are skipped: they carry hand edits (Release bumps, changelog, fixes) that a regeneration would
discard. Pass --force to regenerate every spec anyway.
"""
import re, pathlib, json, sys
root = pathlib.Path(__file__).resolve().parent.parent
BASE = ["meson", "gcc", "vala", "gettext", "desktop-file-utils", "libappstream-glib", "sassc", "git"]
# meson-cache/deps.json: every dependency('...') found in all meson.build files of each tag.
ALLDEPS = json.loads((root / "meson-cache" / "deps.json").read_text())
# Extra BuildRequires (programs / non-pkgconfig) and meson options per component.
EXTRA = {
    "wingpanel": ["pkgconfig(libmutter-51)", "pkgconfig(mutter-mtk-51)", "pkgconfig(mutter-cogl-51)", "pkgconfig(mutter-clutter-51)"],
    "gala": ["pkgconfig(libmutter-51)", "pkgconfig(mutter-mtk-51)", "pkgconfig(mutter-cogl-51)", "pkgconfig(mutter-clutter-51)"],
    "icons": ["librsvg2-tools", "xcursorgen", "python3"],
    "wallpapers": ["librsvg2-tools"],
    "greeter": ["pkgconfig(libmutter-51)", "pkgconfig(mutter-mtk-51)", "pkgconfig(mutter-cogl-51)", "pkgconfig(mutter-clutter-51)", "pkgconfig(gtk+-3.0)"],
    "settings-daemon": ["geoclue2-devel"],
    "notifications": ["libcanberra-devel", "pkgconfig(libadwaita-1)"],
    "settings-system": ["appstream-devel"],
    "settings-printers": ["cups-devel"],
    # NVIDIA GPU stats (upstream default, -Dnvidia=enabled): libXNVCtrl is in Fedora; pci.vapi needs libpci
    "monitor": ["libXNVCtrl-devel", "pciutils-devel", "libXext-devel", "libX11-devel"],
    "session-settings": ["gnome-settings-daemon"],
}
# Runtime Requires (not discoverable from meson.build).
RUNTIME = {
    "session-settings": ["gnome-session", "xorg-x11-server-Xwayland", "gnome-settings-daemon"],  # not gnome-session-wayland-session (-> gnome-shell, gdm)
    "panel-bluetooth": ["oculus-bluetooth-daemon"],
    "settings-bluetooth": ["oculus-bluetooth-daemon"],
    # Fedora bootc backends; "?name" emits Recommends instead of Requires
    # also needs the housekeeping gschema (and cleanup backend) from settings-daemon
    "settings-security-privacy": ["firewalld", "polkit", "systemd", "oculus-settings-daemon"],
    "settings-locale": ["accountsservice", "systemd", "glibc-langpack-en"],
    "settings-datetime": ["systemd", "chrony"],
    # org.freedesktop.ibus.general schema (ships in ibus, not ibus-libs); settings aborts at startup without it
    "settings-keyboard": ["ibus"],
    "panel-keyboard": ["ibus"],
    # onboarding hard-aborts without the appcenter and settings-daemon (housekeeping, system-update, ...) gschemas
    "onboarding": ["oculus-appcenter", "oculus-settings-daemon"],
    "settings-printers": ["cups", "cups-pk-helper"],
    "settings-sharing": ["rygel"],
    "settings-onlineaccounts": ["evolution-data-server", "gnome-online-accounts", "gnome-online-accounts-gtk"],
    "settings-wacom": ["libwacom"],
    "sideload": ["flatpak"],
    "monitor": ["udisks2"],
    "settings-power": ["oculus-gala", "gnome-settings-daemon", "upower", "power-profiles-daemon", "?iio-sensor-proxy"],
}
# Dependencies to drop (alternative branches / unavailable optional features).
EXCLUDE = {"gala": ["gala"], "panel-datetime": ["libecal-1.2", "libical"]}  # use libecal-2.0 branch
NODEBUG = {"settings-security-privacy", "session-settings", "stylesheet", "icons", "sound-theme", "wallpapers", "default-settings"}  # no compiled code (settings-security-privacy: rpmbuild emits an empty debugsourcefiles.list)
MESON_OPTS = {"monitor": "-Dindicator-wingpanel=enabled", "settings": "-Dexample=false", "wingpanel": "-Dexample=false"}
# Extra %install lines (hand fixes that must survive regeneration).
POST_INSTALL = {
    # oculus-backgrounds owns /usr/share/backgrounds/elementaryos-default (the greeter's fallback wallpaper).
    "wallpapers": "rm -f %{buildroot}%{_datadir}/backgrounds/elementaryos-default",
    # oculus-release ships the Oculus distributor logo into the elementary theme; drop the upstream one.
    "icons": "rm -f %{buildroot}%{_datadir}/icons/elementary/places/symbolic/distributor-logo-symbolic.svg",
}
# Components whose -devel content is split into a -devel subpackage (SDK-only).
DEVEL = {}
DEVEL_SPLIT = r"""
# Split development files into -devel (installed in the SDK only, not the Platform).
grep -E '^/usr/include/|/pkgconfig/|^/usr/share/vala/|^/usr/share/gir-1.0/|^/usr/lib64/lib[^/]*\.so$' %{name}.files > %{name}-devel.files || true
grep -vxFf %{name}-devel.files %{name}.files > %{name}-main.files || cp %{name}.files %{name}-main.files
"""
POST_INSTALL["default-settings"] = "# pantheon-portals.conf is owned by oculus-portals (merged config); shipping it here too is a file conflict\nrm -f %{buildroot}%{_datadir}/xdg-desktop-portal/pantheon-portals.conf\n# Fedora's libcupsfilters (pulled in by cups) owns default-testpage.pdf\nrm -f %{buildroot}%{_datadir}/cups/data/default-testpage.pdf\n"
POST_INSTALL.update({
    "icons": POST_INSTALL.get("icons", '') + "# Oculus Desktop: these descriptions are about the whole system, not about a product we are not shipping.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -i \\\n    -e 's| for elementary OS and its desktop environment: Pantheon\\.| for Oculus Desktop.|' \\\n    -e 's|for elementary OS</summary>|for Oculus Desktop</summary>|' \\\n    -e 's|apps built for elementary OS\\.|apps built for Oculus Desktop.|' {} +\n",
    "stylesheet": POST_INSTALL.get("stylesheet", '') + "# Oculus Desktop: these descriptions are about the whole system, not about a product we are not shipping.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -i \\\n    -e 's| for elementary OS and its desktop environment: Pantheon\\.| for Oculus Desktop.|' \\\n    -e 's|for elementary OS</summary>|for Oculus Desktop</summary>|' \\\n    -e 's|apps built for elementary OS\\.|apps built for Oculus Desktop.|' {} +\n",
    'appcenter': "# Oculus Desktop: keep only the Oculus screenshots; drop the ones that still show elementary OS or an empty/headless state.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i \\\n    -e 's|\\n *<screenshot[^>]*>\\n\\( *<caption[^>]*>[^<]*</caption>\\n\\)* *<image>[^<]*screenshot-updates.png</image>\\n *</screenshot>||' \\\n    -e 's|\\n *<screenshot[^>]*>\\n\\( *<caption[^>]*>[^<]*</caption>\\n\\)* *<image>[^<]*screenshot-payment.png</image>\\n *</screenshot>||' {} +\n",
    'applications-menu': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'files': "# Oculus Desktop: all three Files screenshots (grid, list, column) are Oculus Desktop captures served from our repository; nothing to drop.\n",
    'greeter': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'onboarding': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'panel-bluetooth': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'panel-datetime': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'panel-keyboard': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'panel-network': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'panel-nightlight': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'panel-notifications': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'panel-power': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'panel-sound': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'pantheon-agent-polkit': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'quick-settings': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'settings-bluetooth': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'settings-datetime': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'settings-display': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'settings-locale': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'settings-network': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'settings-screentime-limits': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'settings-security-privacy': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'settings-sound': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'settings-useraccounts': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'terminal': "# Oculus Desktop: keep only the Oculus screenshots; drop the ones that still show elementary OS or an empty/headless state.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i \\\n    -e 's|\\n *<screenshot[^>]*>\\n\\( *<caption>[^<]*</caption>\\n\\)\\? *<image>[^<]*screenshot-high-contrast.png</image>\\n *</screenshot>||' \\\n    -e 's|\\n *<screenshot[^>]*>\\n\\( *<caption>[^<]*</caption>\\n\\)\\? *<image>[^<]*screenshot-paste-protection.png</image>\\n *</screenshot>||' \\\n    -e 's|\\n *<screenshot[^>]*>\\n\\( *<caption>[^<]*</caption>\\n\\)\\? *<image>[^<]*screenshot-custom-style.png</image>\\n *</screenshot>||' {} +\n",
    'wingpanel': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
    'settings-keyboard': "# Oculus Desktop: keep only the Oculus screenshots; drop the ones that still show elementary OS or an empty/headless state.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i \\\n    -e 's|\\n *<screenshot[^>]*>\\n *<image>[^<]*screenshot-input-method.png</image>\\n *</screenshot>||' \\\n    -e 's|\\n *<screenshot[^>]*>\\n *<image>[^<]*screenshot-behavior.png</image>\\n *</screenshot>||' {} +\n",
    'settings-applications': '# Oculus Desktop: keep only the Oculus screenshots; drop the ones that still show elementary OS or an empty/headless state.\nfind %{buildroot} \\( -name \'*.metainfo.xml\' -o -name \'*.appdata.xml\' \\) -exec sed -z -i \\\n    -e \'s|\\n *<screenshot[^>]*>\\n *<image>[^<]*screenshot-permissions.png</image>\\n *</screenshot>||\' \\\n    -e \'s|\\n *<screenshot[^>]*>\\n *<image>[^<]*screenshot-startup.png</image>\\n *</screenshot>||\' \\\n    -e \'s|<screenshot>\\(\\n *<image>[^<]*screenshot-defaults.png</image>\\)|<screenshot type="default">\\1|\' {} +\n',
    'settings-system': "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n",
})
SHOT = "# Oculus Desktop: no stock screenshots (they show elementary OS); listings have none until Oculus ones exist.\nfind %{buildroot} \\( -name '*.metainfo.xml' -o -name '*.appdata.xml' \\) -exec sed -z -i -e 's|\\n *<screenshots>.*</screenshots>||' {} +\n"
for _n in ("contractor", "feedback", "shortcut-overlay", "monitor", "sideload", "settings-notifications", "settings-onlineaccounts", "settings-printers", "settings-sharing", "settings-wacom"):
    POST_INSTALL[_n] = SHOT
# Hand maintained specs with explicit %files: never regenerated.
EXPLICIT = {"installer", "initial-setup", "monitor", "settings-gamepad", "settings-vr"}  # settings-gamepad, settings-vr: Oculus' own plugs, no upstream; monitor: bundles the livechart-2 subproject (Source1)
IN_REPO = {"granite", "granite6", "granite7", "devices", "stylesheet", "marble", "pantheon-wayland", "icons", "sound-theme", "wallpapers", "afterimage", "settings", "settings-daemon", "session-settings", "pantheon-agent-polkit", "portals", "notifications", "dock", "greeter", "default-settings", "online-accounts", "monitor", "contractor", "shortcut-overlay", "installer", "initial-setup", "tailscale", "activity", "link", "family", "pairing", "app-services", "lighting", "fontsd", "audio-network", "models", "agent", "debuginfod", "home-migrate", "panel-agents", "panel-bluetooth", "panel-datetime", "panel-dictation", "panel-keyboard", "panel-models", "panel-network", "panel-nightlight", "panel-sni", "settings-applications", "settings-bluetooth", "settings-datetime", "settings-disks", "settings-display", "settings-gamepad", "settings-keyboard", "settings-locale", "settings-mouse-touchpad", "settings-network", "settings-notifications", "settings-onlineaccounts", "settings-power", "settings-printers", "settings-screentime-limits", "settings-security-privacy", "settings-sharing", "settings-vr", "settings-wacom", "keyring", "gala", "quick-settings", "onboarding", "feedback", "bluetooth-daemon", "appcenter", "sideload", "wingpanel", "files", "android", "applications-menu", "panel-notifications", "panel-omarchy", "panel-sound", "settings-desktop", "settings-sound", "settings-useraccounts", "settings-ai", "settings-pairing", "settings-system", "terminal"}  # their specs live in the component repository
SKIP = {"valac"}  # also skips *-windows-* deps
for line in (root / "components.tsv").read_text().split("\n"):
    if not line.strip():
        continue
    parts = line.split("\t")
    name, ver = parts[0], parts[1].lstrip("v")
    if name in EXPLICIT | IN_REPO:
        continue
    repo = parts[3] if len(parts) > 3 else name  # our repo name (granite9 -> granite)
    tag = parts[2] if len(parts) > 2 else ver
    _all = ALLDEPS.get(name, [])
    deps = sorted(d for d in _all if not (d == 'wingpanel' and 'wingpanel-9' in _all))
    deps = sorted(d for d in deps if d not in SKIP and not re.search(r'mutter.*-(1[0-9]|50)$', d) and 'windows' not in d and d not in EXCLUDE.get(name, []))
    brs = "\n".join([f"BuildRequires:  pkgconfig({d})" for d in deps] + [f"BuildRequires:  {e}" for e in EXTRA.get(name, [])])
    base = "\n".join(f"BuildRequires:  {b}" for b in BASE)
    pkg = f"oculus-{name}"
    opts = MESON_OPTS.get(name, "")
    rt = "\n".join((f"Recommends:     {r[1:]}" if r.startswith("?") else f"Requires:       {r}") for r in RUNTIME.get(name, []))
    post = POST_INSTALL.get(name, "")
    post = post + "\n" if post else ""
    nodebug = "%global debug_package %{nil}\n" if name in NODEBUG else ""
    split = DEVEL_SPLIT if name in DEVEL else ""
    devel_pkg = ("\n%files devel -f %{name}-devel.files\n" if name in DEVEL else "")
    devel_decl = ("\n%package devel\nSummary:        Development files for %{name}\nRequires:       %{name}%{?_isa} = %{version}-%{release}\n" + "".join(f"Requires:       {r}\n" for r in DEVEL[name]) + "\n%description devel\nHeaders, pkg-config, Vala and GIR files for building against %{name}.\n" if name in DEVEL else "")
    d = root / "specs" / pkg
    if (d / f"{pkg}.spec").exists() and "--force" not in sys.argv:
        print(f"skip {pkg}: spec exists (use --force to regenerate)")
        continue
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{pkg}.spec").write_text(f"""# Skeleton generated by scripts/gen-specs.py. TODO: tighten %files, review BuildRequires.
%global upstream_name {name}

{nodebug}Name:           {pkg}
Version:        {ver}
Release:        1%{{?dist}}
Summary:        Oculus Desktop {name}
License:        GPL-3.0-or-later
URL:            https://github.com/oculus-desktop/oculus-{repo}
Source0:        %{{url}}/archive/refs/tags/{tag}.tar.gz#/oculus-{repo}-{tag}.tar.gz

{base}
{brs}
{rt}

%description
{name} originated at elementary OS (https://github.com/elementary/{repo}).
It has been heavily modified and is now maintained by Oculus Desktop.
{devel_decl}
%prep
%autosetup -n oculus-{repo}-{tag}

%build
%meson {opts}
%meson_build

%install
%meson_install
# Oculus Desktop: our repositories carry the Oculus AppStream metadata themselves (developer, links, credit to elementary, Inc.).
{post}# Ship the upstream license text(s) with the package so upstream copyright and licensing stay visible.
for f in COPYING* LICENSE* COPYRIGHT*; do
    if [ -f "$f" ]; then install -Dpm0644 "$f" "%{{buildroot}}%{{_licensedir}}/%{{name}}/$f"; fi
done
# TODO: replace the generated file list with explicit %files entries.
find %{{buildroot}} -type f -o -type l | sed -e 's|^%{{buildroot}}||' -e 's|^\\(/usr/share/man/man.*\\)$|\\1*|' -e '/ /s|.*|"&"|' -e 's|^\\(/usr/share/licenses/.*\\)$|%%license \\1|' > %{{name}}.files
{split}
%files -f %{{name}}{'-main' if name in DEVEL else ''}.files
{devel_pkg}
%changelog
* Thu Dec 03 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - {ver}-1
- Initial package from tag {ver}
""")
print("ok")

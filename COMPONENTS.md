# Pantheon components

Forks of [elementary](https://github.com/elementary) repos under `oculus-desktop/oculus-<name>`, packaged by `specs/oculus-<name>/`. Build order: `build-order.txt`. `components.tsv`: name, upstream version, fork tag (if different). All build in Fedora 45 via `scripts/local-build.sh`. `upstream-bases.tsv` records the upstream commit each fork tag is based on (regenerate with `scripts/record-upstream-bases.sh` after tagging).

| Component | Upstream release | Built from | Notes |
|---|---|---|---|
| granite | 7.8.1 | 7.8.1 |  |
| granite6 | 6.2.0 | 6.2.0 | GTK3 granite for the Oculus runtime (granite 6), from the oculus-granite fork |
| pantheon-wayland | 1.1.0 | 1.1.0 |  |
| gala | 8.6.2 | 8.6.2-oculus.6 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| wingpanel | 8.0.4 | 8.0.4-oculus.8 | upstream `main` + downstream patches on branch `oculus/mutter-51` (mutter 51 vapi, Clutter API changes); downstream only (elementary does not take AI-assisted patches); drop when upstream supports mutter 51 |
| dock | 8.3.3 | 8.3.3-oculus.3 | Recent documents in item menus |
| greeter | 8.1.2 | 8.1.2-oculus.1 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| session-settings | 8.1.0 | 8.1.0-oculus.1 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| settings-daemon | 8.6.0 | 8.6.0-oculus.8 | bootc system-update provider (reads the root-published `/run/oculus` snapshot; `pkexec bootc upgrade`), no PackageKit by default (`-Dpackagekit` option); update notifications come from os-image `oculus-update-notifier`; notifies when NVIDIA Secure Boot key enrollment is needed (`/run/oculus/mok-status.json`), no Drivers backend; downstream only (elementary does not take AI-assisted patches) |
| settings | 8.0.3 | 8.0.3 |  |
| applications-menu | 8.0.4 | 8.0.4-oculus.3 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| files | 7.3.3 | 7.3.3 |  |
| terminal | 8.1.0 | 8.1.0 |  |
| stylesheet | 8.2.2 | 8.2.2 |  |
| icons | 9.0.0 | 9.0.0 |  |
| sound-theme | 1.1.0 | 1.1.0 |  |
| wallpapers | 8.0.0 | 8.0.0 |  |
| default-settings | 8.1.1 | 8.1.1 |  |
| pantheon-agent-polkit | 8.1.0 | 8.1.0 |  |
| portals | 8.2.0 | 8.2.0-oculus.4 | adds `pantheon-portals.conf` (xdg-desktop-portal routing for Pantheon), an InputCapture backend and a GlobalShortcuts backend; downstream only |
| notifications | 8.1.2 | 8.1.2 |  |
| quick-settings | 1.4.0 | 1.4.0-oculus.3 | upstream `main` + no DisplayManager user switching/guest (greetd is single-session); downstream only |
| onboarding | 8.1.0 | 8.1.0-oculus.3 |  |
| feedback | 8.1.1 | 8.1.1-oculus.1 | upstream `main` (elementary OS 9 development branch; Wayland-era); Oculus bug-report routing to the central tracker, Oculus app list, `com.oculusdesktop.feedback` ID; downstream only |
| panel-bluetooth | 8.0.0 | 8.0.0-oculus.1 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| panel-datetime | 2.4.2 | 2.4.2-oculus.1 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| panel-keyboard | 2.4.2 | 2.4.2-oculus.1 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| panel-network | 8.0.1 | 8.0.1-oculus.1 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| panel-nightlight | 2.1.3 | 2.1.3-oculus.1 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| panel-notifications | 7.1.1 | 7.1.1-oculus.1 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| panel-power | 8.0.2 | 8.0.2-oculus.2 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| panel-sni | (none) | 0.1.1 | Oculus-original StatusNotifierItem tray for Wingpanel (no upstream elementary repo); downstream only |
| panel-sound | 8.0.3 | 8.0.3-oculus.1 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| settings-desktop | 8.3.0 | 8.3.0-oculus.2 | Window Controls selector |
| settings-display | 8.0.3 | 8.0.3-oculus.2 | Variable refresh rate setting |
| settings-network | 8.2.0 | 8.2.0 |  |
| settings-sound | 8.0.3 | 8.0.3 |  |
| settings-system | 8.2.3 | 8.2.3-oculus.15 | About page shows booted bootc image/version/digest, "Restart to Apply Update", and "Roll Back Previous Update" (`pkexec bootc rollback`); no PackageKit; downstream only (elementary does not take AI-assisted patches) |
| settings-useraccounts | 8.0.1 | 8.0.1-oculus.2 | guest session UI and `guest-session-toggle` CLI removed (LightDM-only, wrote `/etc/lightdm`); downstream only |
| settings-power | 8.1.0 | 8.1.0-oculus.2 | brightness via `com.oculusdesktop.gala.BrightnessManager` (gsd dropped `Power.Screen`); gsd GSettings keys guarded; requires oculus-gala |
| settings-security-privacy | 8.0.2 | 8.0.2-oculus.2 | firewall panel talks to firewalld over D-Bus instead of ufw (zones, services, priority); downstream only |
| settings-locale | 8.0.3 | 8.0.3-oculus.1 | no runtime package installs (read-only `/usr`); uses locale1 + AccountsService against langpacks baked into the image; downstream only |
| settings-datetime | 8.1.0 | 8.1.0-oculus.1 | systemd-timedated + chronyd; NTP sync state; downstream only |
| settings-keyboard | 8.1.1 | 8.1.1 |  |
| settings-applications | 8.3.0 | 8.3.0-oculus.3 |  |
| settings-bluetooth | 8.0.2 | 8.0.2 |  |
| settings-mouse-touchpad | 8.1.0 | 8.1.0 |  |
| settings-screentime-limits | 8.0.1 | 8.0.1-oculus.2 | upstream `main` (renamed from switchboard-plug-parental-controls) + downstream patches on `oculus/bootc`: all limits via malcontent (session limits, app filter, web filter; single daily window), no daemon, no `/etc` or `/usr` writes; downstream only (elementary does not take AI-assisted patches) |
| appcenter | 8.4.0 | 8.4.0-oculus.6 | Software: upstream `main` + `oculus/flatpak-only`; Flatpak-only, Oculus remote default, never touches host RPMs |
| installer | 8.1.3 | 8.1.3-oculus.12 | upstream `main` + `oculus/bootc`: distinst replaced by a Fedora bootc backend (LUKS2; network install: pulls the release stream image, then `bootc install to-filesystem`); Live ISO only, not in os-image; downstream only (elementary does not take AI-assisted patches) |
| initial-setup | 8.0.1 | 8.0.1-oculus.4 | upstream `main` + `oculus/homed`: first-boot user creation with systemd-homed via a pkexec root helper; downstream only (elementary does not take AI-assisted patches) |
| sideload | 6.3.1 | 6.3.1-oculus.1 | upstream `main` (6.3.1, no patches yet); handles `.flatpakref`/`.flatpak` files; installs into Flatpak installations only (`/var`, `~`), so read-only `/usr` is unaffected; downstream only (elementary does not take AI-assisted patches) |
| settings-notifications | 8.0.1 | 8.0.1-oculus.1 | upstream `main`, no patches; downstream only (elementary does not take AI-assisted patches) |
| settings-onlineaccounts | 8.0.2 | 8.0.2-oculus.2 | upstream `main`; CalDAV/IMAP only upstream. `oculus/goa`: Google and Microsoft entries in Add Account, run through Fedora gnome-online-accounts (libgoa-backend dialog parented on the Switchboard window; GOA-backed rows edit/remove via GOA); pinned to the Fedora GOA version (unstable API); downstream only (elementary does not take AI-assisted patches) |
| settings-printers | 8.0.2 | 8.0.2-oculus.1 | upstream `main`, no patches; needs cups + cups-pk-helper (polkit-gated); downstream only (elementary does not take AI-assisted patches) |
| settings-sharing | 8.0.3 | 8.0.3-oculus.4 | upstream `main`; per-user rygel (DLNA). `oculus/rygel-fixed-port`: rygel HTTP port pinned to 8200 (reachable in the FedoraWorkstation firewall zone, no firewall helper); downstream only (elementary does not take AI-assisted patches) |
| settings-wacom | 8.0.2 | 8.0.2-oculus.1 | upstream `main`, no patches; needs libwacom; downstream only (elementary does not take AI-assisted patches) |
| monitor | 8.0.1 | 8.0.1-oculus.5 | System Monitor with its Wingpanel indicator and Intel, AMD and NVIDIA GPU stats (NVML, loaded at runtime), with per-process GPU usage: upstream `main`, no patches; downstream only (elementary does not take AI-assisted patches) |
| contractor | 0.3.5 | 0.3.5-oculus.1 | desktop-wide extension service (Files/Open With actions): upstream `master`, no patches; downstream only (elementary does not take AI-assisted patches) |
| shortcut-overlay | 8.1.0 | 8.1.0-oculus.1 | OS-wide keyboard shortcut overlay (granite 9, pantheon-wayland): upstream `main`, no patches; downstream only (elementary does not take AI-assisted patches) |

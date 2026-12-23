# Pantheon components

Forks of [elementary](https://github.com/elementary) repos under `oculus-desktop/oculus-<name>`, packaged by `specs/oculus-<name>/`. Build order: `build-order.txt`. `components.tsv`: name, upstream version, fork tag (if different). All build in Fedora 45 via `scripts/local-build.sh`. `upstream-bases.tsv` records the upstream commit each fork tag is based on (regenerate with `scripts/record-upstream-bases.sh` after tagging).

| Component | Upstream release | Built from | Notes |
|---|---|---|---|
| devices | | 27.0-1 | Mouse and keyboard features: service (`com.oculusdesktop.InputDevices1`) and the library Settings and the panel use (`oculus-desktop/oculus-devices`). Downstream only |
| granite | 7.9.0 | 7.9.0-oculus.1 |  |
| granite6 | 6.3.0 | 6.3.0-oculus.1 | GTK3 granite for the Oculus runtime (granite 6), from the oculus-granite fork |
| pantheon-wayland | 9.0.0 | 9.0.0-oculus.1 |  |
| gala | 9.0.0 | 27.0-40 | upstream `main` (elementary OS 9 development branch; Wayland-era); reports screen sharing and remote control to the panel; locks for remote desktop clients; keeps the keyboard on Wine and Proton games |
| wingpanel | 9.0.0 | 27.0-11 | upstream `main` + downstream patches on `main` (layer-shell panel, panel sizing and highlight fixes, `com.oculusdesktop` IDs, library version pinned at `8.0.4`); downstream only (elementary does not take AI-assisted patches). Upstream `main` supports mutter 51 since `16a8e884`, so the `oculus/mutter-51` patch is dropped as of 27.0-8 |
| dock | 9.0.0 | 27.0-10 | Recent documents in item menus |
| greeter | 8.1.2 | 27.0-13 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| session-settings | 8.1.0 | 27.0-7 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| settings-daemon | 9.0.0 | 27.0-26 | bootc system-update provider (reads the root-published `/run/oculus` snapshot; `pkexec bootc upgrade`), no PackageKit by default (`-Dpackagekit` option); update notifications come from os-image `oculus-update-notifier`; notifies when NVIDIA Secure Boot key enrollment is needed (`/run/oculus/mok-status.json`), no Drivers backend; downstream only (elementary does not take AI-assisted patches) |
| settings | 9.0.0 | 27.0-4 |  |
| applications-menu | 8.0.4 | 27.0-9 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| files | 7.3.4 | 27.0-13 | drags also offer portal file transfer, so Flatpak apps can read dropped files; downstream only |
| terminal | 8.1.1 | 27.0-9 |  |
| stylesheet | 8.2.2 | 27.0-1 |  |
| icons | 9.0.0 | 27.0-4 |  |
| sound-theme | 1.1.0 | 27.0-1 |  |
| wallpapers | 8.0.0 | 27.0-1 |  |
| default-settings | 8.1.1 | 27.0-6 |  |
| pantheon-agent-polkit | 8.1.0 | 27.0-5 |  |
| portals | 8.3.0 | 27.0-12 | adds `pantheon-portals.conf` (xdg-desktop-portal routing for Pantheon), an InputCapture backend, a GlobalShortcuts backend, a RemoteDesktop backend with clipboard sharing, "Always allow" for screen sharing and remote control, ScreenCast version 6 and a Print backend (used instead of xdg-desktop-portal-gtk's, which stops printing after a cancelled dialog); downstream only |
| notifications | 8.1.2 | 27.0-2 |  |
| quick-settings | 1.4.0 | 27.0-9 | upstream `main` + no DisplayManager user switching/guest (greetd is single-session), a screen sharing indicator; downstream only |
| onboarding | 8.1.0 | 27.0-7 |  |
| feedback | 9.0.0 | 27.0-3 | upstream `main` (elementary OS 9 development branch; Wayland-era); Oculus bug-report routing to the central tracker, Oculus app list, `com.oculusdesktop.feedback` ID; downstream only |
| panel-bluetooth | 9.0.0 | 27.0-2 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| panel-datetime | 9.0.0 | 27.0-3 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| panel-keyboard | 9.0.0 | 27.0-3 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| panel-network | 9.0.0 | 27.0-7 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| panel-nightlight | 9.0.0 | 27.0-2 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| panel-notifications | 9.0.0 | 27.0-5 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| panel-power | 8.0.2 | 27.0-5 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| panel-sni | 0.1.1 | 0.1.1 | Oculus-original StatusNotifierItem tray for Wingpanel (no upstream elementary repo); downstream only |
| panel-sound | 9.0.0 | 27.0-5 | upstream `main` (elementary OS 9 development branch; Wayland-era) |
| settings-desktop | 9.0.0 | 27.0-4 | Window Controls selector |
| settings-display | 9.0.0 | 27.0-6 | Variable refresh rate setting |
| settings-network | 8.2.0 | 27.0-6 |  |
| settings-sound | 8.0.3 | 27.0-2 |  |
| settings-system | 8.2.3 | 27.0-9 | About page shows booted bootc image/version/digest, "Restart to Apply Update", and "Roll Back Previous Update" (`pkexec bootc rollback`); no PackageKit; downstream only (elementary does not take AI-assisted patches) |
| settings-useraccounts | 9.0.0 | 27.0-8 | guest session UI and `guest-session-toggle` CLI removed (the greeter has no guest session); downstream only |
| settings-power | 9.0.0 | 27.0-6 | brightness via `com.oculusdesktop.gala.BrightnessManager` (gsd dropped `Power.Screen`); gsd GSettings keys guarded; requires oculus-gala |
| settings-security-privacy | 8.0.3 | 27.0-10 | firewall panel talks to firewalld over D-Bus instead of ufw (zones, services, priority); Remote Control page; downstream only |
| settings-locale | 8.0.4 | 27.0-3 | no runtime package installs (read-only `/usr`); uses locale1 + AccountsService against langpacks baked into the image; downstream only |
| settings-datetime | 9.0.0 | 27.0-4 | systemd-timedated + chronyd; NTP sync state; downstream only |
| settings-keyboard | 9.0.0 | 27.0-10 |  |
| settings-applications | 8.3.1 | 27.0-10 |  |
| settings-bluetooth | 8.0.1 | 27.0-1 |  |
| settings-mouse-touchpad | 9.0.0 | 27.0-3 |  |
| settings-screentime-limits | 8.0.2 | 27.0-6 | upstream `main` (renamed from switchboard-plug-parental-controls) + downstream patches on `oculus/bootc`: all limits via malcontent (session limits, app filter, web filter; single daily window), no daemon, no `/etc` or `/usr` writes; downstream only (elementary does not take AI-assisted patches) |
| appcenter | 8.5.0 | 27.0-13 | Software: upstream `main` + `oculus/flatpak-only`; Flatpak-only, Oculus remote default, never touches host RPMs |
| installer | 9.0.0 | 27.0-10 | upstream `main` + `oculus/bootc`: distinst replaced by a Fedora bootc backend (LUKS2; network install: pulls the release stream image, then `bootc install to-filesystem`); Live ISO only, not in os-image; downstream only (elementary does not take AI-assisted patches) |
| initial-setup | 8.0.1 | 27.0-7 | upstream `main` + `oculus/homed`: first-boot user creation with systemd-homed via a pkexec root helper; downstream only (elementary does not take AI-assisted patches) |
| sideload | 6.3.1 | 27.0-3 | upstream `main` (6.3.1, no patches yet); handles `.flatpakref`/`.flatpak` files; installs into Flatpak installations only (`/var`, `~`), so read-only `/usr` is unaffected; downstream only (elementary does not take AI-assisted patches) |
| settings-notifications | 8.0.1 | 27.0-3 | upstream `main`, no patches; downstream only (elementary does not take AI-assisted patches) |
| settings-onlineaccounts | 8.0.2 | 27.0-2 | upstream `main`; CalDAV/IMAP only upstream. `oculus/goa`: Google and Microsoft entries in Add Account, run through Fedora gnome-online-accounts (libgoa-backend dialog parented on the Switchboard window; GOA-backed rows edit/remove via GOA); pinned to the Fedora GOA version (unstable API); downstream only (elementary does not take AI-assisted patches) |
| settings-printers | 8.0.2 | 27.0-1 | upstream `main`, no patches; needs cups + cups-pk-helper (polkit-gated); downstream only (elementary does not take AI-assisted patches) |
| settings-sharing | 8.0.3 | 27.0-3 | upstream `main`; per-user rygel (DLNA). `oculus/rygel-fixed-port`: rygel HTTP port pinned to 8200 (reachable in the FedoraWorkstation firewall zone, no firewall helper); Remote Desktop page (RDP sharing of the session); downstream only (elementary does not take AI-assisted patches) |
| settings-wacom | 9.0.0 | 27.0-2 | upstream `main`, no patches; needs libwacom; downstream only (elementary does not take AI-assisted patches) |
| settings-gamepad | 27.0 | 27.0-2 | Oculus Desktop's own Game Controllers plug (not a fork; `oculus-desktop/oculus-settings-gamepad`): libmanette device list, live input diagram, rumble test; hand-written spec; see `docs/adr/0013-game-controllers.md` |
| monitor | 8.0.1 | 27.0-2 | System Monitor with its Wingpanel indicator and Intel, AMD and NVIDIA GPU stats (NVML, loaded at runtime), with per-process GPU usage: upstream `main`, no patches; downstream only (elementary does not take AI-assisted patches) |
| contractor | 9.0.0 | 27.0-5 | desktop-wide extension service (Files/Open With actions): upstream `master`, no patches; downstream only (elementary does not take AI-assisted patches) |
| shortcut-overlay | 8.1.0 | 27.0-4 | OS-wide keyboard shortcut overlay (granite 9, pantheon-wayland): upstream `main`, no patches; downstream only (elementary does not take AI-assisted patches) |
| gnome-online-accounts | 3.58.1 | 3.58.1-4.oculus1 | patched rebuild of Fedora's package (`specs/oculus-gnome-online-accounts`, REBUILD): `-Dgoogle_files=true` so the Google provider requests the Drive scope (GNOME client ID, consent verified) and exposes `org.gnome.OnlineAccounts.Files` (`google-drive://`); mounted by the gvfs rebuild below; drop when Fedora enables it |
| gvfs | 1.62.0 | 1.62.0-4.oculus1 | patched rebuild of Fedora's package (`specs/oculus-gvfs`, REBUILD): new Google Drive backend (`gvfsd-google`, `google-drive://`) on the Drive v3 REST API (libsoup + json-glib, token from GOA) replacing the libgdata one Fedora dropped; ships in `gvfs-goa`; read/write/trash/move/rename, ranged reads, resumable uploads, Docs/Sheets/Slides exported read-only as docx/xlsx/pptx; no server-side copy, no Shared with me; drop when upstream/Fedora provides a Drive backend |
| activity | | 27.0-1 | the activity history: what was watched, visited and opened, per account; replaces Zeitgeist; our own component |
| family | | 27.0-8 | parental controls across devices: links a parent's computer to a child's over Tailscale; downstream only |
| app-services | | 27.0-7 | services and root actions that Flatpaks from the Oculus remote ship; downstream only |
| android | | 27.0-6 | Android apps: the session bridge, the device manager for parental controls and the NVIDIA setup (`oculus-desktop/oculus-android`); the app is a Flatpak with its own setup service; downstream only |
| waydroid | 1.6.3 | 1.6.3-4.oculus1 | patched rebuild of Fedora's package (`specs/oculus-waydroid`, REBUILD): applies parental controls to Android apps, hardens the container and can render on NVIDIA; os-image takes it with `dnf upgrade` |
| lighting | | 27.0-7 | RGB lighting control: service, music listener and Lighting settings plug (`oculus-desktop/oculus-lighting`); the app is a Flatpak; see `docs/adr/0022-rgb-lighting.md`. Downstream only |
| audio-network | | 27.0-2 | Share audio between your own devices over the tailnet: session service `com.oculusdesktop.AudioNetwork1` (`oculus-desktop/oculus-audio-network`); the Network tab is in Sound settings; see `docs/adr/0027-network-audio.md`. Downstream only |
| settings-disks | | 27.0-7 | Disks page for System Settings: drives, partitions, health and encryption (`oculus-desktop/oculus-settings-disks`); see `docs/adr/0025-disks.md`. Downstream only |
| openrgb | | 1.1-1.oculus1 | patched rebuild ahead of Fedora (not a fork): runs unprivileged on a Unix socket, i2c detection switch; vendored source |
| git-credential-manager | | 3.0.2-2.oculus1 | upstream's release build, repacked (not a fork); follows upstream releases |
| accountsservice | 26.27.3 | 26.27.3-2.oculus1 | patched rebuild of Fedora's package (`specs/oculus-accountsservice`, REBUILD, FEDORA: follows Fedora 45 updates by itself): homed users are listed on systems with 50 or more local accounts (the limit counted system accounts, so homed users vanished from the daemon), and parental controls of homed users are written in bundles (one record update per change instead of two per property; systemd-homed allows 30 a minute, so saving screen time limits failed partway); drop if upstream fixes both |
| malcontent | 0.14.0 | 0.14.0-8.oculus1 | patched rebuild of Fedora's package (`specs/oculus-malcontent`, REBUILD): web filter block and allow entries also cover subdomains (upstream matches exact names, so `www.` got through), and safe search no longer replaces a block entry; the Oculus Flatpak runtime ships the same NSS module; drop if upstream adopts subdomain matching |
| flatpak | 1.18.6 | 1.19.0^really1.18.6-1.oculus1 | patched rebuild of Fedora's package (`specs/oculus-flatpak`, REBUILD): every sandbox with network access gets the host's malcontent NSS module and filter lists, so a child cannot switch website filtering off with an override; upstream's flatpak/flatpak#6436, closed unmerged; drop if upstream filters sandboxes itself |
| xdg-dbus-proxy | 0.1.9 | 0.1.10^really0.1.9-1.oculus1 | patched rebuild of Fedora's package (`specs/oculus-xdg-dbus-proxy`, REBUILD): `--ask` lets an app service's proxy refuse every caller but the service's own app (`docs/adr/0031`). os-image takes it with `dnf upgrade`; drop if upstream can filter incoming calls |
| gnome-remote-desktop | 51.0 | 51.0-2.oculus1 | patched rebuild of Fedora's package (`specs/oculus-gnome-remote-desktop`, REBUILD): screen-sharing RDP clients are reported to Gala (which locks the session), get the clipboard only while it is unlocked, and are accepted from local networks and Tailscale only; VNC off; needs the Gala that offers `RemoteAccess.SetRemoteDesktopClient` |
| gnome-settings-daemon | 51.1 | 51.1-2.oculus1 | patched rebuild of Fedora's package (`specs/oculus-gnome-settings-daemon`, REBUILD): gsd-power no longer blocks logind's lid handling with an external monitor unless `HandleLidSwitchDocked` is `ignore`, so Power settings can set it. os-image takes it with `dnf upgrade`; rebase when Fedora updates the package |

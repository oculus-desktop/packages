# Pantheon components

Forks of [elementary](https://github.com/elementary) repos under `oculus-desktop/oculus-<name>`, packaged by `specs/oculus-<name>/`. Build order: `build-order.txt`. `components.tsv`: name, upstream version, fork tag (if different). All build in Fedora 45 via `scripts/local-build.sh`.

| Component | Upstream release | Built from | Notes |
|---|---|---|---|
| granite | 7.8.1 | 7.8.1 |  |
| pantheon-wayland | 1.1.0 | 1.1.0 |  |
| gala | 8.6.2 | 8.6.2-oculus.1 | upstream `main` (release tag does not build on Fedora 45: mutter 51 / wingpanel-9 / libecal 2.0) |
| wingpanel | 8.0.4 | 8.0.4-oculus.7 | upstream `main` + downstream patches on branch `oculus/mutter-51` (mutter 51 vapi, Clutter API changes); downstream only (elementary does not take AI-assisted patches); drop when upstream supports mutter 51 |
| dock | 8.3.3 | 8.3.3 |  |
| greeter | 8.1.2 | 8.1.2-oculus.1 | upstream `main` (release tag does not build on Fedora 45: mutter 51 / wingpanel-9 / libecal 2.0) |
| session-settings | 8.1.0 | 8.1.0-oculus.1 | upstream `main` (release tag does not build on Fedora 45: mutter 51 / wingpanel-9 / libecal 2.0) |
| settings-daemon | 8.5.0 | 8.5.0 |  |
| settings | 8.0.3 | 8.0.3 |  |
| applications-menu | 8.0.4 | 8.0.4-oculus.1 | upstream `main` (release tag does not build on Fedora 45: mutter 51 / wingpanel-9 / libecal 2.0) |
| files | 7.3.3 | 7.3.3 |  |
| terminal | 8.1.0 | 8.1.0 |  |
| stylesheet | 8.2.2 | 8.2.2 |  |
| icons | 9.0.0 | 9.0.0 |  |
| sound-theme | 1.1.0 | 1.1.0 |  |
| wallpapers | 8.0.0 | 8.0.0 |  |
| default-settings | 8.1.1 | 8.1.1 |  |
| pantheon-agent-polkit | 8.1.0 | 8.1.0 |  |
| portals | 8.2.0 | 8.2.0 |  |
| notifications | 8.1.2 | 8.1.2 |  |
| quick-settings | 1.4.0 | 1.4.0-oculus.1 | upstream `main` (release tag does not build on Fedora 45: mutter 51 / wingpanel-9 / libecal 2.0) |
| onboarding | 8.1.0 | 8.1.0 |  |
| panel-bluetooth | 8.0.0 | 8.0.0-oculus.1 | upstream `main` (release tag does not build on Fedora 45: mutter 51 / wingpanel-9 / libecal 2.0) |
| panel-datetime | 2.4.2 | 2.4.2-oculus.1 | upstream `main` (release tag does not build on Fedora 45: mutter 51 / wingpanel-9 / libecal 2.0) |
| panel-keyboard | 2.4.2 | 2.4.2-oculus.1 | upstream `main` (release tag does not build on Fedora 45: mutter 51 / wingpanel-9 / libecal 2.0) |
| panel-network | 8.0.1 | 8.0.1-oculus.1 | upstream `main` (release tag does not build on Fedora 45: mutter 51 / wingpanel-9 / libecal 2.0) |
| panel-nightlight | 2.1.3 | 2.1.3-oculus.1 | upstream `main` (release tag does not build on Fedora 45: mutter 51 / wingpanel-9 / libecal 2.0) |
| panel-notifications | 7.1.1 | 7.1.1-oculus.1 | upstream `main` (release tag does not build on Fedora 45: mutter 51 / wingpanel-9 / libecal 2.0) |
| panel-power | 8.0.2 | 8.0.2-oculus.1 | upstream `main` (release tag does not build on Fedora 45: mutter 51 / wingpanel-9 / libecal 2.0) |
| panel-sound | 8.0.3 | 8.0.3-oculus.1 | upstream `main` (release tag does not build on Fedora 45: mutter 51 / wingpanel-9 / libecal 2.0) |
| settings-desktop | 8.3.0 | 8.3.0 |  |
| settings-display | 8.0.3 | 8.0.3 |  |
| settings-network | 8.2.0 | 8.2.0 |  |
| settings-sound | 8.0.3 | 8.0.3 |  |
| settings-system | 8.2.3 | 8.2.3 |  |
| settings-useraccounts | 8.0.1 | 8.0.1 |  |
| settings-power | 8.1.0 | 8.1.0 |  |
| settings-keyboard | 8.1.1 | 8.1.1 |  |
| settings-applications | 8.3.0 | 8.3.0 |  |
| settings-bluetooth | 8.0.2 | 8.0.2 |  |
| settings-mouse-touchpad | 8.1.0 | 8.1.0 |  |

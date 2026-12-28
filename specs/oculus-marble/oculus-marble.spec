# Marble: the Oculus widgets and model-service client that apps share (ADR 0041). One source, a package per Granite
# major and a toolkit-free core under all of them: Granite 6 (GTK 3: Mail, Files), Granite 7 (GTK 4: Terminal, Code,
# Stamp) and Granite 9 (GTK 4).
Name:           oculus-marble
Version:        27.0
Release:        20%{?dist}
Summary:        Oculus Desktop shared widgets and model service client
License:        LGPL-3.0-or-later
URL:            https://github.com/oculus-desktop/oculus-marble
Source0:        %{url}/archive/refs/tags/27.0-20.tar.gz#/oculus-marble-27.0-20.tar.gz

BuildRequires:  meson
BuildRequires:  gcc
BuildRequires:  vala
BuildRequires:  gobject-introspection-devel
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(gio-unix-2.0)
BuildRequires:  pkgconfig(libsoup-3.0)
BuildRequires:  pkgconfig(json-glib-1.0)
BuildRequires:  pkgconfig(gee-0.8)
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(gtk4-wayland)
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(wayland-scanner)
BuildRequires:  pkgconfig(gtk+-3.0)
BuildRequires:  pkgconfig(granite)
BuildRequires:  pkgconfig(granite-7)
BuildRequires:  pkgconfig(granite-9)
BuildRequires:  pkgconfig(libadwaita-1)

%description
Marble carries what Oculus Desktop apps share and Granite does not: the Ask panel for AI help, and the client for the
desktop's model service. This source package builds oculus-marble-core (no toolkit), oculus-marble6 (Granite 6, GTK 3),
oculus-marble7 (Granite 7, GTK 4) and oculus-marble9 (Granite 9, GTK 4).

%package -n oculus-marble-core
Summary:        Oculus Marble model service client

%description -n oculus-marble-core
A client for oculus-models, the desktop's model service: which chat model to ask, an answer that arrives in pieces,
and where the model runs. It speaks to a private socket in the user's runtime directory and nothing else.

%package -n oculus-marble-core-devel
Summary:        Development files for oculus-marble-core
Requires:       oculus-marble-core%{?_isa} = %{version}-%{release}

%description -n oculus-marble-core-devel
Headers, pkg-config and Vala files for building against oculus-marble-core.

%package -n oculus-marble6
Summary:        Oculus Marble widgets for Granite 6
Requires:       oculus-marble-core%{?_isa} = %{version}-%{release}

%description -n oculus-marble6
The Ask panel and other shared Oculus widgets, for GTK 3 apps that use Granite 6 (Mail, Files).

%package -n oculus-marble6-devel
Summary:        Development files for oculus-marble6
Requires:       oculus-marble6%{?_isa} = %{version}-%{release}
Requires:       oculus-marble-core-devel%{?_isa} = %{version}-%{release}

%description -n oculus-marble6-devel
Headers, pkg-config and Vala files for building against oculus-marble6.

%package -n oculus-marble7
Summary:        Oculus Marble widgets for Granite 7
Requires:       oculus-marble-core%{?_isa} = %{version}-%{release}

%description -n oculus-marble7
The Ask panel and other shared Oculus widgets, for GTK 4 apps that use Granite 7.

%package -n oculus-marble7-devel
Summary:        Development files for oculus-marble7
Requires:       oculus-marble7%{?_isa} = %{version}-%{release}
Requires:       oculus-marble-core-devel%{?_isa} = %{version}-%{release}

%description -n oculus-marble7-devel
Headers, pkg-config and Vala files for building against oculus-marble7.

%package -n oculus-marble9
Summary:        Oculus Marble widgets for Granite 9
Requires:       oculus-marble-core%{?_isa} = %{version}-%{release}

%description -n oculus-marble9
The Ask panel and other shared Oculus widgets, for GTK 4 apps that use Granite 9.

%package -n oculus-marble9-devel
Summary:        Development files for oculus-marble9
Requires:       oculus-marble9%{?_isa} = %{version}-%{release}
Requires:       oculus-marble-core-devel%{?_isa} = %{version}-%{release}

%description -n oculus-marble9-devel
Headers, pkg-config and Vala files for building against oculus-marble9.

%prep
%autosetup -n oculus-marble-27.0-20

%build
%meson -Dgranite=6,7,9
%meson_build

%install
%meson_install
# the Vala dependency list of marble-core-1.vapi (its API uses Json and Soup), so consumers need no --pkg for them
printf 'glib-2.0\ngio-2.0\ngio-unix-2.0\nlibsoup-3.0\njson-glib-1.0\n' > %{buildroot}%{_datadir}/vala/vapi/marble-core-1.deps
# the ai-ask icons, from 27.0-7 (listed this way so an older tag still builds)
(cd %{buildroot} && find . -path '*/actions/ai-ask*.svg' | sed 's/^\.//') > ai-ask.files

%check
%meson_test

%files -n oculus-marble-core -f ai-ask.files
%license LICENSE
%doc README.md
%{_libdir}/libmarble-core-1.so.*

%files -n oculus-marble-core-devel
# the lint every app runs as a meson test (check-no-app-actions) and its own test
%{_bindir}/check-no-app-actions
%{_bindir}/marble-lint-test
%{_includedir}/marble-core-1/
%{_libdir}/libmarble-core-1.so
%{_libdir}/pkgconfig/marble-core-1.pc
%{_datadir}/vala/vapi/marble-core-1.vapi
%{_datadir}/vala/vapi/marble-core-1.deps
%{_datadir}/gir-1.0/MarbleCore-1.gir

%files -n oculus-marble6
%license LICENSE
%{_libdir}/libmarble-6.so.*

%files -n oculus-marble6-devel
%{_includedir}/marble-6/
%{_libdir}/libmarble-6.so
%{_libdir}/pkgconfig/marble-6.pc
# the vapi and, from 27.0-6, its .deps
%{_datadir}/vala/vapi/marble-6.*

%files -n oculus-marble7
%license LICENSE
%{_libdir}/libmarble-7.so.*

%files -n oculus-marble7-devel
%{_includedir}/marble-7/
%{_libdir}/libmarble-7.so
%{_libdir}/pkgconfig/marble-7.pc
# the vapi and, from 27.0-6, its .deps
%{_datadir}/vala/vapi/marble-7.*

%files -n oculus-marble9
%license LICENSE
%{_libdir}/libmarble-9.so.*

%files -n oculus-marble9-devel
%{_includedir}/marble-9/
%{_libdir}/libmarble-9.so
%{_libdir}/pkgconfig/marble-9.pc
# the vapi and, from 27.0-6, its .deps
%{_datadir}/vala/vapi/marble-9.*

%changelog
* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-20
- fix: tabs keep their close button on the window's side, with room around it

* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-19
- fix: a single click on a folder's icon opens it in the icon view
- Tab bar: a lined bar's close button follows the window's, and Tokyo colours the disabled end button

* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-18
- fix: free a window closed while its navigation bar is being edited

* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-17
- fix: take the rename field away only once GTK has moved the keyboard
- Merge branch 'main' of github.com:oculus-desktop/oculus-marble into feat/file-views
- fix: file views define the colours they name on a plain GTK theme
- Marble file views: follow the Tokyo desktop theme
- Merge remote-tracking branch 'origin/main' of /var/home/justin/Sources/oculus-desktop/oculus-marble into feat/file-views
- Marble file views: rubberband from a row, crumbs-only bar, filled compact grid
- More of the theme's lists and grids: tooltips, row menus, pixel fixes
- Options for an app that keeps the theme's look in the file views
- Match the browser's bar and tabs to the desktop theme pixel for pixel
- NavigationBar: a flat browser look and the hooks a browser needs; a lined tab style
- follow_window_controls: allow one header at a time
- Merge branch 'main' into feat/file-views
- Files views: grey grid selection after a click; lay view text out with hinted metrics
- Files views: dark colours, dark breadcrumb chevrons, trim padded column texts
- fix: list columns narrow again when a text gets shorter
- feat: drag refusal, pinned items and quiet selection in SourceList; double-click to open, sort and selection reports
- feat: ask drops, drop positions, expansion reports and a folders-first choice in the file views
- feat: NavigationBar.fill_header, for a file manager's path bar
- fix: the navigation bar's width in a header, centred or grown toward the start as the reference's
- fix: the navigation bar as the desktop theme draws it, in the system's accent

* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-16
- fix: let the theme draw the chosen settings tab

* Sun Dec 27 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-15
- fix: under Tokyo nothing casts a shadow, and focus is drawn as Omarchy draws it
- fix: Tokyo is flat, with no bevels or shadows on its controls
- feat: Marble.DesktopTheme, the chosen desktop theme for colours an app draws itself

* Sun Dec 27 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-14
- feat: Marble flat page, sidebar and layout widgets that themes can turn to glass

* Sun Dec 27 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-13
- fix: keep a header menu's headings readable under Stained Glass

* Sun Dec 27 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-12
- feat: Marble.Contractor, the system's file actions with their submenus

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-11
- feat: coloured header bars (Marble.Brand) that ask the shell for readable text

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-10
- feat: ask for JSON by schema, pick the best chat model, flush source list items

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-9
- test: a window fixture for the ask finalize cases

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-8
- test: use the GTestUtils assertions instead of plain assert()

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-7
- feat: ai-ask, a shared icon for Ask buttons

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-6
- build: ship a .deps file with each vapi

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-5
- ci: release a package when main is green
- ci: run tests on pushes to main and pull requests

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-4
- Marble.StackSwitcher, and a SettingsView that works inside a settings plug

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-3
- Marble.SettingsView: settings pages with accent tabs and search, used by Oculus Web

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-2
- A source list can open an item's menu without selecting the item

* Fri Dec 25 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-1
- Versioned with the platform from now on. Marble.SourceList, the source list Code and Mail share, for GTK 4

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 1.6.0-1
- A short-summary model can be picked (neural processor first), and a request can turn reasoning off and cap the answer

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 1.5.1-1
- Free the Ask panel, its model switcher and its cards once an app discards them

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 1.5.0-1
- Apps may allow longer tool runs; keep a model's reasoning between tool steps

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 1.4.4-1
- The Ask panel asks the model service for nothing while AI is turned off

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 1.4.3-1
- InstallWatch and InstallView follow a model install that runs in the service, and a model that is installing is no longer reported as not installed

* Thu Dec 24 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 1.4.2-1
- Tool packs for page, terminal, files, settings and create; the no-app-actions lint ships in the devel package so apps can run it

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 1.4.0-1
- Model switcher and consent sheet in the Ask panel; requests tell the service who asks, what was agreed and when content is private

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 1.3.0-1
- Tools for AI actions: tiers, permissions, packs and tool cards in the Ask panel; accepted () stays for apps that are not migrated yet

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 1.2.4-1
- The Ask panel hides while Family's AI lock holds the account's AI features back

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 1.2.3-1
- The models client says when a completion ran out of tokens (complete_marked)

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 1.2.2-1
- The Ask panel says when the model is small, and no longer lets a closed pane take width from its window

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 1.2.1-1
- The prompts that point to the page call it AI Settings

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 1.2.0-1
- ModelsClient: find_completion_model and complete (fill-in-the-middle) for inline code completions

* Wed Dec 23 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 1.1.0-1
- AiGate: apps hide every AI feature when AI is turned off (com.oculusdesktop.ai); AskPanel follows it
- ModelsClient: is_enabled and is_turned_off

* Tue Dec 22 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 1.0.0-1
- First package: the model service client and the Ask panel for Granite 9

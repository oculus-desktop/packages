# The GNOME release this is built from: what packages that ask for gnome-online-accounts are answered with
%global upstream_version 3.58.1
%global gnome_major_minor_version 3.58
%global gettext_version 0.22
%global glib2_version 2.78.3
%global gtk4_version 4.15.2
%global libadwaita_version 1.6~beta
%global libsoup_version 3.0

Name:		oculus-online-accounts
Version:        27.0
Release:	4%{?dist}
Summary:	Online Accounts (Oculus Desktop, from GNOME Online Accounts)

# Sources are LGPL-2.0-or-later, icons are CC-BY-SA-4.0.
License:	LGPL-2.0-or-later AND CC-BY-SA-4.0
URL:		https://github.com/oculus-desktop/oculus-online-accounts
Source0:	%{url}/archive/refs/tags/27.0-4.tar.gz#/oculus-online-accounts-27.0-4.tar.gz

# It takes the place of Fedora's packages, under the names other packages ask for
Provides:	gnome-online-accounts = %{upstream_version}-%{release}
Provides:	gnome-online-accounts%{?_isa} = %{upstream_version}-%{release}
Obsoletes:	gnome-online-accounts < 3.59

BuildRequires:	meson
BuildRequires:	gcc
BuildRequires:	vala
BuildRequires:	pkgconfig(gio-unix-2.0)
BuildRequires:	pkgconfig(gnutls)
BuildRequires:	pkgconfig(webkitgtk-6.0)
BuildRequires:	pkgconfig(dbus-1)
BuildRequires:	pkgconfig(gcr-4)
BuildRequires:	pkgconfig(gio-2.0) >= %{glib2_version}
BuildRequires:	pkgconfig(glib-2.0) >= %{glib2_version}
BuildRequires:	pkgconfig(gobject-2.0) >= %{glib2_version}
BuildRequires:	pkgconfig(gobject-introspection-1.0)
BuildRequires:	pkgconfig(krb5)
BuildRequires:	pkgconfig(libadwaita-1) >= %{libadwaita_version}
BuildRequires:	pkgconfig(libkeyutils)
BuildRequires:	docbook-style-xsl
BuildRequires:	gettext >= %{gettext_version}
BuildRequires:	/usr/bin/desktop-file-validate
%if !0%{?flatpak}
BuildRequires:	/usr/bin/gi-docgen
BuildRequires:	/usr/bin/xsltproc
BuildRequires:	pkgconfig(gtk4) >= %{gtk4_version}
BuildRequires:	pkgconfig(json-glib-1.0)
BuildRequires:	pkgconfig(libsecret-1)
BuildRequires:	pkgconfig(libsoup-3.0) >= %{libsoup_version}
BuildRequires:	pkgconfig(rest-1.0)
BuildRequires:	pkgconfig(libxml-2.0)
%endif

Requires:	%{name}-libs%{?_isa} = %{version}-%{release}
%if !0%{?flatpak}
Requires:	gvfs-goa
Recommends:	evolution-ews-core
%endif

%description
GNOME Online Accounts provides interfaces so that applications and libraries
in GNOME can access the user's online accounts. It has providers for Google,
Nextcloud, Flickr, Foursquare, Microsoft Account, Microsoft Exchange, Fedora,
IMAP/SMTP and Kerberos.

%package libs
Summary:	Libraries for %{name}
Provides:	gnome-online-accounts-libs = %{upstream_version}-%{release}
Provides:	gnome-online-accounts-libs%{?_isa} = %{upstream_version}-%{release}
Obsoletes:	gnome-online-accounts-libs < 3.59

Requires:	glib2%{?_isa} >= %{glib2_version}
%if !0%{?flatpak}
Requires:	gtk4%{?_isa} >= %{gtk4_version}
Requires:	libadwaita%{?_isa} >= %{libadwaita_version}
Requires:	libsoup3%{?_isa} >= %{libsoup_version}
%endif

%description libs
This package contains the libraries for GNOME Online Accounts. It is separated
from the main package to avoid build-time dependency loops.

%package devel
Summary:	Development files for %{name}
Provides:	gnome-online-accounts-devel = %{upstream_version}-%{release}
Provides:	gnome-online-accounts-devel%{?_isa} = %{upstream_version}-%{release}
Obsoletes:	gnome-online-accounts-devel < 3.59
Requires:	%{name}-libs%{?_isa} = %{version}-%{release}

%description devel
The %{name}-devel package contains libraries and header files for
developing applications that use %{name}.

%prep
%autosetup -n oculus-online-accounts-27.0-4

%build
%meson \
%if 0%{?flatpak}
  -Dgoabackend=false \
  -Ddocumentation=false \
  -Dman=false \
%else
  -Dfedora=true \
%endif
  -Dgoogle_files=true \
  %{nil}

%meson_build

%install
%meson_install

# The translations keep GNOME's domain
%find_lang gnome-online-accounts

%check
%if !0%{?flatpak}
desktop-file-validate %{buildroot}/%{_datadir}/applications/org.gnome.OnlineAccounts.OAuth2.desktop
%endif

%files -f gnome-online-accounts.lang
%license COPYING
%doc NEWS README.md
%if !0%{?flatpak}
%{_mandir}/man8/goa-daemon.8*
%{_prefix}/libexec/goa-daemon
%{_prefix}/libexec/goa-identity-service
%{_prefix}/libexec/goa-oauth2-handler
%{_prefix}/libexec/goa-oculus-approval
%{_datadir}/applications/org.gnome.OnlineAccounts.OAuth2.desktop
%{_datadir}/dbus-1/services/org.gnome.OnlineAccounts.service
%{_datadir}/dbus-1/services/org.gnome.Identity.service
#%%{_datadir}/glib-2.0/schemas/org.gnome.online-accounts.gschema.xml
%{_datadir}/icons/hicolor/*/apps/goa-*.svg
%endif
%{_datadir}/applications/org.gnome.goa-daemon.desktop
%{_datadir}/icons/hicolor/*/apps/org.gnome.goa-daemon-symbolic.svg


%files libs
%dir %{_libdir}/girepository-1.0
%{_libdir}/girepository-1.0/Goa-1.0.typelib
%{_libdir}/libgoa-1.0.so.0
%{_libdir}/libgoa-1.0.so.0.0.0
%if !0%{?flatpak}
%{_libdir}/libgoa-backend-1.0.so.2
%{_libdir}/libgoa-backend-1.0.so.2.0.0
%dir %{_libdir}/goa-1.0
%endif

%files devel
%{_includedir}/goa-1.0/
%{_libdir}/libgoa-1.0.so
%dir %{_datadir}/gir-1.0
%{_datadir}/gir-1.0/Goa-1.0.gir
%{_libdir}/pkgconfig/goa-1.0.pc
%if !0%{?flatpak}
%{_libdir}/libgoa-backend-1.0.so
%{_libdir}/pkgconfig/goa-backend-1.0.pc
%{_docdir}/gnome-online-accounts/Goa-1.0/
%endif
%{_libdir}/goa-1.0/include
%{_datadir}/vala/

%changelog
* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-4
- Keep the RPM spec beside the source

* Mon Dec 28 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-3
- chore: merge upstream GNOME/gnome-online-accounts (102db977)
- Update Latvian translation

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-2
- chore: merge upstream GNOME/gnome-online-accounts (40babfd5)
- Update Azerbaijani translation
- Update Slovak translation
- Update Slovak translation
- Update Catalan (Valencian) translation
- Update Catalan (Valencian) translation
- Update Catalan (Valencian) translation
- Update Indonesian translation
- Add Maori translation
- Add Azerbaijani translation
- Update Chinese (Taiwan) translation
- Replace some obsolete wiki.gnome.org URIs
- Update Karbi translation
- Update Finnish translation
- Update Chinese (China) translation
- Update Italian translation
- Update Belarusian translation
- Add Norwegian Nynorsk translation
- Update Thai translation
- Add Lao translation

* Sat Dec 26 2026 Oculus Desktop <noreply@oculus-desktop.invalid> - 27.0-1
- Oculus Desktop's own version of GNOME Online Accounts 3.58.1, replacing the rebuild: Oculus Desktop accounts, which give
  each app a token of its own

# Built with cargo against crates.io rather than Fedora's rust-* packages, which
# do not carry all of its dependencies, so the build needs network access.
%global debug_package %{nil}

# Release stays below 1 so a Fedora package, should one appear, replaces this.
Name:           automatic-timezoned
Version:        2.0.177
Release:        0.1%{?dist}
Summary:        Daemon that sets the system timezone from GeoClue's location
License:        GPL-3.0-only
URL:            https://github.com/maxbrunet/automatic-timezoned
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:  cargo
BuildRequires:  gcc
BuildRequires:  rust
BuildRequires:  systemd-rpm-macros

Requires:       geoclue2
Requires:       polkit
Requires:       systemd

%description
Follows the location GeoClue reports, looks up the timezone at that point in
the tzf-rs boundary data it bundles, and sets it through systemd-timedated.
The service is not enabled on install.

GeoClue refuses clients that have no agent running for their user while its
agent whitelist names any, and Fedora's does. A system service has no agent,
so for this to work the whitelist must be emptied, for example with a file in
/etc/geoclue/conf.d holding "[agent]" and "whitelist=".

%prep
%autosetup

%build
cargo build --release --locked

%install
install -Dm0755 target/release/%{name} %{buildroot}%{_bindir}/%{name}

# The service runs as its own user, which the polkit rule lets set the timezone
# and the GeoClue entry lets ask for the location without an agent's approval.
install -Dm0644 /dev/stdin %{buildroot}%{_sysusersdir}/%{name}.conf <<'EOF'
u %{name} - "Automatic timezone daemon" - -
EOF

install -Dm0644 /dev/stdin %{buildroot}%{_unitdir}/%{name}.service <<'EOF'
[Unit]
Description=Automatically update system timezone based on location
Requires=geoclue.service
After=geoclue.service

[Service]
User=%{name}
ExecStart=%{_bindir}/%{name}
Restart=on-failure
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectControlGroups=yes
RestrictAddressFamilies=AF_UNIX
MemoryDenyWriteExecute=yes
LockPersonality=yes

[Install]
WantedBy=multi-user.target
EOF

install -Dm0644 /dev/stdin %{buildroot}%{_datadir}/polkit-1/rules.d/50-%{name}.rules <<'EOF'
polkit.addRule(function(action, subject) {
  if (action.id == "org.freedesktop.timedate1.set-timezone" &&
      subject.user == "%{name}") {
    return polkit.Result.YES;
  }
});
EOF

install -Dm0644 /dev/stdin %{buildroot}%{_sysconfdir}/geoclue/conf.d/90-%{name}.conf <<'EOF'
[%{name}]
allowed=true
system=true
users=
EOF

%post
%systemd_post %{name}.service

%preun
%systemd_preun %{name}.service

%postun
%systemd_postun_with_restart %{name}.service

%files
%license LICENSE
%doc README.md
%{_bindir}/%{name}
%{_sysusersdir}/%{name}.conf
%{_unitdir}/%{name}.service
%{_datadir}/polkit-1/rules.d/50-%{name}.rules
%config(noreplace) %{_sysconfdir}/geoclue/conf.d/90-%{name}.conf

%changelog
* Sun Dec 13 2026 seeweedx <git.atlas138@passmail.com> - 2.0.177-0.1
- Package upstream v2.0.177

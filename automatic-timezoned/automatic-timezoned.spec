# Built with cargo against crates.io rather than Fedora's rust-* packages, which
# do not carry all of its dependencies, so the build needs network access.
%global debug_package %{nil}

# Release stays below 1 so a Fedora package, should one appear, replaces this.
Name:           automatic-timezoned
Version:        2.0.181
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
The service is enabled on install, and runs GeoClue's demo agent beside it.

%prep
%autosetup

%build
cargo build --release --locked

%install
install -Dm0755 target/release/%{name} %{buildroot}%{_bindir}/%{name}

# The service runs as its own user, which the polkit rule lets set the timezone
# and the GeoClue entry marks a system app, which needs no agent's approval.
install -Dm0644 /dev/stdin %{buildroot}%{_sysusersdir}/%{name}.conf <<'EOF'
u %{name} - "Automatic timezone daemon" - -
EOF

# GeoClue holds GetClient unanswered until an agent registers for the caller's
# user, and only takes agents its whitelist names, so a system user gets no
# location without one of its own. Fedora's whitelist names the demo agent,
# which registers over the system bus and runs without a session bus. GeoClue
# exits a minute after its last client leaves and forgets its agents, so the
# agent is bound to it and starts again with the daemon.
install -Dm0644 /dev/stdin %{buildroot}%{_unitdir}/%{name}-agent.service <<'EOF'
[Unit]
Description=GeoClue agent for automatic-timezoned
BindsTo=geoclue.service
After=geoclue.service

[Service]
User=%{name}
ExecStart=%{_libexecdir}/geoclue-2.0/demos/agent
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
RestrictAddressFamilies=AF_UNIX
EOF

install -Dm0644 /dev/stdin %{buildroot}%{_unitdir}/%{name}.service <<'EOF'
[Unit]
Description=Automatically update system timezone based on location
Requires=geoclue.service
Wants=%{name}-agent.service
After=geoclue.service %{name}-agent.service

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

# Installing the package is the choice to run it, so it starts enabled.
install -Dm0644 /dev/stdin %{buildroot}%{_presetdir}/80-%{name}.preset <<'EOF'
enable %{name}.service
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
%{_unitdir}/%{name}-agent.service
%{_presetdir}/80-%{name}.preset
%{_datadir}/polkit-1/rules.d/50-%{name}.rules
%config(noreplace) %{_sysconfdir}/geoclue/conf.d/90-%{name}.conf

%changelog
* Sun Dec 27 2026 seeweedx <git.atlas138@passmail.com> - 2.0.181-0.1
- Update to upstream v2.0.181

* Fri Dec 25 2026 seeweedx <git.atlas138@passmail.com> - 2.0.180-0.1
- Update to upstream v2.0.180

* Sat Dec 19 2026 seeweedx <git.atlas138@passmail.com> - 2.0.179-0.1
- Update to upstream v2.0.179

* Thu Dec 17 2026 seeweedx <git.atlas138@passmail.com> - 2.0.178-0.1
- Update to upstream v2.0.178

* Sun Dec 13 2026 seeweedx <git.atlas138@passmail.com> - 2.0.177-0.2
- Run GeoClue's demo agent for the service user, which GeoClue needs
- Enable the service on install

* Sun Dec 13 2026 seeweedx <git.atlas138@passmail.com> - 2.0.177-0.1
- Package upstream v2.0.177

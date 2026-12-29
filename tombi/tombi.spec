# Built with cargo against crates.io rather than Fedora's rust-* packages, which
# do not carry all of its dependencies, so the build needs network access.
%global debug_package %{nil}

# Release stays below 1 so a Fedora package, should one appear, replaces this.
Name:           tombi
Version:        1.12.11
Release:        0.1%{?dist}
Summary:        TOML formatter, linter and language server
License:        MIT
URL:            https://github.com/tombi-toml/tombi
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:  cargo
BuildRequires:  gcc
BuildRequires:  rust

%description
Tombi formats and lints TOML files and serves them to editors over the
Language Server Protocol, validating them against JSON Schemas from the
SchemaStore catalog.

%prep
%autosetup
# Upstream keeps 0.0.0-dev in Cargo.toml and stamps the release version in only
# when it builds a release, the same way its xtask set-version does here. That
# leaves Cargo.lock naming the old version for the workspace's own crates, so
# the build below cannot pass --locked; cargo rewrites only those entries and
# keeps every dependency at the version the lock file pins.
sed -i 's/^version = "0.0.0-dev"/version = "%{version}"/' Cargo.toml

%build
cargo build --release -p tombi-cli

%install
install -Dm0755 target/release/%{name} %{buildroot}%{_bindir}/%{name}
install -d %{buildroot}%{bash_completions_dir} %{buildroot}%{zsh_completions_dir} %{buildroot}%{fish_completions_dir}
target/release/%{name} completion bash > %{buildroot}%{bash_completions_dir}/%{name}
target/release/%{name} completion zsh > %{buildroot}%{zsh_completions_dir}/_%{name}
target/release/%{name} completion fish > %{buildroot}%{fish_completions_dir}/%{name}.fish

%check
# The version comes from the sed in %%prep, which a change upstream could
# silently undo; the binary follows it with its target triple in parentheses.
target/release/%{name} --version | grep -q '^%{name} %{version} '

%files
%license LICENSE
%doc README.md
%{_bindir}/%{name}
%{bash_completions_dir}/%{name}
%{zsh_completions_dir}/_%{name}
%{fish_completions_dir}/%{name}.fish

%changelog
* Tue Dec 29 2026 seeweedx <git.atlas138@passmail.com> - 1.12.11-0.1
- Update to upstream v1.12.11

* Mon Dec 28 2026 seeweedx <git.atlas138@passmail.com> - 1.12.10-0.1
- Update to upstream v1.12.10

* Sun Dec 27 2026 seeweedx <git.atlas138@passmail.com> - 1.12.8-0.1
- Update to upstream v1.12.8

* Sat Dec 26 2026 seeweedx <git.atlas138@passmail.com> - 1.12.7-0.1
- Update to upstream v1.12.7

* Fri Dec 25 2026 seeweedx <git.atlas138@passmail.com> - 1.12.6-0.1
- Update to upstream v1.12.6

* Thu Dec 24 2026 seeweedx <git.atlas138@passmail.com> - 1.12.4-0.1
- Update to upstream v1.12.4

* Wed Dec 23 2026 seeweedx <git.atlas138@passmail.com> - 1.12.2-0.1
- Update to upstream v1.12.2

* Sat Dec 19 2026 seeweedx <git.atlas138@passmail.com> - 1.12.1-0.1
- Update to upstream v1.12.1

* Tue Dec 15 2026 seeweedx <git.atlas138@passmail.com> - 1.12.0-0.1
- Package upstream v1.12.0

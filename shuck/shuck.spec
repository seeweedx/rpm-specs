# Built with cargo against crates.io rather than Fedora's rust-* packages, which
# do not carry all of its dependencies, so the build needs network access.
%global debug_package %{nil}

# Release stays below 1 so a Fedora package, should one appear, replaces this.
Name:           shuck
Version:        0.2.13
Release:        0.1%{?dist}
Summary:        Shell script linter, formatter and language server
License:        MIT
URL:            https://github.com/ewhauser/shuck
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:  cargo
BuildRequires:  gcc
BuildRequires:  rust

%description
Shuck lints and formats bash, POSIX sh, mksh and zsh scripts, and serves them
to editors over the Language Server Protocol with diagnostics, fixes, hover,
completion and formatting.

%prep
%autosetup

%build
cargo build --release --locked -p shuck-cli

%install
install -Dm0755 target/release/%{name} %{buildroot}%{_bindir}/%{name}

%check
target/release/%{name} --version | grep -q ' %{version}$'

%files
%license LICENSE
%doc README.md
%{_bindir}/%{name}

%changelog
* Wed Dec 16 2026 seeweedx <git.atlas138@passmail.com> - 0.2.13-0.1
- Package upstream v0.2.13

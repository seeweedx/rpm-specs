# Built from the vendored Go modules, with the version stamped in as the
# release builds do.
%global debug_package %{nil}

# Release stays below 1 so a Fedora package, should one appear, replaces this.
Name:           lazygit
Version:        0.69.0
Release:        0.1%{?dist}
Summary:        Simple terminal UI for git commands
License:        MIT
URL:            https://github.com/jesseduffield/lazygit
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.26

Requires:       git-core

%description
A terminal UI for git that stages hunks and lines, rebases interactively,
cherry-picks and resolves conflicts from a single screen.

%prep
%autosetup
# Fedora 44 stays on Go 1.26. lazygit and the vendored go-gh declare go 1.27
# but build and vet clean with 1.26, so lower the directives there.
%if 0%{?fedora} && 0%{?fedora} < 45
sed -i -E 's/^go 1\.27(\.[0-9]+)?$/go 1.26/' go.mod
sed -i -E 's/^(## explicit; go )1\.27(\.[0-9]+)?$/\11.26/' vendor/modules.txt
%endif

%build
go build -mod=vendor -trimpath -buildmode=pie \
    -ldflags "-X main.version=%{version} -X main.buildSource=copr" \
    -o %{name} .

%install
install -Dm0755 %{name} %{buildroot}%{_bindir}/%{name}

%files
%license LICENSE
%doc README.md
%{_bindir}/%{name}

%changelog
* Sat Dec 26 2026 seeweedx <git.atlas138@passmail.com> - 0.69.0-0.1
- Update to upstream v0.69.0

* Sat Dec 12 2026 seeweedx <git.atlas138@passmail.com> - 0.68.0-0.1
- Update to upstream v0.68.0

* Thu Dec 03 2026 seeweedx <git.atlas138@passmail.com> - 0.67.0-0.1
- Update to upstream v0.67.0

* Sun Nov 08 2026 seeweedx <git.atlas138@passmail.com> - 0.66.3-0.1
- Update to upstream v0.66.3

* Sun Nov 01 2026 seeweedx <git.atlas138@passmail.com> - 0.66.2-0.1
- Package upstream v0.66.2

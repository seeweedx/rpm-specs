# Built with Bun, which Fedora does not package, so the spec carries upstream's
# Bun release for each architecture. bun install fetches the npm dependencies
# and the build a models.dev snapshot, so the build needs network access.
#
# The result is a Bun executable, its JavaScript appended to the Bun runtime,
# which stripping would cut off, so there is no debuginfo and no strip.
%global debug_package %{nil}
%global __os_install_post %{nil}
%global _missing_build_ids_terminate_build 0

# The Bun version upstream's packageManager field names. Its build script
# refuses any older Bun, so a bump on their side fails the build here until
# this follows.
%global bun_version 1.4.4

# Release stays below 1 so a Fedora package, should one appear, replaces this.
Name:           opencode
Version:        2.7.0
Release:        0.1%{?dist}
Summary:        Open source AI coding agent for the terminal
License:        MIT
URL:            https://github.com/anomalyco/opencode
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
Source1:        https://github.com/oven-sh/bun/releases/download/bun-v%{bun_version}/bun-linux-aarch64.zip
Source2:        https://github.com/oven-sh/bun/releases/download/bun-v%{bun_version}/bun-linux-x64.zip

ExclusiveArch:  x86_64 aarch64

# node-gyp compiles the native tree-sitter grammars bun install pulls in.
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  python3
BuildRequires:  unzip

# opencode searches files with rg. The build would otherwise download a copy
# and embed it in the executable; --skip-ripgrep leaves it to use this one.
Requires:       ripgrep

%description
opencode is an AI coding agent with a terminal interface. It reads and edits
files and runs commands in a project, asking before it acts, and works with
hosted providers or any OpenAI-compatible server such as llama-server.

%prep
%autosetup
%ifarch aarch64
unzip -q %{SOURCE1}
mv bun-linux-aarch64 bun
%else
unzip -q %{SOURCE2}
mv bun-linux-x64 bun
%endif

%build
export PATH=$PWD/bun:$PATH
export HUSKY=0
bun install --frozen-lockfile
cd packages/cli
OPENCODE_VERSION=%{version} OPENCODE_CHANNEL=prod \
  bun --bun ./script/build.ts --single --skip-install --skip-ripgrep

%install
install -Dm0755 packages/cli/dist/cli-linux-*/bin/opencode \
  %{buildroot}%{_bindir}/opencode

%files
%license LICENSE
%doc README.md
%{_bindir}/opencode

%changelog
* Tue Dec 29 2026 seeweedx <git.atlas138@passmail.com> - 2.7.0-0.1
- Update to upstream v2.7.0

* Tue Dec 22 2026 seeweedx <git.atlas138@passmail.com> - 2.6.7-0.1
- Update to upstream v2.6.7

* Sun Dec 20 2026 seeweedx <git.atlas138@passmail.com> - 2.6.6-0.1
- Update to upstream v2.6.6

* Sat Dec 19 2026 seeweedx <git.atlas138@passmail.com> - 2.6.4-0.1
- Update to upstream v2.6.4

* Fri Dec 18 2026 seeweedx <git.atlas138@passmail.com> - 2.6.3-0.1
- Update to upstream v2.6.3

* Thu Dec 17 2026 seeweedx <git.atlas138@passmail.com> - 2.6.0-0.1
- Update to upstream v2.6.0

* Thu Dec 10 2026 seeweedx <git.atlas138@passmail.com> - 2.5.1-0.1
- Update to upstream v2.5.1

* Wed Dec 09 2026 seeweedx <git.atlas138@passmail.com> - 2.5.0-0.1
- Update to upstream v2.5.0

* Tue Dec 08 2026 seeweedx <git.atlas138@passmail.com> - 2.4.6-0.1
- Update to upstream v2.4.6

* Sat Dec 05 2026 seeweedx <git.atlas138@passmail.com> - 2.4.5-0.1
- Update to upstream v2.4.5

* Fri Dec 04 2026 seeweedx <git.atlas138@passmail.com> - 2.4.4-0.1
- Update to upstream v2.4.4

* Tue Nov 17 2026 seeweedx <git.atlas138@passmail.com> - 1.19.6-0.1
- Update to upstream v1.19.6

* Fri Nov 06 2026 seeweedx <git.atlas138@passmail.com> - 1.19.5-0.1
- Package upstream v1.19.5

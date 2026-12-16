# Built with luamake, the build tool upstream vendors as a submodule, rather
# than with Fedora's compiler flags, which luamake does not read; it strips the
# binary itself, so there is nothing for a debuginfo package to hold.
%global debug_package %{nil}

# Release stays below 1 so a Fedora package, should one appear, replaces this.
Name:           lua-language-server
Version:        3.19.4
Release:        0.1%{?dist}
Summary:        Language server for Lua
License:        MIT
URL:            https://github.com/LuaLS/lua-language-server
# GitHub's tag archive leaves out the submodules the build needs, luamake among
# them, so this is the archive upstream attaches to each release with them in.
Source0:        %{url}/releases/download/%{version}/%{name}-%{version}-submodules.zip

BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  ninja-build
BuildRequires:  unzip

%description
A language server for Lua 5.1 to 5.5 and LuaJIT, with completion, diagnostics,
type checking from LuaCATS annotations and formatting.

%prep
# The release archive has no top-level directory of its own.
%autosetup -c
# Upstream links libstdc++ statically on Linux so its release binary runs on any
# distribution; a package built for Fedora links Fedora's shared copy instead.
# bee.lua sets the same for the bootstrap binary the tests run on.
sed -i 's/crt = "static"/crt = "dynamic"/' make.lua 3rd/bee.lua/compile/common.lua

%build
ninja -C 3rd/luamake -f compile/ninja/linux.ninja
3rd/luamake/luamake -notest

%install
# The server looks for its Lua sources next to the binary and reads its version
# from changelog.md, so the tree goes together under one private directory.
install -Dm0755 bin/%{name} %{buildroot}%{_libdir}/%{name}/bin/%{name}
install -m0644 bin/main.lua %{buildroot}%{_libdir}/%{name}/bin/
install -m0644 main.lua debugger.lua changelog.md %{buildroot}%{_libdir}/%{name}/
cp -r locale meta script %{buildroot}%{_libdir}/%{name}/

# By default the server writes its log and the definitions it generates for the
# chosen Lua version into its own directory, which the package owns, so the
# wrapper points both at the user's cache instead.
install -d %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/%{name} <<'EOF'
#!/bin/sh
cache=${XDG_CACHE_HOME:-$HOME/.cache}/lua-language-server
exec %{_libdir}/lua-language-server/bin/lua-language-server \
	%{_libdir}/lua-language-server/main.lua \
	--logpath="$cache/log" --metapath="$cache/meta" "$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/%{name}

%check
# Upstream's default target runs bee.lua's tests and then its own.
3rd/luamake/luamake
# The installed tree reports its version from the changelog it was given.
%{buildroot}%{_libdir}/%{name}/bin/%{name} %{buildroot}%{_libdir}/%{name}/main.lua \
	--logpath="$PWD/check/log" --metapath="$PWD/check/meta" --version | grep -qx '%{version}'

%files
%license LICENSE
%doc README.md
%{_bindir}/%{name}
%{_libdir}/%{name}/

%changelog
* Wed Dec 16 2026 seeweedx <git.atlas138@passmail.com> - 3.19.4-0.1
- Package upstream 3.19.4

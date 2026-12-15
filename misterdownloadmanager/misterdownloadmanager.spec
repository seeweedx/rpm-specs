# Built with cargo against crates.io rather than Fedora's rust-* packages, which
# do not carry all of its dependencies, and its patched egui, winit and librqbit
# come from git, so the build needs network access.
%global debug_package %{nil}

# Release stays below 1 so a Fedora package, should one appear, replaces this.
Name:           misterdownloadmanager
Version:        0.6.0
Release:        0.1%{?dist}
Summary:        Download manager with segmented downloads, torrents and videos
License:        GPL-3.0-or-later
URL:            https://github.com/anefzaoui/misterdownloadmanager
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

# Update now treats an install rpm owns as upstream's own .rpm and replaces it
# with the release's linux-x86_64.rpm, which would take the package away from
# this COPR and does not run on aarch64. The patch leaves updates to dnf.
Patch0:         misterdownloadmanager-updates-from-dnf.patch

BuildRequires:  cargo
BuildRequires:  desktop-file-utils
BuildRequires:  gcc
BuildRequires:  rust >= 1.95
# Since 0.6.0 the HTTP client builds its own BoringSSL (btls-sys): git applies
# the crate's patches to it, CMake and a C++ compiler build it, and bindgen
# needs libclang for its bindings and clang to find the compiler's headers.
BuildRequires:  clang
BuildRequires:  clang-devel
BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  git-core

# The window loads these at run time rather than linking them: EGL and GL draw
# it, and without libxkbcommon-x11 it panics at start under X11, which it
# prefers over Wayland when both are there. Without CA certificates no download
# starts, plain HTTP ones included.
Requires:       ca-certificates
Requires:       libglvnd-egl
Requires:       libglvnd-glx
Requires:       libwayland-client
Requires:       libwayland-cursor
Requires:       libxkbcommon
Requires:       libxkbcommon-x11
# Owns the Firefox native messaging host folders the browser helper goes in.
Requires:       mozilla-filesystem

# Videos and image galleries. ffmpeg is found on PATH, but yt-dlp and gallery-dl
# have to be chosen in the Video helpers window (Helpers... under Tasks >
# Download video from a page). Until 0.6.0 the yt-dlp MDM offers to download
# itself is the x86-64 build, so on aarch64 the system one is the only one
# that runs.
Recommends:     /usr/bin/ffmpeg
Recommends:     yt-dlp
Suggests:       gallery-dl

%description
A download manager that splits each download over several connections, resumes
broken ones, catches downloads from the browser through its extension, and
downloads torrents, magnet links, and videos through yt-dlp. Includes a
command-line client, an MCP server for AI assistants, and the native messaging
host the browser extension talks to.

%prep
%autosetup -p1

%build
# Upstream's release profile links the app with fat LTO in one codegen unit,
# which took rustc past 23 GB and got it killed for memory; thin LTO over the
# default units fits a COPR builder. The debug info for upstream's crash
# symbols is dropped, as the package strips it anyway.
export CARGO_PROFILE_RELEASE_LTO=thin
export CARGO_PROFILE_RELEASE_CODEGEN_UNITS=16
export CARGO_PROFILE_RELEASE_DEBUG=false
cargo build --release --locked -p mdm-app -p mdm-nmhost -p mdm-cli -p mdm-mcp

cat > %{name}.desktop <<'EOF'
[Desktop Entry]
Type=Application
Name=Mister Download Manager
Comment=Download manager
Exec=misterdownloadmanager %U
Icon=misterdownloadmanager
Terminal=false
Categories=Network;FileTransfer;
MimeType=x-scheme-handler/magnet;application/x-bittorrent;
EOF

%install
for p in %{name} %{name}-nmhost %{name}-cli %{name}-mcp; do
	install -Dm0755 target/release/$p %{buildroot}%{_bindir}/$p
done
desktop-file-install --dir=%{buildroot}%{_datadir}/applications %{name}.desktop
for s in 16 24 32 48 64 128 256; do
	install -Dm0644 crates/app/assets/icons/app/mdm-$s.png \
		%{buildroot}%{_datadir}/icons/hicolor/${s}x${s}/apps/%{name}.png
done
# Upstream's .rpm registers the browser helper for every user through these
# manifests, which name %{_bindir}/%{name}-nmhost, so the browsers find it
# without MDM writing any into the home folder.
%{buildroot}%{_bindir}/%{name}-nmhost --package-manifests %{buildroot}

%files
%license LICENSE ATTRIBUTION.md
%doc README.md CHANGELOG.md
%{_bindir}/%{name}
%{_bindir}/%{name}-nmhost
%{_bindir}/%{name}-cli
%{_bindir}/%{name}-mcp
%{_datadir}/applications/%{name}.desktop
%{_datadir}/icons/hicolor/*/apps/%{name}.png
%dir /etc/opt/chrome
%dir /etc/opt/chrome/native-messaging-hosts
/etc/opt/chrome/native-messaging-hosts/*.json
%dir /etc/chromium
%dir /etc/chromium/native-messaging-hosts
/etc/chromium/native-messaging-hosts/*.json
%dir /etc/opt/edge
%dir /etc/opt/edge/native-messaging-hosts
/etc/opt/edge/native-messaging-hosts/*.json
/usr/lib/mozilla/native-messaging-hosts/*.json
/usr/lib64/mozilla/native-messaging-hosts/*.json

%changelog
* Mon Dec 14 2026 seeweedx <git.atlas138@passmail.com> - 0.6.0-0.1
- Update to upstream v0.6.0

* Sun Dec 13 2026 seeweedx <git.atlas138@passmail.com> - 0.5.2-0.1
- Package upstream v0.5.2

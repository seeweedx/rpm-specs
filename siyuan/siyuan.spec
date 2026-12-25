# SiYuan is a Go kernel behind an Electron front end. The kernel, the OCR
# worker and the front end are built here; Electron itself, the ONNX Runtime
# the OCR worker loads and the Pandoc binary upstream keeps in its tree come
# prebuilt. go, pnpm, electron-builder and the OCR script all download what
# they need, so the build needs network access.
#
# Upstream links the kernel statically against musl and the OCR worker against
# an old glibc through Zig, to run on any distribution. Here both link against
# Fedora's glibc with gcc, so the OCR step of electron-builder's beforePack
# hook is done by hand and the hook removed.
#
# The Electron binaries come stripped and the Go ones are linked with -s, so
# there is no debuginfo to collect.
%global debug_package %{nil}
# Other Electron apps ship the same binaries, whose build-id links would clash.
%global _build_id_links none

# Electron's own libraries live in the app's directory: provide none of them,
# and require none of them from the system.
%global __provides_exclude_from ^%{_libdir}/%{name}/.*$
%global __requires_exclude ^lib(ffmpeg|EGL|GLESv2|vk_swiftshader|vulkan|onnxruntime)\\.so.*$

%ifarch aarch64
%global goarch arm64
%global electron_arch arm64
%global builder_config electron-builder-linux-arm64.yml
%global kernel_dir kernel-linux-arm64
%global unpacked linux-arm64-unpacked
%else
%global goarch amd64
%global electron_arch x64
%global builder_config electron-builder-linux.yml
%global kernel_dir kernel-linux
%global unpacked linux-unpacked
%endif

# Release stays below 1 so a Fedora package, should one appear, replaces this.
Name:           siyuan
Version:        3.9.1
Release:        0.1%{?dist}
Summary:        Privacy-first personal knowledge management system
License:        AGPL-3.0-or-later
URL:            https://github.com/siyuan-note/siyuan
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

ExclusiveArch:  x86_64 aarch64

BuildRequires:  binutils
BuildRequires:  desktop-file-utils
BuildRequires:  gcc
BuildRequires:  golang
# Upstream builds with Node 24, above Fedora's default Node.
BuildRequires:  nodejs24-bin
BuildRequires:  nodejs24-npm
BuildRequires:  python3

Requires:       hicolor-icon-theme
Requires:       xdg-utils

Provides:       bundled(electron)
Provides:       bundled(onnxruntime)
Provides:       bundled(pandoc)

%description
SiYuan is a local-first note-taking and personal knowledge management
application. It edits Markdown in blocks that can be referenced and embedded
anywhere, with database views, a full-text search, PDF annotation, flashcards,
optional end-to-end encrypted sync and OCR of images.

%prep
%autosetup
sed -i '/^beforePack:/d' app/%{builder_config}

%build
export GOTOOLCHAIN=local
export GOPATH=$PWD/.go
export GOFLAGS=-modcacherw
export CGO_ENABLED=1
export CGO_CFLAGS="%{optflags}"
export CGO_LDFLAGS="%{build_ldflags}"
export HOME=$PWD/.home
export ELECTRON_CACHE=$PWD/.cache/electron
export ELECTRON_BUILDER_CACHE=$PWD/.cache/electron-builder
export ELECTRON_SKIP_BINARY_DOWNLOAD=1

pushd kernel
go build -buildmode=pie -trimpath -tags 'fts5 sqlcipher' \
  -ldflags '-s -w -X github.com/siyuan-note/siyuan/kernel/util.Mode=prod' \
  -o ../app/%{kernel_dir}/SiYuan-Kernel .
popd

# OCR models and ONNX Runtime, checked against the hashes in
# scripts/ocr-assets.json, then the worker that loads them.
python3 scripts/prepare-ocr.py --runtime linux-%{goarch}
pushd kernel
go build -buildmode=pie -trimpath -ldflags '-s -w' \
  -o ../app/stage/ocr/runtime/linux-%{goarch}/siyuan-ocr ./ocr/cmd/ocr-worker
popd

cd app
# The pnpm release upstream's packageManager field names.
pnpm=$(node -p 'require("./package.json").packageManager')
npm install --prefix ../.pnpm --no-save "$pnpm"
export PATH=$PWD/../.pnpm/node_modules/.bin:$PATH
pnpm install --frozen-lockfile --store-dir ../.pnpm-store
pnpm run build
pnpm run build:electron
pnpm exec electron-builder --linux dir --%{electron_arch} \
  --config %{builder_config} --publish=never

%install
mkdir -p %{buildroot}%{_libdir}
cp -a app/build/%{unpacked} %{buildroot}%{_libdir}/%{name}
# Fedora has unprivileged user namespaces, so Chromium's sandbox needs no setuid
# helper.
chmod 0755 %{buildroot}%{_libdir}/%{name}/chrome-sandbox

mkdir -p %{buildroot}%{_bindir}
ln -s ../%{_lib}/%{name}/%{name} %{buildroot}%{_bindir}/%{name}

# GNOME's system monitor looks up the kernel process's icon by its name.
for size in 16 32 48 64 128 256 512; do
  for icon in %{name} SiYuan-Kernel; do
    install -Dm0644 app/src/assets/icon/${size}x${size}.png \
      %{buildroot}%{_datadir}/icons/hicolor/${size}x${size}/apps/$icon.png
  done
done

mkdir -p %{buildroot}%{_datadir}/applications
cat > %{buildroot}%{_datadir}/applications/%{name}.desktop <<'EOF'
[Desktop Entry]
Name=SiYuan
Comment=From thought to insight, with agents
Exec=siyuan %U
Terminal=false
Type=Application
Icon=siyuan
StartupWMClass=org.b3log.siyuan
Categories=Office;Utility;
MimeType=text/markdown;
EOF

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/%{name}.desktop
%{buildroot}%{_libdir}/%{name}/resources/kernel/SiYuan-Kernel --version

%files
%license LICENSE THIRD_PARTY_NOTICES.md
%doc README.md
%{_bindir}/%{name}
%{_libdir}/%{name}
%{_datadir}/applications/%{name}.desktop
%{_datadir}/icons/hicolor/*/apps/%{name}.png
%{_datadir}/icons/hicolor/*/apps/SiYuan-Kernel.png

%changelog
* Fri Dec 25 2026 seeweedx <git.atlas138@passmail.com> - 3.9.1-0.1
- Update to upstream v3.9.1

* Thu Dec 10 2026 seeweedx <git.atlas138@passmail.com> - 3.9.0-0.1
- Update to upstream v3.9.0

* Tue Dec 08 2026 seeweedx <git.atlas138@passmail.com> - 3.8.12-0.1
- Package upstream v3.8.12

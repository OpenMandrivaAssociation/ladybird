%define devname %mklibname Ladybird -d
# Upstream release 2026.53.1, published 2026-12-31. The version stays a
# date so it sorts with the older snapshots.
%define sourcedate 20261231
# LTO debug info has overlapping address ranges, so gdb-add-index fails.
%undefine _include_gdb_index

Name:		ladybird
Version:	0.0.0~%{sourcedate}
Release:	1
Summary:	Independent web browser
URL:		https://ladybird.org/
License:	BSD-2-Clause
Group:		Applications/Internet
Source0:	ladybird-%{sourcedate}.tar.gz
# Cargo vendor of the workspace lock. No wrapper directory: it extracts
# as vendor/.
Source1:	ladybird-20261231-cargo-vendor.tar.zst
# Chromium HSTS preload list, JSON with comments. Required while network
# downloads are off. environment.cmake reads it from Build/caches under
# the source tree, not from the cmake build directory.
Source2:	transport_security_state_static.json
# Noto COLRv1 emoji, pinned to the revision Meta/CMake/noto_emoji.cmake downloads.
Source3:	Noto-COLRv1.ttf
Source4:	noto-emoji-LICENSE
Patch0:		ladybird-system-libs.patch
Patch1:		ladybird-rustc-1.100.patch
Patch2:		ladybird-wuffs-warnings.patch
Patch3:		ladybird-skia-144-gradient.patch
Patch4:		ladybird-libedit-function.patch

BuildRequires:	cmake
BuildRequires:	git
BuildRequires:	cargo
BuildRequires:	rust
BuildRequires:	python
BuildRequires:	zstd
BuildRequires:	glslang
BuildSystem:	cmake
BuildOption:	-DENABLE_NETWORK_DOWNLOADS:BOOL=OFF
BuildOption:	-DLADYBIRD_ENABLE_UPDATE_CHECK:BOOL=OFF
BuildOption:	-DLADYBIRD_ENABLE_CCACHE:BOOL=OFF
BuildOption:	-DLADYBIRD_VERSION=2026.53.1
# The web tests create a venv with ensurepip, which needs a network.
BuildOption:	-DBUILD_TESTING:BOOL=OFF

BuildRequires:	cmake(Qt6Core)
BuildRequires:	cmake(Qt6CoreTools)
BuildRequires:	cmake(Qt6DBus)
BuildRequires:	cmake(Qt6Gui)
BuildRequires:	cmake(Qt6GuiTools)
BuildRequires:	cmake(Qt6Network)
BuildRequires:	cmake(Qt6Widgets)
BuildRequires:	cmake(Qt6WidgetsTools)
BuildRequires:	cmake(Qt6Positioning)
BuildRequires:	cmake(CURL)
BuildRequires:	cmake(simdutf)
BuildRequires:	cmake(FastFloat)
BuildRequires:	cmake(SDL3)
BuildRequires:	pkgconfig(harfbuzz)
BuildRequires:	cmake(libavif)
BuildRequires:	cmake(simdjson)
BuildRequires:	cmake(mimalloc)
BuildRequires:	cmake(zmij)
BuildRequires:	cmake(VulkanHeaders)
BuildRequires:	cmake(VulkanMemoryAllocator)
BuildRequires:	wuffs
BuildRequires:	llvm-libc-headers
BuildRequires:	pkgconfig(fontconfig)
BuildRequires:	pkgconfig(libwoff2dec)
# decode.h includes woff2/output.h, which ships in the encoder package.
BuildRequires:	pkgconfig(libwoff2enc)
BuildRequires:	pkgconfig(libjpeg)
BuildRequires:	pkgconfig(zlib)
BuildRequires:	pkgconfig(libpng)
BuildRequires:	pkgconfig(libwebp)
BuildRequires:	pkgconfig(libpulse)
# CameraServer links libpipewire on Linux.
BuildRequires:	pkgconfig(libpipewire-0.3)
BuildRequires:	pkgconfig(libavcodec)
BuildRequires:	pkgconfig(libavutil)
BuildRequires:	pkgconfig(libswresample)
BuildRequires:	pkgconfig(skia)
BuildRequires:	pkgconfig(angle)
BuildRequires:	pkgconfig(openssl)
BuildRequires:	pkgconfig(icu-uc) >= 78.3
BuildRequires:	pkgconfig(icu-i18n) >= 78.3
BuildRequires:	pkgconfig(sqlite3)
BuildRequires:	pkgconfig(libcurl)
BuildRequires:	pkgconfig(libedit)
BuildRequires:	pkgconfig(libpsl)
BuildRequires:	pkgconfig(dbus-1)
BuildRequires:	pkgconfig(gio-2.0)
BuildRequires:	pkgconfig(gio-unix-2.0)
BuildRequires:	pkgconfig(xcb-icccm)
# Idle inhibition through the X screensaver extension.
BuildRequires:	pkgconfig(xscrnsaver)
BuildRequires:	pkgconfig(wayland-client)
BuildRequires:	pkgconfig(wayland-scanner)
BuildRequires:	pkgconfig(libdrm)
BuildRequires:	pkgconfig(vulkan)
BuildRequires:	pkgconfig(libva)
BuildRequires:	pkgconfig(libva-drm)
# Video decode dlopens libva.so.2 and libva-drm.so.2.
Requires:	%{_lib}va
Requires:	%{_lib}va-drm

%description
Ladybird is an independent web browser. It does not use the Chromium
or Firefox rendering engines.

This package is the 2026.53.1 alpha. It is still an early preview.

%package -n %{devname}
Summary:	Development files for %{name}
Group:		Development/Libraries
Requires:	%{name} = %{EVRD}

%description -n %{devname}
Development files for %{name}.

%prep -a
zstd -dc %{SOURCE1} | tar -xf -
mkdir -p Build/caches/HSTSPreload .cargo
cp -a %{SOURCE2} Build/caches/HSTSPreload/transport_security_state_static.json
mkdir -p Build/caches/NotoEmoji/8998f5dd683424a73e2314a8c1f1e359c19e8742
cp -a %{SOURCE3} Build/caches/NotoEmoji/8998f5dd683424a73e2314a8c1f1e359c19e8742/Noto-COLRv1.ttf
cp -a %{SOURCE4} Build/caches/NotoEmoji/8998f5dd683424a73e2314a8c1f1e359c19e8742/LICENSE
cat > .cargo/config.toml << 'EOF'
[source.crates-io]
replace-with = "vendored-sources"

[source.vendored-sources]
directory = "vendor"
EOF
printf '%s\n' bfaa25584bf46c235452176ab9225e4927d68e03 > REVISION

%build -p
export CARGO_NET_OFFLINE=true
export CARGO_HOME="%{_builddir}/ladybird-cargo-home"
mkdir -p "$CARGO_HOME"

%install -a
rm -f %{buildroot}%{_prefix}/COMMIT
# The browser installs as ladybird. WebDriver is built as
# ladybird-driver and cmake does not install that target (ABF 725493).
install -m 755 _OMV_rpm_build/bin/ladybird-driver %{buildroot}%{_bindir}/ladybird-driver

%files
%license LICENSE
%{_bindir}/ladybird
%{_bindir}/ladybird-driver
%{_bindir}/js
%{_bindir}/wasm
%{_libdir}/*.so.*
%{_libexecdir}/*
%{_datadir}/Ladybird
%{_datadir}/Lagom
%{_datadir}/icons/hicolor/*/apps/*
%{_datadir}/applications/org.ladybird.Ladybird.desktop
%{_datadir}/dbus-1/services/org.ladybird.Ladybird.service
%{_datadir}/metainfo/org.ladybird.Ladybird.metainfo.xml

%files -n %{devname}
%{_includedir}/*
%{_libdir}/*.so
%{_libdir}/liblagom-main.a

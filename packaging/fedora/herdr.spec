%global commit 6c6ddcd49384d6ea9f0ee2e63bf7b2643dfd5bcf
%global shortcommit %(echo %{commit} | cut -c1-7)
%global zig_version 0.15.2

Name:           herdr
Version:        0.8.0
Release:        0.1.git%{shortcommit}%{?dist}
Summary:        Terminal workspace manager for AI coding agents
# Herdr and the two libraries vendored in its source tree. Audit the
# linked Cargo and Zig dependencies before distributing this local RPM.
License:        Apache-2.0 AND MIT
URL:            https://herdr.dev
Source0:        https://github.com/herdrdev/herdr/archive/%{commit}/%{name}-%{commit}.tar.gz
ExclusiveArch:  x86_64 aarch64

BuildRequires:  cargo
BuildRequires:  rust >= 1.96.1
BuildRequires:  gcc
BuildRequires:  glibc-devel
BuildRequires:  pkgconf-pkg-config
BuildRequires:  ca-certificates

Provides:       bundled(libghostty-vt) = 1.3.2
Provides:       bundled(portable-pty) = 0.9.0

%description
Herdr runs coding agents in persistent terminal workspaces with tabs, panes,
agent status detection, and a CLI and socket API for automation.

%prep
%autosetup -n %{name}-%{commit}
cp -p vendor/libghostty-vt/LICENSE LICENSE-libghostty-vt
cp -p vendor/portable-pty/LICENSE.md LICENSE-portable-pty.md

%build
# Zig is provisioned separately because Fedora's zig package can be newer
# than the version used by Herdr's vendored libghostty-vt build.
export ZIG="${ZIG:-zig}"
if [ "$("$ZIG" version)" != "%{zig_version}" ]; then
    echo "Set ZIG to the Zig %{zig_version} executable before building." >&2
    exit 1
fi
export ZIG_GLOBAL_CACHE_DIR="$PWD/.zig-global-cache"
export ZIG_LOCAL_CACHE_DIR="$PWD/.zig-local-cache"
export RUSTC=%{_bindir}/rustc
export CARGO_PROFILE_RELEASE_DEBUG=2
# This local build can fetch locked Cargo and Zig dependencies.
%{_bindir}/cargo build --release --locked --bin herdr

%install
install -Dpm 0755 target/release/herdr %{buildroot}%{_bindir}/herdr
install -d %{buildroot}%{_datadir}/bash-completion/completions \
    %{buildroot}%{_datadir}/fish/vendor_completions.d %{buildroot}%{_datadir}/zsh/site-functions
target/release/herdr completion bash > %{buildroot}%{_datadir}/bash-completion/completions/herdr
target/release/herdr completion fish > %{buildroot}%{_datadir}/fish/vendor_completions.d/herdr.fish
target/release/herdr completion zsh > %{buildroot}%{_datadir}/zsh/site-functions/_herdr
install -d %{buildroot}%{_pkgdocdir}
install -pm 0644 README.md README.zh-CN.md SPONSORS.md %{buildroot}%{_pkgdocdir}/
install -Dpm 0644 assets/logo.png %{buildroot}%{_pkgdocdir}/assets/logo.png
install -Dpm 0644 assets/sponsors/terminal-trove.png \
    %{buildroot}%{_pkgdocdir}/assets/sponsors/terminal-trove.png

%check
test "$(%{buildroot}%{_bindir}/herdr --version)" = "herdr %{version}"

%files
%license LICENSE LICENSE-libghostty-vt LICENSE-portable-pty.md
%doc %{_pkgdocdir}
%{_bindir}/herdr
%{_datadir}/bash-completion/completions/herdr
%{_datadir}/fish/vendor_completions.d/herdr.fish
%{_datadir}/zsh/site-functions/_herdr

# Install Herdr on Fedora and Bazzite

- Use the RPM on Fedora Workstation or in a Fedora Distrobox on Bazzite.
- Use the per-user install to run Herdr directly on Bazzite with your host shells and agent CLIs.

## Fedora RPM

- From the root of this Herdr checkout, install the build tools. The spec uses Fedora's Rust and Cargo packages, with Rust 1.96.1 or newer. Build on `x86_64` or `aarch64`.

  ```bash
  sudo dnf install rpm-build cargo rust gcc glibc-devel pkgconf-pkg-config ca-certificates git xz
  ```

- Download the matching Linux **Zig 0.15.2** archive, verify it using the upstream download information, and extract it under `~/.local/opt`. Set `ZIG` to the executable in the extracted directory. The build invokes Zig to compile the vendored libghostty-vt and link it into Herdr. [Zig downloads](https://ziglang.org/download/)

  ```bash
  zig_archive="zig-$(uname -m)-linux-0.15.2"
  mkdir -p "$HOME/.local/opt"
  tar -xJf "$HOME/Downloads/$zig_archive.tar.xz" -C "$HOME/.local/opt"
  export ZIG="$HOME/.local/opt/$zig_archive/zig"
  "$ZIG" version
  ```

- Build as your regular user. The source archive comes from the commit pinned in the spec and includes the vendored sources, embedded sounds, and API schema. The local build may reach crates.io and the Zig dependency servers. Fedora repository submission would require offline dependency packaging and a license review of linked dependencies.

  ```bash
  spec="$PWD/packaging/fedora/herdr.spec"
  revision=$(sed -n 's/^%global commit //p' "$spec")
  rpm_dir=$(mktemp -d "$HOME/herdr-rpmbuild.XXXXXX")
  mkdir -p "$rpm_dir/SOURCES"
  git archive --format=tar.gz --prefix="herdr-$revision/" \
    --output="$rpm_dir/SOURCES/herdr-$revision.tar.gz" "$revision"
  rpmbuild --define "_topdir $rpm_dir" -bb "$spec"
  ```

- Install the main RPM and check the installed binary. The RPM also installs Bash, Fish, and Zsh completions. For upgrades, build or obtain a newer RPM and install it with DNF. To uninstall, run `sudo dnf remove herdr` in the same environment.

  ```bash
  sudo dnf install "$rpm_dir/RPMS/$(uname -m)"/herdr-[0-9]*.rpm
  /usr/bin/herdr --version
  ```

## Bazzite with Distrobox

- Create and enter a Fedora box from a Bazzite host terminal. Use a Fedora release with the Rust version required by the spec. This example uses Fedora 45. [Bazzite Distrobox guide](https://docs.bazzite.gg/Installing_and_Managing_Software/Distrobox/)

  ```bash
  distrobox create --name herdr-fedora --image registry.fedoraproject.org/fedora:45
  distrobox enter herdr-fedora
  ```

- Run the Fedora RPM steps inside the box, from a checkout in your shared home directory. Run Herdr there with `/usr/bin/herdr --session fedora-box`, or invoke it from the host as shown below. Panes use the container environment, so make your agent CLIs available inside that box. Use the same named session when reattaching.

  ```bash
  distrobox enter herdr-fedora -- /usr/bin/herdr --session fedora-box
  ```

## Bazzite user-local install

- From a host terminal, use the upstream installer to put the stable binary in `~/.local/bin`. Add that directory to your shell's `PATH` if needed. The commands below apply the `PATH` change to the current Bash session. [Herdr releases](https://github.com/herdrdev/herdr/releases)

  ```bash
  curl -fsSL https://herdr.dev/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
  "$HOME/.local/bin/herdr" --version
  ```

- Start `herdr` from your project directory. Use `herdr update` for this direct install. To remove the launcher, delete `~/.local/bin/herdr`. Herdr keeps its user configuration and session data separately.

#!/bin/sh
# Official release, pinned with an embedded checksum. No Swift/Homebrew/desktop required.
set -eu
version=0.88.3
# Taken on first use on 2026-12-30 from the v0.88.3 release's .sha256 files; needs a human check.
sha256_linux_x86_64=205e70ab77d5709ab88fe9ed120bc2f2948dbb0651cc18cde113704ff752856c
sha256_linux_aarch64=1f4fc560ca1d95898ea5fac8929f2f1e7707cc27fc4fa35272eff6d5dff5a102
case "$(uname -sm)" in
    'Linux x86_64') platform=linux-x86_64; sha256=$sha256_linux_x86_64 ;;
    'Linux aarch64') platform=linux-aarch64; sha256=$sha256_linux_aarch64 ;;
    *) echo 'Install CodexBar using the official release for your platform.' >&2; exit 1 ;;
esac
root="${XDG_DATA_HOME:-$HOME/.local/share}/bench-router/codexbar"
destination="$root/$version"
link="$HOME/.local/bin/codexbar"
# A link into our own root (any version, even dangling) is replaced; anything else is the user's.
managed=
[ -L "$link" ] && case "$(readlink "$link")" in
    "$root"/*/*/codexbar) ;;
    "$root"/*/codexbar) managed=1 ;;
esac
if { [ -e "$link" ] || [ -L "$link" ]; } && [ -z "$managed" ]; then
    echo "Preserving existing $link; use BENCH_ROUTER_CODEXBAR to select another installation." >&2
    exit 0
fi
if [ ! -x "$destination/CodexBarCLI" ]; then
    temp=$(mktemp -d)
    trap 'rm -rf "$temp"' EXIT HUP INT TERM
    archive="CodexBarCLI-v$version-$platform.tar.gz"
    url="https://github.com/steipete/CodexBar/releases/download/v$version/$archive"
    curl -fsSL --retry 2 "$url" -o "$temp/$archive"
    printf '%s  %s\n' "$sha256" "$archive" | (cd "$temp" && sha256sum -c -)
    mkdir "$temp/install"
    tar -xzf "$temp/$archive" --no-same-owner -C "$temp/install"
    "$temp/install/CodexBarCLI" --version
    mkdir -p "$(dirname "$destination")"
    mv "$temp/install" "$destination"
fi
mkdir -p "$(dirname "$link")"
ln -sfn "$destination/codexbar" "$link"
"$link" --version

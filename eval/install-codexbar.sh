#!/bin/sh
# Official release, pinned with an embedded checksum. No Swift/Homebrew/desktop required.
set -eu
version=0.84.0
# Taken on first use on 2026-12-08 from the v0.84.0 release's .sha256 files; needs a human check.
sha256_linux_x86_64=724b0beb0d2769cfc6fc1558f2782b5b812eb73a140582b9716faf662adbaea0
sha256_linux_aarch64=76946e4d26cd6e645b046099bb77a43b6fb62327c77697fd064625bf9455d1af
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

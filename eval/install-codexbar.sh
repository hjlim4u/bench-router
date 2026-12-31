#!/bin/sh
# Latest official release. No Swift/Homebrew/desktop required.
# The release's own .sha256 file catches a broken download, not a replaced release.
set -eu
case "$(uname -sm)" in
    'Linux x86_64') platform=linux-x86_64 ;;
    'Linux aarch64') platform=linux-aarch64 ;;
    *) echo 'Install CodexBar using the official release for your platform.' >&2; exit 1 ;;
esac
root="${XDG_DATA_HOME:-$HOME/.local/share}/bench-router/codexbar"
link="$HOME/.local/bin/codexbar"
# A link into our own root (any version, even dangling) is replaced; anything else is the user's.
managed= previous=
[ -L "$link" ] && case "$(readlink "$link")" in
    "$root"/*/*/codexbar) ;;
    "$root"/*/codexbar) managed=1; previous=$(dirname "$(readlink "$link")") ;;
esac
if { [ -e "$link" ] || [ -L "$link" ]; } && [ -z "$managed" ]; then
    echo "Preserving existing $link; use BENCH_ROUTER_CODEXBAR to select another installation." >&2
    exit 0
fi
releases=https://github.com/steipete/CodexBar/releases
# releases/latest redirects to releases/tag/vX.Y.Z
tag=$(curl -fsSL --retry 2 -o /dev/null -w '%{url_effective}' "$releases/latest") || tag=
version=${tag##*/tag/v}
case "$version" in
    ''|*[!0-9.]*)
        echo 'Cannot find the latest CodexBar release.' >&2
        [ -x "$link" ] || exit 1
        echo "Keeping $link." >&2
        exit 0 ;;
esac
destination="$root/$version"
if [ ! -x "$destination/CodexBarCLI" ]; then
    temp=$(mktemp -d)
    trap 'rm -rf "$temp"' EXIT HUP INT TERM
    archive="CodexBarCLI-v$version-$platform.tar.gz"
    url="$releases/download/v$version/$archive"
    curl -fsSL --retry 2 "$url" -o "$temp/$archive"
    curl -fsSL --retry 2 "$url.sha256" -o "$temp/$archive.sha256"
    printf '%s  %s\n' "$(cut -d' ' -f1 "$temp/$archive.sha256")" "$archive" | (cd "$temp" && sha256sum -c -)
    mkdir "$temp/install"
    tar -xzf "$temp/$archive" --no-same-owner -C "$temp/install"
    "$temp/install/CodexBarCLI" --version
    mkdir -p "$(dirname "$destination")"
    mv "$temp/install" "$destination"
fi
mkdir -p "$(dirname "$link")"
ln -sfn "$destination/codexbar" "$link"
"$link" --version
# An upgrade keeps the version it replaced, to roll back to, and removes older ones. A rerun removes nothing.
if [ -d "$previous" ] && [ "$previous" != "$destination" ]; then
    for old in "$root"/[0-9]*; do
        case "$old" in
            "$destination"|"$previous") ;;
            *) rm -rf "$old" ;;
        esac
    done
fi

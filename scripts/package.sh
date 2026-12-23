#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
# package.sh <version>: makes the two release archives and SHA256SUMS in dist/ (run build.sh first).
# Needs: bash, git (or SOURCE_DATE_EPOCH), tar, xz, 7z.
set -euo pipefail
version=${1:?usage: package.sh <version>}
root=$(cd "$(dirname "$0")/.." && pwd)
dl=$root/downloads b=$root/build stage=$root/build/stage dist=$root/dist
epoch=${SOURCE_DATE_EPOCH:-$(git -C "$root" log -1 --format=%ct)}
proton=$stage/proton-wineland/fsr4-override opti=$stage/optiscaler
rm -rf "$stage" "$dist"
mkdir -p "$proton" "$opti" "$dist"

common() {      # files both packages carry: <folder> <install text>
  install -m 0644 "$b"/cyboman/amd_fidelityfx_upscaler_dx12_{exact,exact_rx7000,exact_rx6000,exact_igpu-rdna2,lite}.dll \
    "$root/packaging/cyboman-fsr4.ini" "$root/NOTICE.md" "$1/"
  install -m 0644 "$root/LICENSE" "$1/LICENSE.txt"
  sed "s/@VERSION@/$version/" "$2" > "$1/INSTALL.txt"
}
common "$proton" "$root/packaging/INSTALL-proton-wineland.txt"
install -m 0644 "$b/stamped/amd_fidelityfx_upscaler_dx12.dll" \
  "$dl"/ffx-sdk-2.4.0/amd_fidelityfx_{loader,framegeneration,denoiser,radiancecache}_dx12.dll "$proton/"
common "$opti" "$root/packaging/INSTALL-optiscaler.txt"
install -m 0644 "$b"/out/{amd_fidelityfx_upscaler_dx12.dll,cyboman.asi} "$opti/"

find "$stage" -exec touch -d "@$epoch" {} +
tar -C "$stage/proton-wineland" --sort=name --owner=0 --group=0 --numeric-owner -cf - fsr4-override \
  | xz -9 > "$dist/fsr4-override-$version-proton-wineland.tar.xz"
(cd "$opti" && 7z a -bso0 -bsp0 -mx=9 "$dist/fsr4-override-$version-optiscaler.7z" ./*)
(cd "$dist" && sha256sum fsr4-override-* | tee SHA256SUMS)

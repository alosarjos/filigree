#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
# build.sh: builds the upscaler DLL from research/lossy-beta (run fetch.sh first). Results:
#   build/out/amd_fidelityfx_upscaler_dx12.dll      the DLL; cyboman.asi next to it is the same file
#   build/stamped/amd_fidelityfx_upscaler_dx12.dll  the same with the version data Proton Wineland asks for
# Needs: bash, python3, tar, xz, 7z.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
dl=$root/downloads b=$root/build src=$root/research/lossy-beta
rm -rf "$b"
mkdir -p "$b"/{dxc,llvm-mingw,cyboman,stamped}
tar -C "$b/dxc" -xf "$dl/dxc.tar.gz"
tar -C "$b/llvm-mingw" --strip-components=1 -xf "$dl/llvm-mingw.tar.xz"
7z x -bso0 -bsp0 -o"$b/cyboman" "$dl/cyboman-beta3.7z"

# the four compiled prepass shaders, missing from upstream's source tree
python3 "$root/scripts/extract-ourpre.py" "$b/cyboman/amd_fidelityfx_upscaler_dx12.dll" "$src/prepass"

amd=$dl/ffx-sdk-2.3.0/amd_fidelityfx_upscaler_dx12.dll
DXC=$b/dxc MINGW=$b/llvm-mingw/bin FFXSDK=$dl/ffx-sdk-2.3.0 \
  bash "$src/build.sh" "$amd" "$b/cyboman/amd_fidelityfx_upscaler_dx12_lite.dll" "$b/out"

# a wheel is a zip file, which Python can import from
export PYTHONPATH=$dl/pefile-2024.8.26-py3-none-any.whl
python3 "$root/scripts/add-version-rsrc.py" "$b/out/amd_fidelityfx_upscaler_dx12.dll" "$amd" "$b/stamped/4.1.1.2740.dll"
python3 "$root/scripts/restamp-9999.py" "$b/stamped/4.1.1.2740.dll" "$b/stamped/amd_fidelityfx_upscaler_dx12.dll"
sha256sum "$b/out/amd_fidelityfx_upscaler_dx12.dll" "$b/stamped/amd_fidelityfx_upscaler_dx12.dll"

#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
# check-archives.sh [folder]: fails unless the folder (default dist/) holds exactly the two archives and SHA256SUMS, the sums match, and
# each archive holds exactly the files listed in packaging/*.files.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
cd "${1:-$root/dist}"
shopt -s nullglob
proton=(fsr4-override-*-proton-wineland.tar.xz) opti=(fsr4-override-*-optiscaler.7z) all=(*)
[[ ${#proton[@]} == 1 && ${#opti[@]} == 1 && ${#all[@]} == 3 && $(wc -l < SHA256SUMS) == 2 ]] || { echo "unexpected files: ${all[*]}" >&2; exit 1; }
sha256sum -c SHA256SUMS
export LC_ALL=C
diff "$root/packaging/proton-wineland.files" <(tar -tf "${proton[0]}" | sort)
diff "$root/packaging/optiscaler.files" <(7z l -ba -slt "${opti[0]}" | sed -n 's/^Path = //p' | sort)
echo "both archives hold exactly the expected files"

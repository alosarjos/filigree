#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
# fetch.sh: downloads the files of sources.tsv into downloads/ and checks their SHA-256. Files already there and correct are kept.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
while read -r sha path url; do
  [[ -z $sha || $sha == \#* ]] && continue
  f=$root/downloads/$path
  if [[ ! -f $f ]] || ! sha256sum -c --status <<<"$sha  $f"; then
    mkdir -p "$(dirname "$f")"
    curl -fsSL --retry 3 -o "$f.part" "$url"
    sha256sum -c --status <<<"$sha  $f.part" || { echo "SHA-256 mismatch: $url" >&2; exit 1; }
    mv "$f.part" "$f"
  fi
  echo "ok  $path"
done < "$root/scripts/sources.tsv"

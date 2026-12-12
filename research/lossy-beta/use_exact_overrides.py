#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# use_exact_overrides.py <assets dir> <windows/prebuilt/fsr4-overrides dir> : replaces AMD's model passes r1-r12 / p1-p12 in <assets dir>
# with the exact build's rewritten DXIL (zconst, model_tail, pass11_stores; bit-exact by construction), found by the
# original container hash (bytes 4-19 of the DXBC header), which is how the overrides are named. Passes without a
# rewrite (3, 6, 7, 8) stay AMD's.
import os, sys
a, ov = sys.argv[1], sys.argv[2]
n = 0
for k in range(1, 13):
    for p in "rp":
        f = os.path.join(a, f"{p}{k}.dxil")
        b = open(f, "rb").read()
        assert b[:4] == b"DXBC", f
        o = os.path.join(ov, b[4:20].hex() + ".dxil")
        if os.path.exists(o):
            open(f, "wb").write(open(o, "rb").read()); n += 1
            print(f"{p}{k}: exact override {b[4:20].hex()}")
print(f"{n} model passes replaced")

#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# extract-ourpre.py <released beta 3 DLL> <out prepass dir>
# The beta 3 source tree lacks prepass/*.dxil (`*.dxil` is in the repo's .gitignore). build.sh embeds each asset as
# `.p2align 4; A: .incbin; E: N: .asciz "<name>"`, so a container ends exactly where its name string starts. This
# copies the four cyboman prepass containers (ourpre_0x{0,8,20,28}.dxil) out of the released DLL.
import hashlib, os, re, struct, sys

if len(sys.argv) != 3:
    sys.exit('usage: extract-ourpre.py <beta3 DLL> <out dir>')
b = open(sys.argv[1], 'rb').read()
os.makedirs(sys.argv[2], exist_ok=True)
bad = 0
for n in ('ourpre_0x0.dxil', 'ourpre_0x8.dxil', 'ourpre_0x20.dxil', 'ourpre_0x28.dxil'):
    key = n.encode() + b'\0'
    found = None
    for m in re.finditer(re.escape(key), b):
        end = m.start()
        j = b.rfind(b'DXBC', 0, end)
        while j >= 0 and end - j < 400000:
            if struct.unpack_from('<I', b, j + 24)[0] == end - j:
                found = b[j:end]; break
            j = b.rfind(b'DXBC', 0, j)
        if found: break
    if not found:
        print(f'{n}: no container ends at the name'); bad += 1; continue
    open(os.path.join(sys.argv[2], n), 'wb').write(found)
    print(f'{n} {len(found)} {hashlib.sha256(found).hexdigest()}')
sys.exit(1 if bad else 0)

# SPDX-License-Identifier: GPL-2.0-or-later
"""Change an AMD FFX DLL's version 4.1.1.2740 -> 4.1.1.9999 in place (VS_FIXEDFILEINFO + version strings), fix PE checksum."""
import struct, sys
import pefile
src, dst = sys.argv[1:3]
data = bytearray(open(src, "rb").read())
sig = struct.pack("<I", 0xFEEF04BD)
i = data.find(sig)
assert i > 0 and data.find(sig, i + 1) == -1, "VS_FIXEDFILEINFO not unique"
# layout: sig, strucver, FileVersionMS, FileVersionLS, ProductVersionMS, ProductVersionLS
fms, fls, pms, pls = struct.unpack_from("<4I", data, i + 8)
print("before file %d.%d.%d.%d product %d.%d.%d.%d" % (fms >> 16, fms & 0xffff, fls >> 16, fls & 0xffff, pms >> 16, pms & 0xffff, pls >> 16, pls & 0xffff))
assert (fms, fls) == ((4 << 16) | 1, (1 << 16) | 2740), "unexpected file version"
struct.pack_into("<I", data, i + 12, (1 << 16) | 9999)
if (pms, pls) == (fms, fls):
    struct.pack_into("<I", data, i + 20, (1 << 16) | 9999)
old, new = "4.1.1.2740".encode("utf-16-le"), "4.1.1.9999".encode("utf-16-le")
n = data.count(old)
print("version strings replaced:", n)
data = data.replace(old, new)
pe = pefile.PE(data=bytes(data))
pe.OPTIONAL_HEADER.CheckSum = pe.generate_checksum()
pe.write(dst)

# SPDX-License-Identifier: GPL-2.0-or-later
"""Give a PE DLL without resources the RT_VERSION resource of another DLL, as a new trailing .rsrc section.
Why: Wine's WINE_FFX_PROVIDER loader only swaps in a provider DLL whose version resource has AMD's CompanyName/ProductName
and a version >= the game's; cyboman's beta builds ship without any resource.
Nothing else changes: existing headers' fields except NumberOfSections/SizeOfImage/SizeOfInitializedData/resource
directory/CheckSum, and every existing section byte for byte (verified before writing).
Usage: python add-version-rsrc.py <in.dll> <version-donor.dll> <out.dll>
"""
import struct
import sys

import pefile

src, donor, dst = sys.argv[1:4]
RT_VERSION, RES_DIR = 16, pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_RESOURCE"]


def align(x, a):
    return (x + a - 1) // a * a


# donor's VS_VERSION_INFO bytes and language
d = pefile.PE(donor)
ver = next(e for e in d.DIRECTORY_ENTRY_RESOURCE.entries if e.id == RT_VERSION)
leaf = ver.directory.entries[0].directory.entries[0]
lang, blob = leaf.id, d.get_data(leaf.data.struct.OffsetToData, leaf.data.struct.Size)

pe = pefile.PE(src)
data = bytearray(open(src, "rb").read())
oh = pe.OPTIONAL_HEADER
if oh.DATA_DIRECTORY[RES_DIR].VirtualAddress or any(s.Name.rstrip(b"\0") == b".rsrc" for s in pe.sections):
    sys.exit("input already has resources")
last = pe.sections[-1]
raw_end = last.PointerToRawData + last.SizeOfRawData
if raw_end != len(data):
    sys.exit(f"data after the last section ({len(data) - raw_end} bytes): not handled")
hdr_off = pe.sections[-1].get_file_offset() + 40
if hdr_off + 40 > min(oh.SizeOfHeaders, min(s.PointerToRawData for s in pe.sections if s.SizeOfRawData)):
    sys.exit("no room for another section header")

va = align(last.VirtualAddress + max(last.Misc_VirtualSize, last.SizeOfRawData), oh.SectionAlignment)
# resource tree: root (type 16) -> name (id 1) -> lang -> data entry -> blob
tree = bytearray()
tree += struct.pack("<IIHHHH", 0, 0, 0, 0, 0, 1) + struct.pack("<II", RT_VERSION, 0x80000000 | 24)
tree += struct.pack("<IIHHHH", 0, 0, 0, 0, 0, 1) + struct.pack("<II", 1, 0x80000000 | 48)
tree += struct.pack("<IIHHHH", 0, 0, 0, 0, 0, 1) + struct.pack("<II", lang, 72)
blob_off = 88
tree += struct.pack("<IIII", va + blob_off, len(blob), 0, 0)
assert len(tree) == blob_off
sect = bytes(tree) + blob
vsize, rsize = len(sect), align(len(sect), oh.FileAlignment)

new_hdr = struct.pack("<8sIIIIIIHHI", b".rsrc", vsize, va, rsize, raw_end, 0, 0, 0, 0, 0x40000040)
data[hdr_off:hdr_off + 40] = new_hdr
data += sect + b"\0" * (rsize - vsize)
out = pefile.PE(data=bytes(data))
out.FILE_HEADER.NumberOfSections += 1
out.OPTIONAL_HEADER.SizeOfImage = align(va + vsize, oh.SectionAlignment)
out.OPTIONAL_HEADER.SizeOfInitializedData += rsize
out.OPTIONAL_HEADER.DATA_DIRECTORY[RES_DIR].VirtualAddress = va
out.OPTIONAL_HEADER.DATA_DIRECTORY[RES_DIR].Size = vsize
data = bytearray(out.write())
out = pefile.PE(data=bytes(data))
out.OPTIONAL_HEADER.CheckSum = out.generate_checksum()
data = bytes(out.write())

# verify: old sections unchanged, version strings readable
chk = pefile.PE(data=data)
for a, b in zip(pe.sections, chk.sections):
    assert a.get_data() == b.get_data() and a.Name == b.Name, a.Name
info = {k.decode(): v.decode() for fi in chk.FileInfo for e in fi for st in getattr(e, "StringTable", []) for k, v in st.entries.items()}
open(dst, "wb").write(data)
print(f"{dst}: .rsrc at RVA {va:#x}, {vsize} bytes; {info.get('CompanyName')} / {info.get('ProductName')} / {info.get('FileVersion')}")

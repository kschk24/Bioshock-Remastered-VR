#!/usr/bin/env python3
"""Find which [this+off] ctor sites write the FExec secondary vtable (EngineExecThis).

Usage: python3 tools/legacy_execthis.py <exe> <exec_fn_rva>
Finds the vtable slot holding exec_fn_rva, then all `C7 /0 [reg+disp8]` stores of
that vtable VA in .text and reports the disp8 (the this-offset).
"""
import re
import struct
import sys

path, exec_rva = sys.argv[1], int(sys.argv[2], 0)
d = open(path, "rb").read()
base = 0x10900000
pe = struct.unpack_from("<I", d, 0x3C)[0]
nsec = struct.unpack_from("<H", d, pe + 6)[0]
optsz = struct.unpack_from("<H", d, pe + 20)[0]
secs = []
for i in range(nsec):
    o = pe + 24 + optsz + i * 40
    nm = d[o:o + 8].rstrip(b"\0").decode()
    vs, va, rs, ra = struct.unpack_from("<IIII", d, o + 8)
    secs.append((nm, va, vs, ra, rs))
text = next(s for s in secs if s[0] == ".text")
exec_va = base + exec_rva
slot_rva = None
for nm, va, vs, ra, rs in secs:
    if nm not in (".rdata", ".data"):
        continue
    for v in range(ra, ra + rs - 4, 4):
        if struct.unpack_from("<I", d, v)[0] == exec_va:
            slot_rva = va + (v - ra)
            print(f"exec rva={exec_rva:#x} found as vtable slot rva={slot_rva:#x} ({nm})")
if slot_rva is None:
    sys.exit("exec not found in any vtable")
sec_va = base + slot_rva
tb = d[text[3]:text[3] + text[4]]
seen = set()
for m in re.finditer(struct.pack("<I", sec_va), tb):
    i = m.start()
    if i >= 3 and tb[i - 3] == 0xC7 and 0x40 <= tb[i - 2] <= 0x7F:
        off = tb[i - 1]
        if off not in seen:
            seen.add(off)
            print(f"  secondary vtable written at [reg+0x{off:02X}]  site rva={text[1]+i-3:#x}  -> EngineExecThis?=0x{off:02X}")

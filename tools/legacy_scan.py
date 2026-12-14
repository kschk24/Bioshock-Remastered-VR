#!/usr/bin/env python3
"""legacy_scan.py — locate the mod's storefront-sensitive RVAs in a new BioshockHD.exe.

Read-only static scan, string-anchored so it survives layout shifts (method from
docs/ENGINE-MAP.md). Usage:

    python3 tools/legacy_scan.py <path-to-BioshockHD.exe>

Prints candidate RVAs for:
  EngineExecRva   UGameEngine::Exec          (anchor: L"SERVERTRAVEL" push)
  EngineVtableRva UGameEngine primary vtable (anchor: RTTI ".?AVUGameEngine@@")
  EnginePtrRva    GEngine BSS global         (anchor: mov [bss],esi near ctor)
  EngineExecThis  FExec secondary-vtable offset on UGameEngine
  native table    count of int<Class>exec<Func> strings + a .data row locator
"""
import re
import struct
import sys


def load_pe(path):
    d = open(path, "rb").read()
    pe_off = struct.unpack_from("<I", d, 0x3C)[0]
    assert d[pe_off:pe_off + 4] == b"PE\0\0", "not a PE"
    machine, nsec = struct.unpack_from("<HH", d, pe_off + 4)
    opt_size = struct.unpack_from("<H", d, pe_off + 20)[0]
    opt_off = pe_off + 24
    magic = struct.unpack_from("<H", d, opt_off)[0]
    assert magic == 0x10B, "PE32+ not supported here"
    img_base = struct.unpack_from("<I", d, opt_off + 28)[0]
    sec_off = opt_off + opt_size
    secs = []
    for i in range(nsec):
        o = sec_off + i * 40
        name = d[o:o + 8].rstrip(b"\0").decode(errors="replace")
        vsize, vaddr, rsize, raddr = struct.unpack_from("<IIII", d, o + 8)
        secs.append(dict(name=name, vaddr=vaddr, vsize=vsize, raddr=raddr, rsize=rsize))
    return d, img_base, secs


def sec_of(secs, rva):
    for s in secs:
        if s["vaddr"] <= rva < s["vaddr"] + max(s["vsize"], s["rsize"]):
            return s
    return None


def rva_to_off(secs, rva):
    s = sec_of(secs, rva)
    return None if s is None else s["raddr"] + (rva - s["vaddr"])


def find_all(d, pat, limit=50):
    return [m.start() for m in re.finditer(re.escape(pat), d)][:limit]


def fn_start(d, secs, off):
    """Walk back from a code offset to the nearest 55 8B EC prologue."""
    lo = max(0, off - 0x400)
    seg = d[lo:off + 1]
    idx = seg.rfind(b"\x55\x8b\xec")
    return None if idx < 0 else lo + idx


def main(path):
    d, base, secs = load_pe(path)
    print(f"file={path}")
    print(f"size={len(d)} base={base:#x}")
    for s in secs:
        print(f"  sec {s['name']:8s} vaddr={s['vaddr']:#x} vsize={s['vsize']:#x}")

    text = next(s for s in secs if s["name"] == ".text")
    rdata = next(s for s in secs if s["name"] == ".rdata")
    data = next(s for s in secs if s["name"] == ".data")

    def va_of(off):
        for s in secs:
            if s["raddr"] <= off < s["raddr"] + s["rsize"]:
                return base + s["vaddr"] + (off - s["raddr"]), s["name"]
        return None, None

    # ---- Anchor 1: L"SERVERTRAVEL" wide string in .rdata ----
    needle = "SERVERTRAVEL".encode("utf-16-le")
    hits = [off for off in find_all(d, needle, 10)
            if rdata["raddr"] <= off < rdata["raddr"] + rdata["rsize"]]
    print(f"\n[anchor] L\"SERVERTRAVEL\" .rdata file offsets: {[hex(h) for h in hits]}")
    for h in hits:
        str_va = base + (rdata["vaddr"] + (h - rdata["raddr"]))
        str_rva = str_va - base
        # push imm32 of the string VA: 68 <va32>
        push = struct.pack("<BI", 0x68, str_va)
        psites = [off for off in find_all(d, push, 20)
                  if text["raddr"] <= off < text["raddr"] + text["rsize"]]
        for p in psites:
            p_rva = text["vaddr"] + (p - text["raddr"])
            fs = fn_start(d, secs, p)
            if fs is not None:
                exec_rva = text["vaddr"] + (fs - text["raddr"])
                print(f"  str_rva={str_rva:#x} push@rva={p_rva:#x} -> fn_start(EngineExecRva?) rva={exec_rva:#x}")

    # ---- Anchor 4: vtable via the Exec function pointer ----
    # UGameEngine::Exec is the sole slot of the FExec secondary vtable, which sits
    # 0xC below the primary vtable (validated on GOG: Exec 0x2C67B0 -> slot 0xDB97E8,
    # primary 0xDB97F4). So: dword == exec VA in a data section -> slot -> primary = slot + 0xC.
    exec_vas = set()
    needle2 = "SERVERTRAVEL".encode("utf-16-le")
    for h in [off for off in find_all(d, needle2, 10)
              if rdata["raddr"] <= off < rdata["raddr"] + rdata["rsize"]]:
        sva = base + rdata["vaddr"] + (h - rdata["raddr"])
        for p in [off for off in find_all(d, struct.pack("<BI", 0x68, sva), 20)
                  if text["raddr"] <= off < text["raddr"] + text["rsize"]]:
            fs = fn_start(d, secs, p)
            if fs is not None:
                exec_vas.add(base + text["vaddr"] + (fs - text["raddr"]))
    for eva in exec_vas:
        for s in secs:
            if s["name"] not in (".rdata", ".data"):
                continue
            for v in range(s["raddr"], s["raddr"] + s["rsize"] - 4, 4):
                if struct.unpack_from("<I", d, v)[0] == eva:
                    slot_rva = s["vaddr"] + (v - s["raddr"])
                    print(f"[vtable] exec rva={eva-base:#x} found as vtable slot rva={slot_rva:#x} ({s['name']}) -> EngineVtableRva? rva={slot_rva+0xC:#x}, EngineExecThis?=0x40")

    # ---- Anchor 5: frame-delta function (kDelta_FnOff) ----
    # Behavior: scales delta by TimeDilation, clamps to [0, 0.4f], stores at this+0xC8,
    # then virtual advance. Anchor: .text refs to the 0.4f constant (0x3ECCCCCD) near
    # a store to [reg+0xC8] (89 /r with disp8 0xC8).
    clamp = struct.pack("<f", 0.4)
    allc = find_all(d, clamp, 1000)
    print(f"[delta] 0.4f byte-pattern total hits: {len(allc)}")
    for c in find_all(d, clamp, 20):
        cva, csec = va_of(c)
        if cva is None or csec != ".rdata":
            continue
        refs = [p for p in find_all(d, struct.pack("<I", cva), 200)
                if text["raddr"] <= p < text["raddr"] + text["rsize"]]
        if refs:
            print(f"[delta] 0.4f const rva={cva-base:#x} ({csec}) .text refs: {len(refs)} at {[hex(text['vaddr']+(p-text['raddr'])) for p in refs[:8]]}")
        for p in refs[:40]:
            lo = max(text["raddr"], p - 0x100)
            hi = min(text["raddr"] + text["rsize"], p + 0x100)
            if re.search(rb"[\x89\xd9][\x80-\xbf]\xc8\x00\x00\x00", d[lo:hi]):
                fs = fn_start(d, secs, p)
                if fs is not None:
                    print(f"[delta] 0.4f const rva={cva-base:#x} ref@rva={text['vaddr']+(p-text['raddr']):#x} store+0xC8 nearby -> kDelta_FnOff? rva={text['vaddr']+(fs-text['raddr']):#x}")

    # ---- Anchor 6: delta-function signature (from CameraHook.cpp kDeltaSig) ----
    kDeltaSig = bytes([
        0x55,0x8B,0xEC,0x6A,0xFF,0x68,0x00,0x00,0x00,0x00,0x64,0xA1,0x00,0x00,0x00,
        0x00,0x50,0x64,0x89,0x25,0x00,0x00,0x00,0x00,0x83,0xEC,0x44,0x53,0x56,0x8B,
        0xF1,0xC7,0x45,0xE4,0x00,0x00,0x00,0x00,0x57,0x89,0x75,0xDC,0x8B,0x46,0x44,
        0x8B,0x38])
    mask = b"xxxxxx????" + b"x" * 37
    assert len(mask) == len(kDeltaSig)
    hits6 = []
    tb = d[text["raddr"]:text["raddr"] + text["rsize"]]
    for i in range(len(tb) - len(kDeltaSig)):
        if all(mask[j] == 0x3F or tb[i + j] == kDeltaSig[j] for j in range(len(kDeltaSig))):
            hits6.append(text["vaddr"] + i)
        if len(hits6) > 5:
            break
    print(f"[delta-sig] matches: {[hex(h) for h in hits6]}")

    # ---- Anchor 2: RTTI type descriptor .?AVUGameEngine@@ -> vtable ----
    # Type descriptor may live in .rdata OR .data on this build; search everywhere.
    for t in find_all(d, b".?AVUGameEngine@@", 10):
        td_va, tsec = va_of(t)
        if td_va is None:
            continue
        for c in find_all(d, struct.pack("<I", td_va), 10):
            col_off = c - 12  # pTypeDescriptor sits at COL+12
            col_va, csec = va_of(col_off)
            if col_va is None:
                continue
            # vtable address point = any dword (any section) storing a pointer within 32 bytes of the COL
            for s in secs:
                for v in range(s["raddr"], s["raddr"] + s["rsize"] - 4, 4):
                    val = struct.unpack_from("<I", d, v)[0]
                    if col_va - 0x20 <= val <= col_va + 0x20:
                        vt_rva = s["vaddr"] + (v - s["raddr"])
                        print(f"[rtti] typeDesc rva={td_va-base:#x} ({tsec}) col rva={col_va-base:#x} -> EngineVtableRva? rva={vt_rva:#x} (in {s['name']})")

    # ---- Anchor 3: GEngine store mov [bss], esi = 89 35 <imm32> ----
    bss_like = [s for s in secs if s["name"] in (".bss", ".data")]
    stores = []
    for m in re.finditer(rb"\x89\x35....", d):
        off = m.start()
        if not (text["raddr"] <= off < text["raddr"] + text["rsize"]):
            continue
        imm = struct.unpack_from("<I", d, off + 2)[0]
        if any(base + s["vaddr"] <= imm < base + s["vaddr"] + max(s["vsize"], s["rsize"]) for s in bss_like):
            stores.append((text["vaddr"] + (off - text["raddr"]), imm))
    # GEngine per ENGINE-MAP: the ONLY store to the target, and read constantly.
    from collections import defaultdict
    by_target = defaultdict(list)
    for rva, imm in stores:
        by_target[imm].append(rva)
    text_bytes = d[text["raddr"]:text["raddr"] + text["rsize"]]
    ranked = []
    for imm, sites in by_target.items():
        if len(sites) != 1:
            continue  # GEngine has exactly one store
        n = text_bytes.count(struct.pack("<I", imm))
        ranked.append((n, sites[0], imm))
    ranked.sort(reverse=True)
    print(f"\n[anchor] single-store mov [bss],esi candidates ranked by .text ref count (top 10 of {len(stores)} stores):")
    for n, rva, imm in ranked[:10]:
        # structural check per ENGINE-MAP: a call (E8) shortly before the store,
        # and a virtual call at slot 0xEC (FF 90 EC 00 00 00 / FF 50 EC) right after
        off = rva_to_off(secs, rva)
        before = d[max(0, off - 0x40):off]
        after = d[off + 6:off + 6 + 0x30]
        has_call = b"\xe8" in before
        init_virt = re.search(rb"\xff[\x50-\x57\x90-\x97]\xec\x00\x00\x00", after) is not None
        mark = " <== factory+Init(0xEC) pattern" if (has_call and init_virt) else ""
        print(f"  refs={n:5d} site rva={rva:#x} -> target VA {imm:#x} rva={imm-base:#x} (EnginePtrRva?){mark}")

    # ---- Native table: int<Class>exec<Func> UTF-16 strings + .data rows ----
    wide_hits = []
    pat = re.compile(rb"(?:i[nt](?:[\x20-\x7e]\x00){3,60}?exec(?:[\x20-\x7e]\x00){3,60}?)\x00\x00")
    for m in pat.finditer(d):
        off = m.start()
        if rdata["raddr"] <= off < rdata["raddr"] + rdata["rsize"]:
            wide_hits.append(off)
    print(f"\n[native] int<Class>exec<Func> UTF-16 strings in .rdata: {len(wide_hits)}")
    for probe in ("execGetPropertyTextByName", "execGetFlashGUIController"):
        for prefix in ("intUObject", "intALevelInfo"):
            needle2 = (prefix + probe).encode("utf-16-le")
            hs = [o for o in find_all(d, needle2, 5) if rdata["raddr"] <= o < rdata["raddr"] + rdata["rsize"]]
            for h in hs:
                sva = base + rdata["vaddr"] + (h - rdata["raddr"])
                rowpat = struct.pack("<I", sva)
                rows = [o for o in find_all(d, rowpat, 5) if data["raddr"] <= o < data["raddr"] + data["rsize"]]
                for r in rows:
                    print(f"  {prefix}{probe}: str rva={sva-base:#x} -> .data row rva={data['vaddr']+(r-data['raddr']):#x}")


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "--hex":
        d, base, secs = load_pe(sys.argv[2])
        rva = int(sys.argv[3], 0)
        n = int(sys.argv[4], 0) if len(sys.argv) > 4 else 0x100
        off = rva_to_off(secs, rva)
        chunk = d[off:off + n]
        for i in range(0, len(chunk), 16):
            row = chunk[i:i + 16]
            print(f"{rva + i:#x}: {' '.join(f'{b:02x}' for b in row)}")
        sys.exit(0)
    main(sys.argv[1])

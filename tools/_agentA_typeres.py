#!/usr/bin/env python3
"""Offline Il2CppType resolver for Lien Quan (libil2cpp.so + .rela.dyn + metadata v29).

Rebuilds the runtime-relocated type table without a device:
  types array VA 0xa366780 (89041 entries) -> addend from .rela.dyn -> Il2CppType struct VA
  Il2CppType { u64 klassIndex/ptr; u32 attrs:16,type:8,mods:6,byref:1,pinned:1; u32 }
For CLASS/VALUETYPE the on-disk u64 is the TypeDefinitionIndex.
For SZARRAY/BYREF/PTR the on-disk u64 is a VA (or reloc addend) pointing to element Il2CppType
or Il2CppArrayType.
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import metadata_parser as mp  # noqa: E402

SO_PATH = r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_android\libil2cpp.so"
META_PATH = mp.DEFAULT_META
TYPES_ARRAY_VA = 0xA366780
TYPES_COUNT = 89041

TYPE_ENUM = {
    0x00: "END", 0x01: "Void", 0x02: "Boolean", 0x03: "Char", 0x04: "SByte", 0x05: "Byte",
    0x06: "Int16", 0x07: "UInt16", 0x08: "Int32", 0x09: "UInt32", 0x0a: "Int64", 0x0b: "UInt64",
    0x0c: "Single", 0x0d: "Double", 0x0e: "String", 0x0f: "PTR", 0x10: "BYREF", 0x11: "VALUETYPE",
    0x12: "CLASS", 0x13: "VAR", 0x14: "ARRAY", 0x15: "GENERICINST", 0x16: "TYPEDBYREF",
    0x18: "IntPtr", 0x19: "UIntPtr", 0x1b: "FNPTR", 0x1c: "Object", 0x1d: "SZARRAY", 0x1e: "MVAR",
}
PRIM = {0x01: "System.Void", 0x02: "System.Boolean", 0x03: "System.Char", 0x04: "System.SByte",
        0x05: "System.Byte", 0x06: "System.Int16", 0x07: "System.UInt16", 0x08: "System.Int32",
        0x09: "System.UInt32", 0x0a: "System.Int64", 0x0b: "System.UInt64", 0x0c: "System.Single",
        0x0d: "System.Double", 0x0e: "System.String", 0x1c: "System.Object", 0x18: "System.IntPtr",
        0x19: "System.UIntPtr"}

SO = open(SO_PATH, "rb").read()
MD = mp.Metadata(META_PATH)


def _build_ph():
    e_phoff = struct.unpack_from("<Q", SO, 32)[0]
    n = struct.unpack_from("<H", SO, 56)[0]
    segs = []
    for i in range(n):
        typ, flags, off, va, pa, fsz, msz, al = struct.unpack_from("<IIQQQQQQ", SO, e_phoff + i * 56)
        if typ == 1:
            segs.append((va, off, fsz, msz))
    return segs


_SEGS = _build_ph()


def va2off(va: int) -> int | None:
    for v, off, fsz, msz in _SEGS:
        if v <= va < v + fsz:
            return off + (va - v)
    return None


class OfflineTypes:
    def __init__(self):
        self.md = MD
        # Load .rela.dyn (only RELATIVE relocs needed; store r_offset -> addend)
        rela_off, rela_size = 0x18008, 0x15E7D20
        self.reloc: dict[int, int] = {}
        for i in range(rela_size // 24):
            ro, info, add = struct.unpack_from("<QQq", SO, rela_off + i * 24)
            if info == 0x403:
                self.reloc[ro] = add
        self.ptr: list[int] = []
        for i in range(TYPES_COUNT):
            self.ptr.append(self.reloc.get(TYPES_ARRAY_VA + 8 * i, 0))
        self.cache: dict[int, str] = {}

    def read_struct(self, tva: int) -> tuple[int, int]:
        off = va2off(tva)
        if off is None or off + 12 > len(SO):
            return 0, 0
        if tva in self.reloc:
            k = self.reloc[tva]
            bits = struct.unpack_from("<I", SO, off + 8)[0]
        else:
            k, bits = struct.unpack_from("<QI", SO, off)
        return k, bits

    def resolve_va(self, tva: int, depth: int = 0) -> str:
        if depth > 8:
            return "..."
        k, bits = self.read_struct(tva)
        typ = (bits >> 16) & 0xFF
        if typ in (0x11, 0x12):
            if 0 <= k < len(self.md.types):
                return self.md.types[k].fullname
            return f"<td#{k}>"
        if typ in PRIM:
            return PRIM[typ]
        if typ == 0x1D:  # SZARRAY
            return self.resolve_va(k, depth + 1) + "[]"
        if typ == 0x10:  # BYREF
            return self.resolve_va(k, depth + 1) + "&"
        if typ == 0x0F:  # PTR
            return self.resolve_va(k, depth + 1) + "*"
        if typ == 0x15:  # GENERICINST: k points to Il2CppGenericClass/GenericInst
            return self.resolve_generic(k, depth + 1)
        if typ == 0x14:  # ARRAY
            return self.resolve_va(k, depth + 1) + "[,]"
        if typ in (0x13, 0x1E):  # VAR/MVAR
            return f"<{TYPE_ENUM.get(typ)}#{k}>"
        return f"<{TYPE_ENUM.get(typ, hex(typ))} k=0x{k:x} idx?>"

    def resolve_generic(self, gva: int, depth: int) -> str:
        # Il2CppGenericClass { const Il2CppType* type; Il2CppGenericContext {class_inst, method_inst}; ... }
        tdef_va = self.reloc.get(gva)
        if not tdef_va:
            return f"<gen 0x{gva:x}>"
        base = self.resolve_va(tdef_va, depth + 1)
        inst_va = self.reloc.get(gva + 8)
        args: list[str] = []
        if inst_va:
            off = va2off(inst_va)
            if off is not None and off + 16 <= len(SO):
                argc = struct.unpack_from("<I", SO, off)[0]
                argv_va = self.reloc.get(inst_va + 8)
                if argv_va and 0 < argc <= 8:
                    for i in range(argc):
                        a = self.reloc.get(argv_va + 8 * i)
                        if a:
                            args.append(self.resolve_va(a, depth + 1))
        if args:
            # strip `N arity suffix for readability
            import re as _re
            short = _re.sub(r"`\d+$", "", base)
            return f"{short}<{', '.join(args)}>"
        return base

    def resolve(self, idx: int) -> str:
        if idx in self.cache:
            return self.cache[idx]
        if idx == 0 or idx >= len(self.ptr):
            out = f"<type#{idx}>"
        else:
            tva = self.ptr[idx]
            if tva == 0:
                out = f"<type#{idx}:null>"
            else:
                out = self.resolve_va(tva)
        self.cache[idx] = out
        return out


_INST: OfflineTypes | None = None


def get() -> OfflineTypes:
    global _INST
    if _INST is None:
        _INST = OfflineTypes()
    return _INST


if __name__ == "__main__":
    T = get()
    for a in sys.argv[1:]:
        i = int(a)
        tva = T.ptr[i]
        k, bits = T.read_struct(tva)
        print(i, "va", hex(tva), "k", hex(k), "bits", hex(bits), "->", T.resolve(i))

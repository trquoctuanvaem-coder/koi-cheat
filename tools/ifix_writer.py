#!/usr/bin/env python3
"""Serialize IFixBinary tro lai byte stream + helper chinh sua methods/fix_infos.

Dung cho HeroSkin_N.bin (plaintext sau khi decrypt HeroSkin_N.bytes).
"""
from __future__ import annotations

import struct
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
import ifix_codec as ic  # noqa: E402


def _vint(n: int) -> bytes:
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def _wstr(s: str) -> bytes:
    b = s.encode("utf-8")
    return _vint(len(b)) + b


def _wint_list(vals: list[int]) -> bytes:
    return struct.pack("<i", len(vals)) + struct.pack(f"<{len(vals)}i", *vals) if vals else struct.pack("<i", 0)


def _wsig(sig: ic.ExternMethodSig) -> bytes:
    out = bytearray()
    out += struct.pack("<B", 1 if sig.is_generic else 0)
    out += struct.pack("<i", sig.decl_type)
    out += _wstr(sig.name)
    if sig.is_generic:
        out += _wint_list(list(sig.gen_args))
        out += struct.pack("<i", len(sig.params))
        for p in sig.params:
            if isinstance(p, str):
                out += b"\x01" + _wstr(p)
            else:
                out += b"\x00" + struct.pack("<i", p)
    else:
        out += _wint_list([int(p) for p in sig.params])
    return bytes(out)


def serialize(b: ic.IFixBinary) -> bytes:
    out = bytearray()
    out += struct.pack("<Q", ic.IFIX_MAGIC)
    out += _wstr(b.interface_bridge)
    out += struct.pack("<i", len(b.extern_types))
    for t in b.extern_types:
        out += _wstr(t)
    out += struct.pack("<i", len(b.methods))
    for m in b.methods:
        out += struct.pack("<i", len(m.insns))
        for code, operand in m.insns:
            out += struct.pack("<ii", code, operand)
        out += struct.pack("<i", len(m.ehs))
        for eh in m.ehs:
            out += struct.pack("<6i", *eh)
    out += struct.pack("<i", len(b.extern_methods))
    for sig in b.extern_methods:
        out += _wsig(sig)
    out += struct.pack("<i", len(b.intern_strings))
    for s in b.intern_strings:
        out += _wstr(s)
    out += struct.pack("<i", len(b.fields))
    for f in b.fields:
        out += struct.pack("<B", 1 if f.is_new else 0)
        out += struct.pack("<i", f.decl_type)
        out += _wstr(f.name)
        if f.is_new:
            out += struct.pack("<ii", f.field_type if f.field_type is not None else 0,
                               f.cctor if f.cctor is not None else 0)
    out += struct.pack("<i", len(b.static_fields))
    for tix, cctor in b.static_fields:
        out += struct.pack("<ii", tix, cctor)
    out += struct.pack("<i", len(b.anonymous_store))
    for a in b.anonymous_store:
        out += _wint_list(a["field_types"])
        out += struct.pack("<ii", a["ctor_id"], a["ctor_pnum"])
        out += _wint_list(a["ifaces"])
        out += _wint_list(a["vtable"])
    out += _wstr(b.wrappers_manager_impl)
    out += _wstr(b.assembly_name)
    out += struct.pack("<i", len(b.fix_infos))
    for f in b.fix_infos:
        out += _wsig(f.sig)
        out += struct.pack("<i", f.method_id)
    out += struct.pack("<i", len(b.new_fix_infos))
    for f in b.new_fix_infos:
        out += _wsig(f.sig)
        out += struct.pack("<i", f.method_id)
    return bytes(out)


def load_plain(path: str) -> ic.IFixBinary:
    return ic.parse(Path(path).read_bytes())


if __name__ == "__main__":
    base = r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_plain"
    for i in (1, 2, 3, 4):
        p = Path(base) / f"HeroSkin_{i}.bin"
        raw = p.read_bytes()
        b = ic.parse(raw)
        rt = serialize(b)
        print(f"HeroSkin_{i}: size={len(raw)} roundtrip={'IDENTICAL' if rt == raw else 'DIFF(' + str(len(rt)) + ')'}")
        if rt != raw:
            for k in range(min(len(rt), len(raw))):
                if rt[k] != raw[k]:
                    print("  first diff at", k, hex(raw[k]), hex(rt[k]))
                    break

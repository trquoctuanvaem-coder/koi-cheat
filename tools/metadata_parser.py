#!/usr/bin/env python3
"""Parser metadata IL2CPP v29 cho Lien Quan Mobile (header da giai ma boi decode_metadata_header.py).

Cac field header theo chuan v29 sau khi chay ham decode 0x36c0e20 trong libil2cpp.so.
Luu y: stringLiteralOffset/Size (field 2,3) bi obfuscate -> bo qua, khong can cho ten type/method.
"""
from __future__ import annotations

import argparse
import struct
import sys
from dataclasses import dataclass

DEFAULT_META = r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_android\global_metadata_decoded.dat"

# offsets trong Il2CppGlobalMetadataHeader (v29)
HDR_FIELDS = [
    "sanity", "version",
    "stringLiteralOffset", "stringLiteralSize",
    "stringLiteralDataOffset", "stringLiteralDataSize",
    "stringOffset", "stringSize",
    "eventsOffset", "eventsSize",
    "propertiesOffset", "propertiesSize",
    "methodsOffset", "methodsSize",
    "parameterDefaultValuesOffset", "parameterDefaultValuesSize",
    "fieldDefaultValuesOffset", "fieldDefaultValuesSize",
    "fieldAndParameterDefaultValueDataOffset", "fieldAndParameterDefaultValueDataSize",
    "fieldMarshaledSizesOffset", "fieldMarshaledSizesSize",
    "parametersOffset", "parametersSize",
    "fieldsOffset", "fieldsSize",
    "genericParametersOffset", "genericParametersSize",
    "genericParameterConstraintsOffset", "genericParameterConstraintsSize",
    "genericContainersOffset", "genericContainersSize",
    "nestedTypesOffset", "nestedTypesSize",
    "interfacesOffset", "interfacesSize",
    "vtableMethodsOffset", "vtableMethodsSize",
    "interfaceOffsetsOffset", "interfaceOffsetsSize",
    "typeDefinitionsOffset", "typeDefinitionsSize",
    "imagesOffset", "imagesSize",
    "assembliesOffset", "assembliesSize",
    "fieldRefsOffset", "fieldRefsSize",
    "referencedAssembliesOffset", "referencedAssembliesSize",
    "attributesInfoOffset", "attributesInfoCount",
    "attributeTypesOffset", "attributeTypesCount",
    "attributeDataOffset", "attributeDataSize",
    "attributeDataRangeOffset", "attributeDataRangeSize",
    "unresolvedVirtualCallParameterTypesOffset", "unresolvedVirtualCallParameterTypesSize",
    "unresolvedVirtualCallParameterRangesOffset", "unresolvedVirtualCallParameterRangesSize",
    "windowsRuntimeTypeNamesOffset", "windowsRuntimeTypeNamesSize",
    "windowsRuntimeStringsOffset", "windowsRuntimeStringsSize",
    "exportedTypeDefinitionsOffset", "exportedTypeDefinitionsSize",
]

METHOD_FMT = "<IIIIIIHHHH"
METHOD_SIZE = struct.calcsize(METHOD_FMT)  # 32
FIELD_FMT = "<III"
FIELD_SIZE = struct.calcsize(FIELD_FMT)  # 12
PARAM_FMT = "<III"
PARAM_SIZE = struct.calcsize(PARAM_FMT)  # 12
IMAGE_FMT = "<IiiIiIiiIi"  # nameIndex, assemblyIndex, typeStart, typeCount, exportedTypeStart, exportedTypeCount, entryPointIndex, token, customAttributeStart, customAttributeCount
IMAGE_SIZE = 40
TYPE_FMT = "<II" + "i" * 5 + "I" + "i" * 8 + "H" * 8 + "II"
TYPE_SIZE = struct.calcsize(TYPE_FMT)  # 88


@dataclass
class TypeDef:
    index: int
    name: str
    namespace: str
    byval: int
    declaring: int
    parent: int
    element: int
    generic_container: int
    flags: int
    field_start: int
    method_start: int
    event_start: int
    property_start: int
    nested_start: int
    interfaces_start: int
    vtable_start: int
    iface_offsets_start: int
    method_count: int
    property_count: int
    field_count: int
    event_count: int
    nested_count: int
    vtable_count: int
    interfaces_count: int
    interface_offsets_count: int
    bitfield: int
    token: int

    @property
    def fullname(self) -> str:
        return f"{self.namespace}.{self.name}" if self.namespace else self.name


@dataclass
class MethodDef:
    index: int
    name: str
    declaring_type: int
    return_type: int
    parameter_start: int
    generic_container: int
    token: int
    flags: int
    iflags: int
    slot: int
    parameter_count: int


class Metadata:
    def __init__(self, path: str):
        self.data = open(path, "rb").read()
        vals = struct.unpack_from("<" + "I" * 64, self.data, 0)
        self.fields = dict(zip(HDR_FIELDS, vals))
        f = self.fields
        self.str_base = f["stringOffset"]
        self.str_size = f["stringSize"]
        self._str_cache: dict[int, str] = {}
        self._types: list[TypeDef] | None = None
        self._methods: list[MethodDef] | None = None
        self._string_literals: list[tuple[int, int]] | None = None

    # ---------- strings ----------
    def string(self, idx: int) -> str:
        if idx in self._str_cache:
            return self._str_cache[idx]
        if idx < 0 or idx >= self.str_size:
            s = f"<bad:{idx}>"
        else:
            start = self.str_base + idx
            end = self.data.find(b"\x00", start, self.str_base + self.str_size)
            if end < 0:
                end = self.str_base + self.str_size
            try:
                s = self.data[start:end].decode("utf-8", "replace")
            except Exception:
                s = f"<err:{idx}>"
        self._str_cache[idx] = s
        return s

    # ---------- types ----------
    @property
    def types(self) -> list[TypeDef]:
        if self._types is None:
            f = self.fields
            off = f["typeDefinitionsOffset"]
            size = f["typeDefinitionsSize"]
            count = size // TYPE_SIZE
            res = []
            for i in range(count):
                p = off + i * TYPE_SIZE
                v = struct.unpack_from(TYPE_FMT, self.data, p)
                res.append(TypeDef(
                    i, self.string(v[0]), self.string(v[1]), v[2], v[3], v[4], v[5],
                    v[6], v[7], v[8], v[9], v[10], v[11], v[12], v[13], v[14], v[15],
                    *v[16:24], v[24], v[25],
                ))
            self._types = res
        return self._types

    # ---------- methods ----------
    @property
    def methods(self) -> list[MethodDef]:
        if self._methods is None:
            f = self.fields
            off = f["methodsOffset"]
            size = f["methodsSize"]
            count = size // METHOD_SIZE
            res = []
            for i in range(count):
                v = struct.unpack_from(METHOD_FMT, self.data, off + i * METHOD_SIZE)
                res.append(MethodDef(i, self.string(v[0]), v[1], v[2], v[3], v[4], v[5], v[6], v[7], v[8], v[9]))
            self._methods = res
        return self._methods

    # ---------- images ----------
    def images(self) -> list[dict]:
        f = self.fields
        off = f["imagesOffset"]
        count = f["imagesSize"] // IMAGE_SIZE
        out = []
        for i in range(count):
            v = struct.unpack_from(IMAGE_FMT, self.data, off + i * IMAGE_SIZE)
            out.append(dict(index=i, name=self.string(v[0]), assembly=v[1], type_start=v[2],
                            type_count=v[3] & 0xffffffff, entry=v[6]))
        return out

    def type_image(self, t: TypeDef) -> str:
        for im in self.images():
            if im["type_start"] <= t.index < im["type_start"] + im["type_count"]:
                return im["name"]
        return "?"

    # ---------- methods of a type ----------
    def methods_of(self, t: TypeDef) -> list[MethodDef]:
        return self.methods[t.method_start:t.method_start + t.method_count]

    def fields_of(self, t: TypeDef) -> list[tuple[int, str, int, int]]:
        off = self.fields["fieldsOffset"]
        out = []
        for k in range(t.field_count):
            ni, ti, tok = struct.unpack_from(FIELD_FMT, self.data, off + (t.field_start + k) * FIELD_SIZE)
            out.append((t.field_start + k, self.string(ni), ti, tok))
        return out

    def params_of(self, m: MethodDef) -> list[tuple[int, str, int]]:
        off = self.fields["parametersOffset"]
        out = []
        for k in range(m.parameter_count):
            ni, tok, ti = struct.unpack_from(PARAM_FMT, self.data, off + (m.parameter_start + k) * PARAM_SIZE)
            out.append((m.parameter_start + k, self.string(ni), ti))
        return out

    # ---------- string literals (may be invalid due to obfuscation) ----------
    def string_literals(self) -> list[tuple[int, int]] | None:
        off = self.fields["stringLiteralOffset"]
        size = self.fields["stringLiteralSize"]
        if off + size > len(self.data) or off == 0:
            return None
        out = []
        for i in range(size // 8):
            length, doff = struct.unpack_from("<II", self.data, off + i * 8)
            out.append((length, doff))
        return out

    def literal(self, index: int) -> str | None:
        lits = self.string_literals()
        if lits is None or index >= len(lits):
            return None
        length, doff = lits[index]
        base = self.fields["stringLiteralDataOffset"]
        if base + doff + length > len(self.data) or length > 4096:
            return None
        return self.data[base + doff:base + doff + length].decode("utf-8", "replace")


def parse_method_sig(md: Metadata, m: MethodDef) -> str:
    ps = ", ".join(f"{p[1] or '?'}" for p in md.params_of(m))
    return f"{m.name}({ps})"


def cmd_info(md: Metadata, args):
    print(f"metadata size={len(md.data)} types={len(md.types)} methods={len(md.methods)}")
    print("images:")
    for im in md.images():
        print(f"  [{im['index']:3d}] {im['name']:45s} types={im['type_count']:6d} start={im['type_start']}")
    lits = md.string_literals()
    print("stringLiteral:", "INVALID/OBFUSCATED" if lits is None else f"{len(lits)} entries")


def cmd_search(md: Metadata, args):
    pats = [p.lower() for p in args.pattern]
    limit = args.limit
    shown = 0
    for t in md.types:
        fn = t.fullname
        if all(p in fn.lower() for p in pats):
            img = md.type_image(t)
            print(f"[{t.index:5d}] {img:35s} {fn}  methods={t.method_count} fields={t.field_count}")
            shown += 1
            if shown >= limit:
                print("... (limit)")
                break
    print(f"-- {shown} types matched --")


def cmd_methods(md: Metadata, args):
    pats = [p.lower() for p in args.pattern]
    shown = 0
    for t in md.types:
        fn = t.fullname
        if all(p in fn.lower() for p in pats):
            print(f"\n== [{t.index}] {fn} ({md.type_image(t)}) fields={t.field_count} methods={t.method_count}")
            for m in md.methods_of(t):
                print(f"   m[{m.index:6d}] {parse_method_sig(md, m)} flags=0x{m.flags:x} slot={m.slot}")
            for fi, fname, ftype, ftok in md.fields_of(t)[:args.max_fields]:
                print(f"   f[{fi:6d}] {fname} type={ftype}")
            shown += 1
            if shown >= args.limit:
                break


def cmd_class(md: Metadata, args):
    idx = None
    if args.index is not None:
        idx = args.index
    else:
        for t in md.types:
            if t.fullname == args.name or t.name == args.name:
                idx = t.index
                break
    if idx is None:
        print("not found")
        return
    t = md.types[idx]
    print(f"[{t.index}] {t.fullname} image={md.type_image(t)} flags=0x{t.flags:x} token=0x{t.token:08x}")
    print(f"byval={t.byval} declaring={t.declaring} parent={t.parent} generic={t.generic_container} methods={t.method_count} fields={t.field_count}")
    print("fields:")
    for fi, fname, ftype, ftok in md.fields_of(t):
        print(f"  f[{fi:6d}] {fname} type={ftype}")
    print("methods:")
    for m in md.methods_of(t):
        print(f"  m[{m.index:6d}] {parse_method_sig(md, m)} flags=0x{m.flags:x} iflags=0x{m.iflags:x} slot={m.slot} tok=0x{m.token:08x}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--meta", default=DEFAULT_META)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("info")
    p = sub.add_parser("search")
    p.add_argument("pattern", nargs="+")
    p.add_argument("--limit", type=int, default=200)
    p = sub.add_parser("methods")
    p.add_argument("pattern", nargs="+")
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--max-fields", type=int, default=50)
    p = sub.add_parser("class")
    p.add_argument("--index", type=int)
    p.add_argument("--name")

    args = ap.parse_args()
    md = Metadata(args.meta)
    if args.cmd == "info":
        cmd_info(md, args)
    elif args.cmd == "search":
        cmd_search(md, args)
    elif args.cmd == "methods":
        cmd_methods(md, args)
    elif args.cmd == "class":
        cmd_class(md, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

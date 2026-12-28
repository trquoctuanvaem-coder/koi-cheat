#!/usr/bin/env python3
"""Parser for InjectFix (IFix) hotfix binaries.

Used for the plaintext inside Liên Quân's `Thanos/HeroSkin_N.bytes`
(after `tools/heroskin_codec.py decrypt`).

Binary layout (little-endian unless noted):

    u64   magic = 0x1FD45F460E2CDBD0
    str   interface_bridge
    i32   n_extern_types; str * n
    i32   n_methods
          per method:
            i32 n_insns; (i32 code, i32 operand) * n
            i32 n_ehs;   (6 x i32) * n
    i32   n_extern_methods; ExternMethodSig * n
    i32   n_intern_strings; str * n
    i32   n_fields
          per field:
            u8 is_new; i32 decl_type; str name
            if is_new: i32 field_type; i32 cctor
    i32   n_static_fields; (i32 type_idx, i32 field_idx) * n
    i32   n_anonymous
          per entry: i32 n_ftypes + i32*n, i32 ctor_id, i32 ctor_pnum,
                     i32 n_ifaces + i32*n, i32 n_vtable + i32*n
    str   wrappers_manager_impl
    str   assembly_name
    i32   n_fix_infos; per: ExternMethodSig, i32 method_id
    i32   n_new_fix_infos; per: ExternMethodSig, i32 method_id

    str   = 7-bit-encoded byte length + UTF-8 bytes
    ExternMethodSig:
      u8 is_generic; i32 decl_type; str name
      if is_generic:
        i32 n_gen_args; i32 * n
        i32 n_params; per param: u8 is_generic_param
            if 1: str type_name
            else: i32 type_index
      else:
        i32 n_params; i32 * n

Usage:
    python tools/ifix_codec.py info plain.bin [--limit N]
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

IFIX_MAGIC = 0x1FD45F460E2CDBD0


class ParseError(ValueError):
    pass


class Reader:
    def __init__(self, data: bytes) -> None:
        self.data = data
        self.pos = 0

    def remaining(self) -> int:
        return len(self.data) - self.pos

    def need(self, n: int) -> None:
        if n < 0 or self.pos + n > len(self.data):
            raise ParseError(f"unexpected EOF at {self.pos} (need {n}, left {self.remaining()})")

    def u8(self) -> int:
        self.need(1)
        v = self.data[self.pos]
        self.pos += 1
        return v

    def i32(self) -> int:
        self.need(4)
        (v,) = struct.unpack_from("<i", self.data, self.pos)
        self.pos += 4
        return v

    def u32(self) -> int:
        self.need(4)
        (v,) = struct.unpack_from("<I", self.data, self.pos)
        self.pos += 4
        return v

    def u64(self) -> int:
        self.need(8)
        (v,) = struct.unpack_from("<Q", self.data, self.pos)
        self.pos += 8
        return v

    def raw(self, n: int) -> bytes:
        self.need(n)
        v = self.data[self.pos:self.pos + n]
        self.pos += n
        return v

    def i32_list(self) -> list[int]:
        n = self.i32()
        if n < 0:
            raise ParseError(f"negative count {n} at {self.pos}")
        self.need(4 * n)
        vals = list(struct.unpack_from(f"<{n}i", self.data, self.pos))
        self.pos += 4 * n
        return vals

    def vint(self) -> int:
        val = 0
        shift = 0
        while True:
            b = self.u8()
            val |= (b & 0x7F) << shift
            if not (b & 0x80):
                return val
            shift += 7
            if shift > 35:
                raise ParseError(f"varint too long at {self.pos}")

    def string(self) -> str:
        n = self.vint()
        return self.raw(n).decode("utf-8", errors="replace")


@dataclass
class ExternMethodSig:
    is_generic: bool
    decl_type: int
    name: str
    gen_args: list[int]
    params: list[Any]  # int (type index) hoặc str (generic param type name)

    def to_dict(self) -> dict[str, Any]:
        return {
            "is_generic": self.is_generic,
            "decl_type": self.decl_type,
            "name": self.name,
            "gen_args": self.gen_args,
            "params": self.params,
        }


@dataclass
class MethodDef:
    insns: list[tuple[int, int]]
    ehs: list[tuple[int, int, int, int, int, int]]


@dataclass
class FieldDef:
    is_new: bool
    decl_type: int
    name: str
    field_type: int | None = None
    cctor: int | None = None


@dataclass
class FixInfo:
    sig: ExternMethodSig
    method_id: int


@dataclass
class IFixBinary:
    interface_bridge: str
    extern_types: list[str]
    methods: list[MethodDef]
    extern_methods: list[ExternMethodSig]
    intern_strings: list[str]
    fields: list[FieldDef]
    static_fields: list[tuple[int, int]]
    anonymous_store: list[dict[str, Any]]
    wrappers_manager_impl: str
    assembly_name: str
    fix_infos: list[FixInfo]
    new_fix_infos: list[FixInfo]
    size: int = 0

    def type_name(self, index: int) -> str:
        if 0 <= index < len(self.extern_types):
            return self.extern_types[index]
        return f"<type#{index}>"


def _read_sig(r: Reader) -> ExternMethodSig:
    is_generic = r.u8() != 0
    decl_type = r.i32()
    name = r.string()
    if is_generic:
        gen_args = r.i32_list()
        n_params = r.i32()
        if n_params < 0:
            raise ParseError(f"negative generic param count {n_params}")
        params: list[Any] = []
        for _ in range(n_params):
            if r.u8():
                params.append(r.string())
            else:
                params.append(r.i32())
    else:
        gen_args = []
        params = list(r.i32_list())
    return ExternMethodSig(is_generic, decl_type, name, gen_args, params)


def parse(data: bytes) -> IFixBinary:
    r = Reader(data)
    magic = r.u64()
    if magic != IFIX_MAGIC:
        raise ParseError(f"bad IFix magic 0x{magic:016x}")
    interface_bridge = r.string()

    extern_types = [r.string() for _ in range(r.i32())]

    methods: list[MethodDef] = []
    for _ in range(r.i32()):
        n_insns = r.i32()
        if n_insns < 0:
            raise ParseError("negative instruction count")
        r.need(n_insns * 8)
        insns = [struct.unpack_from("<ii", data, r.pos + i * 8) for i in range(n_insns)]
        r.pos += n_insns * 8
        n_ehs = r.i32()
        if n_ehs < 0:
            raise ParseError("negative eh count")
        r.need(n_ehs * 24)
        ehs = [struct.unpack_from("<6i", data, r.pos + i * 24) for i in range(n_ehs)]
        r.pos += n_ehs * 24
        methods.append(MethodDef(insns, ehs))

    extern_methods = [_read_sig(r) for _ in range(r.i32())]
    intern_strings = [r.string() for _ in range(r.i32())]

    fields: list[FieldDef] = []
    for _ in range(r.i32()):
        is_new = r.u8() != 0
        decl_type = r.i32()
        name = r.string()
        if is_new:
            fields.append(FieldDef(True, decl_type, name, r.i32(), r.i32()))
        else:
            fields.append(FieldDef(False, decl_type, name))

    static_fields = []
    for _ in range(r.i32()):
        static_fields.append((r.i32(), r.i32()))

    anonymous_store: list[dict[str, Any]] = []
    for _ in range(r.i32()):
        ftypes = r.i32_list()
        ctor_id = r.i32()
        ctor_pnum = r.i32()
        ifaces = r.i32_list()
        vtable = r.i32_list()
        anonymous_store.append({
            "field_types": ftypes, "ctor_id": ctor_id, "ctor_pnum": ctor_pnum,
            "ifaces": ifaces, "vtable": vtable,
        })

    wrappers_manager_impl = r.string()
    assembly_name = r.string()

    fix_infos = []
    for _ in range(r.i32()):
        fix_infos.append(FixInfo(_read_sig(r), r.i32()))
    new_fix_infos = []
    for _ in range(r.i32()):
        new_fix_infos.append(FixInfo(_read_sig(r), r.i32()))

    if r.remaining() != 0:
        raise ParseError(f"unparsed tail: {r.remaining()} bytes at {r.pos}")

    return IFixBinary(
        interface_bridge=interface_bridge,
        extern_types=extern_types,
        methods=methods,
        extern_methods=extern_methods,
        intern_strings=intern_strings,
        fields=fields,
        static_fields=static_fields,
        anonymous_store=anonymous_store,
        wrappers_manager_impl=wrappers_manager_impl,
        assembly_name=assembly_name,
        fix_infos=fix_infos,
        new_fix_infos=new_fix_infos,
        size=len(data),
    )


def _format_sig(sig: ExternMethodSig) -> str:
    params = []
    for p in sig.params:
        params.append(p if isinstance(p, str) else f"t{p}")
    gen = f"<{','.join(f't{g}' for g in sig.gen_args)}>" if sig.is_generic else ""
    return f"{sig.name}{gen}({', '.join(params)})"


def summarize(binary: IFixBinary, limit: int | None = None) -> dict[str, Any]:
    def sig_info(sig: ExternMethodSig) -> dict[str, Any]:
        d = sig.to_dict()
        d["decl_type_name"] = binary.type_name(sig.decl_type)
        d["param_names"] = [
            p if isinstance(p, str) else binary.type_name(p) for p in sig.params
        ]
        return d

    fixes = [{"sig": sig_info(f.sig), "method_id": f.method_id} for f in binary.fix_infos]
    new_fixes = [{"sig": sig_info(f.sig), "method_id": f.method_id} for f in binary.new_fix_infos]
    if limit is not None:
        fixes = fixes[:limit]
        new_fixes = new_fixes[:limit]
    return {
        "size": binary.size,
        "assembly": binary.assembly_name,
        "interface_bridge": binary.interface_bridge,
        "wrappers_manager": binary.wrappers_manager_impl,
        "extern_types": len(binary.extern_types),
        "methods": len(binary.methods),
        "extern_methods": len(binary.extern_methods),
        "intern_strings": len(binary.intern_strings),
        "fields": len(binary.fields),
        "static_fields": len(binary.static_fields),
        "anonymous_store": len(binary.anonymous_store),
        "fix_infos": fixes,
        "new_fix_infos": new_fixes,
    }


def _cmd_info(args: argparse.Namespace) -> int:
    data = Path(args.path).read_bytes()
    try:
        binary = parse(data)
    except ParseError as exc:
        print(f"parse failed: {exc}", file=sys.stderr)
        return 1
    summary = summarize(binary, limit=args.limit)
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0
    print(f"file: {args.path} ({binary.size} B)")
    print(f"assembly: {binary.assembly_name}")
    print(f"interface bridge: {binary.interface_bridge}")
    print(f"wrappers manager: {binary.wrappers_manager_impl}")
    print(f"extern types: {len(binary.extern_types)}  methods: {len(binary.methods)}  "
          f"extern methods: {len(binary.extern_methods)}  strings: {len(binary.intern_strings)}  "
          f"fields: {len(binary.fields)}  static fields: {len(binary.static_fields)}  "
          f"anonymous: {len(binary.anonymous_store)}")
    print(f"fix_infos: {len(binary.fix_infos)}  new_fix_infos: {len(binary.new_fix_infos)}")
    for label, items in (("fix", binary.fix_infos), ("new_fix", binary.new_fix_infos)):
        for i, f in enumerate(items[:args.limit] if args.limit else items):
            type_name = binary.type_name(f.sig.decl_type)
            print(f"  [{label} {i}] method_id={f.method_id} "
                  f"{type_name}::{_format_sig(f.sig)}")
    if args.strings:
        print("strings:")
        for s in binary.intern_strings:
            print(f"  {s!r}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="InjectFix hotfix binary parser")
    sub = parser.add_subparsers(dest="command", required=True)
    info = sub.add_parser("info")
    info.add_argument("path")
    info.add_argument("--limit", type=int, default=None)
    info.add_argument("--json", action="store_true")
    info.add_argument("--strings", action="store_true")
    info.set_defaults(func=_cmd_info)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())

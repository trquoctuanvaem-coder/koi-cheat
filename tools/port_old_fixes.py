#!/usr/bin/env python3
"""Port selected IFix fixes 1:1 tu binary plaintext nay sang binary khac.

Remap: intern_strings, extern_types, extern_methods, fields, local VM methods,
fix_info signatures. Cho phep thay chuoi (string_remaps) va hang Ldc_I4
(ldc_remaps: {(old_fix_idx, insn_idx): new_value}).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import ifix_asm
import ifix_codec as ic

OPINDEX = ifix_asm.OPINDEX


class Porter:
    def __init__(self, b: ic.IFixBinary, old: ic.IFixBinary) -> None:
        self.b = b
        self.old = old
        self.type_map: dict[int, int] = {}
        self.ext_map: dict[int, int] = {}
        self.field_map: dict[int, int] = {}
        self.method_map: dict[int, int] = {}

    def typ(self, old_idx: int) -> int:
        if old_idx in self.type_map:
            return self.type_map[old_idx]
        aqn = self.old.extern_types[old_idx]
        try:
            ni = self.b.extern_types.index(aqn)
        except ValueError:
            self.b.extern_types.append(aqn)
            ni = len(self.b.extern_types) - 1
        self.type_map[old_idx] = ni
        return ni

    def sig(self, s: ic.ExternMethodSig) -> ic.ExternMethodSig:
        return ic.ExternMethodSig(
            s.is_generic,
            self.typ(s.decl_type),
            s.name,
            [self.typ(g) for g in s.gen_args],
            [self.typ(p) if isinstance(p, int) else p for p in s.params],
        )

    def extern(self, old_idx: int) -> int:
        if old_idx in self.ext_map:
            return self.ext_map[old_idx]
        s = self.sig(self.old.extern_methods[old_idx])
        for i, m in enumerate(self.b.extern_methods):
            if (m.is_generic == s.is_generic and m.decl_type == s.decl_type
                    and m.name == s.name and m.gen_args == s.gen_args
                    and m.params == s.params):
                self.ext_map[old_idx] = i
                return i
        self.b.extern_methods.append(s)
        ni = len(self.b.extern_methods) - 1
        self.ext_map[old_idx] = ni
        return ni

    def field(self, old_idx: int) -> int:
        if old_idx in self.field_map:
            return self.field_map[old_idx]
        fd = self.old.fields[old_idx]
        if fd.is_new:
            raise NotImplementedError(f"field {fd.name} is_new")
        for i, f in enumerate(self.b.fields):
            if (not f.is_new and f.decl_type == self.typ(fd.decl_type)
                    and f.name == fd.name):
                self.field_map[old_idx] = i
                return i
        self.b.fields.append(ic.FieldDef(False, self.typ(fd.decl_type), fd.name))
        ni = len(self.b.fields) - 1
        self.field_map[old_idx] = ni
        return ni

    def method(self, old_mid: int) -> int:
        if old_mid not in self.method_map:
            raise KeyError(f"local VM method {old_mid} chua duoc reserve")
        return self.method_map[old_mid]

    def string(self, old_idx: int, s_remaps: dict[int, str]) -> int:
        s = s_remaps.get(old_idx, self.old.intern_strings[old_idx])
        try:
            return self.b.intern_strings.index(s)
        except ValueError:
            self.b.intern_strings.append(s)
            return len(self.b.intern_strings) - 1

    def port(self, idxs: list[int], s_remaps: dict[int, str] | None = None,
             ldc_remaps: dict[tuple[int, int], int] | None = None) -> None:
        s_remaps = s_remaps or {}
        ldc_remaps = ldc_remaps or {}
        # reserve method slots
        for idx in idxs:
            fi = self.old.fix_infos[idx]
            old_mid = fi.method_id
            self.b.methods.append(ic.MethodDef([], []))
            self.method_map[old_mid] = len(self.b.methods) - 1
        for idx in idxs:
            fi = self.old.fix_infos[idx]
            om = self.old.methods[fi.method_id]
            out: list[tuple[int, int]] = []
            for k, (code, arg) in enumerate(om.insns):
                op = ifix_asm.OPCODES[code] if 0 <= code < len(ifix_asm.OPCODES) else None
                if op == "Ldstr":
                    arg = self.string(arg, s_remaps)
                elif op in ("CallExtern", "Callvirt"):
                    narg = arg >> 16
                    arg = (narg << 16) | self.extern(arg & 0xFFFF)
                elif op == "Call":
                    narg = arg >> 16
                    arg = (narg << 16) | self.method(arg & 0xFFFF)
                elif op == "Newobj":
                    narg = arg >> 16
                    arg = (narg << 16) | self.extern(arg & 0xFFFF)
                elif op in ("Ldfld", "Ldflda", "Stfld", "Ldsfld", "Ldsflda", "Stsfld"):
                    arg = self.field(arg)
                elif op in ("Initobj", "Isinst", "Castclass", "Box", "Unbox", "Unbox_Any",
                            "Newarr", "Ldtype", "Ldtoken", "Ldftn", "Ldvirtftn"):
                    arg = self.typ(arg)
                elif op == "Ldc_I4" and (idx, k) in ldc_remaps:
                    arg = ldc_remaps[(idx, k)]
                out.append((code, arg))
            # Write into reserved method slot
            new_mid = self.method_map[fi.method_id]
            ehs = [tuple(e) for e in om.ehs]
            # call/newobj with method id: fix mapping (Call arg low16 refers VM method id)
            self.b.methods[new_mid] = ic.MethodDef(out, ehs)
            self.b.fix_infos.append(ic.FixInfo(self.sig(fi.sig), new_mid))


def port_fixes(b: ic.IFixBinary, old: ic.IFixBinary, idxs: list[int],
               s_remaps: dict[int, str] | None = None,
               ldc_remaps: dict[tuple[int, int], int] | None = None) -> None:
    Porter(b, old).port(idxs, s_remaps, ldc_remaps)

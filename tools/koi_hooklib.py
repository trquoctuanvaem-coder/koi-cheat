#!/usr/bin/env python3
"""Thu vien dung fix_info / VM method moi cho InjectFix hotfix cua Lien Quan.

- add_probe(b, decl_aqn, method_name, key, value=1): hook method (instance, 0 param, void)
  -> lan dau duoc goi se ghi PlayerPrefs[key]=value va Save().
- add_fix_info(b, decl_idx, method_name, params_idx_list, vm_method): dang ky patch.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import ifix_asm  # noqa: E402
import ifix_codec as ic  # noqa: E402


def op(name: str) -> int:
    return ifix_asm.OPINDEX[name]


def ensure_type(b: ic.IFixBinary, aqn: str) -> int:
    try:
        return b.extern_types.index(aqn)
    except ValueError:
        b.extern_types.append(aqn)
        return len(b.extern_types) - 1


def ensure_string(b: ic.IFixBinary, s: str) -> int:
    try:
        return b.intern_strings.index(s)
    except ValueError:
        b.intern_strings.append(s)
        return len(b.intern_strings) - 1


def playerprefs_exts(b: ic.IFixBinary) -> dict[str, int]:
    out: dict[str, int] = {}
    for i, m in enumerate(b.extern_methods):
        tn = b.extern_types[m.decl_type]
        if tn.startswith("UnityEngine.PlayerPrefs,"):
            out.setdefault(m.name, i)
    return out


def make_probe_method(b: ic.IFixBinary, key: str, value: int = 1) -> int:
    """Tao VM method (0 param, instance) ghi PlayerPrefs[key]=value mot lan."""
    ex = playerprefs_exts(b)
    ext_get, ext_set, ext_save = ex["GetInt"], ex["SetInt"], ex["Save"]
    s_key = ensure_string(b, key)
    ins: list[tuple[int, int]] = []
    fixups: list[int] = []

    def emit(name: str, arg: int = 0) -> int:
        ins.append((op(name), arg))
        return len(ins) - 1

    emit("StackSpace", 4)
    emit("Ldstr", s_key)
    emit("Ldc_I4", 0)
    emit("CallExtern", (2 << 16) | ext_get)
    br = emit("Brtrue", 0)
    fixups.append(br)
    emit("Ldstr", s_key)
    emit("Ldc_I4", value)
    emit("CallExtern", (2 << 16) | ext_set)
    emit("CallExtern", ext_save)
    ret_idx = len(ins)
    emit("Ret", 0)
    for idx in fixups:
        ins[idx] = (ins[idx][0], ret_idx - (idx + 1))
    mid = len(b.methods)
    b.methods.append(ic.MethodDef(ins, []))
    return mid


def add_fix(b: ic.IFixBinary, decl_aqn: str, method_name: str, param_types: list[str] | None,
            vm_method_id: int) -> None:
    decl_idx = ensure_type(b, decl_aqn)
    p_idx: list[int] = []
    for pt in (param_types or []):
        p_idx.append(ensure_type(b, pt))
    sig = ic.ExternMethodSig(False, decl_idx, method_name, [], p_idx)
    b.fix_infos.append(ic.FixInfo(sig, vm_method_id))


def add_probe(b: ic.IFixBinary, decl_aqn: str, method_name: str, key: str, value: int = 1,
              param_types: list[str] | None = None) -> int:
    mid = make_probe_method(b, key, value)
    add_fix(b, decl_aqn, method_name, param_types, mid)
    return mid

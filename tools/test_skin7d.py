#!/usr/bin/env python3
"""Test part 1 (Project_d / HeroSkin_1): wear-skin + cfg-id + unlock hooks keyed by pref koi_skin_<heroId>."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import heroskin_codec as hc  # noqa: E402
import ifix_codec as ic  # noqa: E402
import ifix_writer  # noqa: E402
import koi_hooklib as kh  # noqa: E402
from koi_vm import Asm  # noqa: E402

PLAIN = Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_plain\HeroSkin_1.bin")
P = "Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
MSC = "mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
STRING = f"System.String, {MSC}"
INT32 = f"System.Int32, {MSC}"
UINT32 = f"System.UInt32, {MSC}"
BOOL = f"System.Boolean, {MSC}"
CROLE = f"Assets.Scripts.GameSystem.CRoleInfo, {P}"
CSKIN = f"Assets.Scripts.GameSystem.CSkinInfo, {P}"
OWNSTATE = f"Assets.Scripts.GameSystem.RoleInfoOwnState, {P}"


def add_em(b: ic.IFixBinary, decl_idx: int, name: str, params: list[int]) -> int:
    sig = ic.ExternMethodSig(False, decl_idx, name, [], list(params))
    b.extern_methods.append(sig)
    return len(b.extern_methods) - 1


def main() -> int:
    tag = sys.argv[1] if len(sys.argv) > 1 else "skin7"
    b = ic.parse(PLAIN.read_bytes())

    def T(aqn: str) -> int:
        return kh.ensure_type(b, aqn)

    t_str, t_int, t_uint, t_bool = T(STRING), T(INT32), T(UINT32), T(BOOL)
    t_crole, t_cskin, t_own = T(CROLE), T(CSKIN), T(OWNSTATE)
    ex = kh.playerprefs_exts(b)
    pp_get = ex["GetInt"]
    pp_set = ex["SetInt"]
    pp_save = ex["Save"]
    m_concat = add_em(b, t_str, "Concat", [t_str, t_str])
    m_uint_tostr = add_em(b, t_uint, "ToString", [])
    m_getskin = add_em(b, t_cskin, "GetHeroSkin", [t_uint, t_uint])
    m_skinid = add_em(b, t_cskin, "GetHeroSkinID", [t_uint, t_uint])
    m_wear = None
    for i, m in enumerate(b.extern_methods):
        if b.extern_types[m.decl_type].startswith("Assets.Scripts.GameSystem.CRoleInfo,") and m.name == "GetWearSkinIgnoreState":
            m_wear = i
            break
    if m_wear is None:
        m_wear = add_em(b, t_crole, "GetWearSkinIgnoreState", [t_uint])

    # ---- CRoleInfo.GetHeroWearSkinId(uint heroId) -> uint ----------------
    w = Asm(b, locals_count=3, max_stack=10)
    w.ldstr("koi_skin_")
    w.emit("Ldarga", 1)
    w.call(m_uint_tostr, 1)
    w.call(m_concat, 2)
    w.stloc(0)
    w.ldloc(0)
    w.ldc_i4(0)
    w.call(pp_get, 2)
    w.stloc(1)
    w.ldstr("koi_dbg_wear"); w.ldloc(1); w.call(pp_set, 2); w.call(pp_save, 0)
    w.ldloc(1)
    w.branch("Brfalse", "fallback")
    w.ldloc(1)
    w.ldc_i4(65535)
    w.branch("Bgt_Un", "fallback")
    w.ldloc(1)
    w.emit("Ret", 0)
    w.label("fallback")
    w.ldarg(0)
    w.ldarg(1)
    w.call(m_wear, 2)
    w.emit("Ret", 0)
    mid = w.add_method()
    kh.add_fix(b, CROLE, "GetHeroWearSkinId", [UINT32], mid)

    # ---- CSkinInfo.GetSkinCfgId(uint heroId, uint skinId) -> uint --------
    c = Asm(b, locals_count=1, max_stack=4)
    c.ldarg(0)
    c.ldarg(1)
    c.call(m_skinid, 2)
    c.stloc(0)
    c.ldstr("koi_dbg_cfg"); c.ldloc(0); c.call(pp_set, 2); c.call(pp_save, 0)
    c.ldloc(0)
    c.emit("Ret", 0)
    mid = c.add_method()
    kh.add_fix(b, CSKIN, "GetSkinCfgId", [UINT32, UINT32], mid)

    # ---- unlock hooks returning true --------------------------------------
    for params in ([UINT32, UINT32, BOOL], [UINT32, UINT32, OWNSTATE], [UINT32, BOOL],
                   [UINT32, UINT32]):
        a = Asm(b, locals_count=1, max_stack=2)
        a.ldc_i4(1)
        a.stloc(0)
        a.ldloc(0)
        a.emit("Ret", 0)
        mid = a.add_method()
        name = "IsCanUseSkin" if params == [UINT32, UINT32] else "IsHaveHeroSkin"
        kh.add_fix(b, CROLE, name, params, mid)

    # ---- GetSkinOwnState(uint)/(uint,uint) -> enum 1 ----------------------
    for params in ([UINT32], [UINT32, UINT32]):
        a = Asm(b, locals_count=1, max_stack=4)
        a.emit("Ldloca", 0)
        a.emit("Initobj", t_own)
        a.ldc_i4(1)
        a.stloc(0)
        a.ldloc(0)
        a.emit("Ret", 0)
        mid = a.add_method()
        kh.add_fix(b, CROLE, "GetSkinOwnState", params, mid)

    plain = ifix_writer.serialize(b)
    b2 = ic.parse(plain)
    assert len(b2.fix_infos) == len(b.fix_infos)
    blob = hc.encrypt(plain, "HeroSkin_1")
    out = Path(rf"C:\Users\TUF FX607\Downloads\koi cheat\dist\HeroSkin_1.{tag}.bytes")
    out.write_bytes(blob)
    print("fix_infos", len(b.fix_infos), "methods", len(b.methods),
          "plain", len(plain), "wrapped", len(blob), "->", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Probe v5 part 2 (assembly Project.Plugins_d / HeroSkin_2):
Hook LDataProvider.ActorServerDataProvider.GetActorSkinID(ref ActorMeta, ref int)
so the host hero spawns with the skin selected in PlayerPrefs koi_s4_want.
"""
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

PLAIN = Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_plain\HeroSkin_2.bin")
PPJ = "Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
MSC = "mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
ASDP = f"LDataProvider.ActorServerDataProvider, {PPJ}"
AMETA = f"ActorMeta, {PPJ}"
AMETA_REF = f"ActorMeta&, {PPJ}"
INT32REF = f"System.Int32&, {MSC}"
STRING = f"System.String, {MSC}"
INT32 = f"System.Int32, {MSC}"
BOOL = f"System.Boolean, {MSC}"
PP = "UnityEngine.PlayerPrefs, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"


def add_em(b: ic.IFixBinary, decl_idx: int, name: str, params: list[int],
           gen_args: list[int] | None = None) -> int:
    sig = ic.ExternMethodSig(bool(gen_args), decl_idx, name, list(gen_args or []), list(params))
    b.extern_methods.append(sig)
    return len(b.extern_methods) - 1


def main() -> int:
    tag = sys.argv[1] if len(sys.argv) > 1 else "skin4b"
    hero = int(sys.argv[2]) if len(sys.argv) > 2 else 150
    b = ic.parse(PLAIN.read_bytes())

    def T(aqn: str) -> int:
        return kh.ensure_type(b, aqn)

    t_str, t_int, t_bool = T(STRING), T(INT32), T(BOOL)
    t_intref = T(INT32REF)
    t_ameta, t_asdp = T(AMETA), T(ASDP)
    _ = T(AMETA_REF)
    t_pp = T(PP)

    # existing PlayerPrefs methods if any, otherwise append
    pp: dict[str, int] = {}
    t_pp_idx = b.extern_types.index(PP)
    for i, m in enumerate(b.extern_methods):
        if m.decl_type == t_pp_idx:
            pp.setdefault(m.name, i)
    if "GetInt" not in pp:
        pp["GetInt"] = add_em(b, t_pp, "GetInt", [t_str, t_int])
    if "SetInt" not in pp:
        pp["SetInt"] = add_em(b, t_pp, "SetInt", [t_str, t_int])
    if "Save" not in pp:
        pp["Save"] = add_em(b, t_pp, "Save", [])

    f_cfg = len(b.fields); b.fields.append(ic.FieldDef(False, t_ameta, "ConfigId"))
    f_skin = len(b.fields); b.fields.append(ic.FieldDef(False, t_ameta, "SkinID"))

    # GetActorSkinID(ref ActorMeta actorMeta, ref int skinId) -> bool
    # locals: 0=cfg, 1=origSkin, 2=want
    g = Asm(b, locals_count=3, max_stack=8)
    g.ldarg(1)
    g.emit("Ldind_Ref", 0)
    g.emit("Ldfld", f_cfg)
    g.stloc(0)
    g.ldarg(1)
    g.emit("Ldind_Ref", 0)
    g.emit("Ldfld", f_skin)
    g.stloc(1)
    g.ldloc(0)
    g.ldc_i4(hero)
    g.branch("Bne_Un", "use_orig")
    g.ldstr("koi_s4_want")
    g.ldc_i4(0)
    g.call(pp["GetInt"], 2)
    g.stloc(2)
    g.ldloc(2)
    g.branch("Brfalse", "use_orig")
    g.ldstr("koi_s4_hit")
    g.ldloc(2)
    g.call(pp["SetInt"], 2)
    g.call(pp["Save"], 0)
    g.ldarg(2)
    g.ldloc(2)
    g.emit("Stind_I4", 0)
    g.ldc_i4(1)
    g.emit("Ret", 0)
    g.label("use_orig")
    g.ldarg(2)
    g.ldloc(1)
    g.emit("Stind_I4", 0)
    g.ldc_i4(1)
    g.emit("Ret", 0)
    mid = g.add_method()
    kh.add_fix(b, ASDP, "GetActorSkinID", [AMETA_REF, INT32REF], mid)

    plain = ifix_writer.serialize(b)
    b2 = ic.parse(plain)
    assert len(b2.fix_infos) == len(b.fix_infos)
    blob = hc.encrypt(plain, "HeroSkin_2")
    out = Path(rf"C:\Users\TUF FX607\Downloads\koi cheat\dist\HeroSkin_2.{tag}.bytes")
    out.write_bytes(blob)
    print("fix_infos", len(b.fix_infos), "methods", len(b.methods),
          "plain", len(plain), "wrapped", len(blob), "->", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

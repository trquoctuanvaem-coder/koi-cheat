#!/usr/bin/env python3
"""Probe v3: hook ActorLinker.OnUse -> inspect ActorMeta, force host skin id -> base proxy."""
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
PPJ = "Project.Plugins_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
STRING = "System.String, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
INT32 = "System.Int32, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
BOOL = "System.Boolean, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
AL = f"Kyrios.Actor.ActorLinker, {P}"
META = f"ActorMeta, {PPJ}"


def add_em(b: ic.IFixBinary, decl_idx: int, name: str, params: list[int],
           gen_args: list[int] | None = None) -> int:
    sig = ic.ExternMethodSig(bool(gen_args), decl_idx, name, list(gen_args or []), list(params))
    b.extern_methods.append(sig)
    return len(b.extern_methods) - 1


def main() -> int:
    tag = sys.argv[1] if len(sys.argv) > 1 else "skin2"
    force = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    b = ic.parse(PLAIN.read_bytes())

    t_int = kh.ensure_type(b, INT32)
    t_bool = kh.ensure_type(b, BOOL)
    t_al = kh.ensure_type(b, AL)
    t_meta = kh.ensure_type(b, META)

    i_pp = next(i for i, s in enumerate(b.extern_types) if s.startswith("UnityEngine.PlayerPrefs,"))
    m_pp_setint = next(i for i, m in enumerate(b.extern_methods)
                       if m.decl_type == i_pp and m.name == "SetInt")
    m_pp_save = next(i for i, m in enumerate(b.extern_methods)
                     if m.decl_type == i_pp and m.name == "Save")

    m_al_ishost = add_em(b, t_al, "IsHostPlayer", [])
    m_al_objid = add_em(b, t_al, "get_ObjID", [])
    m_proxy = add_em(b, t_al, "<>iFixBaseProxy_OnUse", [])
    m_meta_full = add_em(b, t_meta, "get_FullSkinId", [])

    f_themeta = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_al, "TheActorMeta"))
    f_skinid = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_meta, "SkinID"))
    f_metacfg = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_meta, "ConfigId"))

    # locals: 0 this, 1 meta, 2 cfg, 3 skin, 4 host, 5 objid, 6 full
    names = ["meta", "cfg", "skin", "host", "objid", "full"]
    L = {n: i + 1 for i, n in enumerate(names)}
    g = Asm(b, locals_count=8, max_stack=8)

    def setint(k: str, loc: str) -> None:
        g.ldstr(k)
        g.ldloc(L[loc])
        g.call(m_pp_setint, 2)

    def markk(k: str, v: int) -> None:
        g.ldstr(k)
        g.ldc_i4(v)
        g.call(m_pp_setint, 2)

    markk("koi_s2_called", 1)
    g.ldarg(0)
    g.emit("Ldfld", f_themeta)
    g.stloc(L["meta"])
    g.ldloc(L["meta"])
    g.branch("Brfalse", "nometa")
    g.ldloc(L["meta"])
    g.emit("Ldfld", f_metacfg)
    g.stloc(L["cfg"])
    g.ldloc(L["meta"])
    g.emit("Ldfld", f_skinid)
    g.stloc(L["skin"])
    g.ldarg(0)
    g.call(m_al_ishost, 1)
    g.stloc(L["host"])
    g.ldarg(0)
    g.call(m_al_objid, 1)
    g.stloc(L["objid"])
    g.ldloc(L["meta"])
    g.call(m_meta_full, 1)
    g.stloc(L["full"])
    # store generic last
    setint("koi_s2_cfg", "cfg")
    setint("koi_s2_skin", "skin")
    setint("koi_s2_host", "host")
    setint("koi_s2_objid", "objid")
    setint("koi_s2_full", "full")
    markk("koi_s2_hasmeta", 1)
    # if host -> force skin
    g.ldloc(L["host"])
    g.branch("Brfalse", "callbase")
    setint("koi_s2_h_cfg", "cfg")
    setint("koi_s2_h_skin0", "skin")
    g.ldloc(L["meta"])
    if force >= 0:
        g.ldc_i4(force)
        g.emit("Stfld", f_skinid)
        markk("koi_s2_forced", force)
    g.branch("Br", "callbase")

    g.label("nometa")
    markk("koi_s2_nometa", 1)

    g.label("callbase")
    g.call(m_pp_save, 0)
    g.ldarg(0)
    g.call(m_proxy, 1)
    g.emit("Ret", 0)
    mid = g.add_method()
    kh.add_fix(b, AL, "OnUse", [], mid)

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

#!/usr/bin/env python3
"""Probe v2: step markers + actor skin fields -> PlayerPrefs (koi_s1_*)."""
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
UINT32 = "System.UInt32, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
BOOL = "System.Boolean, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
IENUM = "System.Collections.IEnumerable, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
IENUMERATOR = "System.Collections.IEnumerator, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
LOG = "com.tencent.pandora.LogConsole, Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
KF = f"Kyrios.KyriosFramework, {P}"
AM = f"Kyrios.Actor.ActorManager, {P}"
AL = f"Kyrios.Actor.ActorLinker, {P}"
META = f"ActorMeta, {PPJ}"
OBJ = "UnityEngine.Object, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
GO = "UnityEngine.GameObject, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"


def add_em(b: ic.IFixBinary, decl_idx: int, name: str, params: list[int],
           gen_args: list[int] | None = None) -> int:
    sig = ic.ExternMethodSig(bool(gen_args), decl_idx, name, list(gen_args or []), list(params))
    b.extern_methods.append(sig)
    return len(b.extern_methods) - 1


def main() -> int:
    tag = sys.argv[1] if len(sys.argv) > 1 else "skin1"
    b = ic.parse(PLAIN.read_bytes())

    t_str = kh.ensure_type(b, STRING)
    t_int = kh.ensure_type(b, INT32)
    t_uint = kh.ensure_type(b, UINT32)
    t_bool = kh.ensure_type(b, BOOL)
    t_ienum = kh.ensure_type(b, IENUM)
    t_ienumerator = kh.ensure_type(b, IENUMERATOR)
    t_log = kh.ensure_type(b, LOG)
    t_kf = kh.ensure_type(b, KF)
    t_am = kh.ensure_type(b, AM)
    t_al = kh.ensure_type(b, AL)
    t_meta = kh.ensure_type(b, META)
    t_go = kh.ensure_type(b, GO)
    t_obj = kh.ensure_type(b, OBJ)

    i_pp = next(i for i, s in enumerate(b.extern_types) if s.startswith("UnityEngine.PlayerPrefs,"))
    m_pp_getint = next(i for i, m in enumerate(b.extern_methods)
                       if m.decl_type == i_pp and m.name == "GetInt")
    m_pp_setint = next(i for i, m in enumerate(b.extern_methods)
                       if m.decl_type == i_pp and m.name == "SetInt")
    m_pp_save = next(i for i, m in enumerate(b.extern_methods)
                     if m.decl_type == i_pp and m.name == "Save")

    m_go_ctor = add_em(b, t_go, ".ctor", [t_str])
    m_dontdestroy = add_em(b, t_obj, "DontDestroyOnLoad", [t_obj])
    m_addcomp = add_em(b, t_go, "AddComponent", [], gen_args=[t_log])
    m_kf_am = add_em(b, t_kf, "get_actorManager", [])
    m_am_heros = add_em(b, t_am, "GetAllHeros", [])
    m_ienum_getenum = add_em(b, t_ienum, "GetEnumerator", [])
    m_ienum_move = add_em(b, t_ienumerator, "MoveNext", [])
    m_ienum_cur = add_em(b, t_ienumerator, "get_Current", [])
    m_al_cfg = add_em(b, t_al, "get_ConfigId", [])
    m_al_ishost = add_em(b, t_al, "IsHostCamp", [])
    m_meta_full = add_em(b, t_meta, "get_FullSkinId", [])
    handle_ext = next(i for i, m in enumerate(b.extern_methods)
                      if m.decl_type == 217 and m.name == "get_handle")

    f_themeta = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_al, "TheActorMeta"))
    f_skinid = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_meta, "SkinID"))
    f_metacfg = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_meta, "ConfigId"))

    def add_static(name: str, ftype: int) -> int:
        fid = len(b.fields)
        b.fields.append(ic.FieldDef(True, t_log, name, ftype, -1))
        return fid

    f_done = add_static("koi_s1_done", t_int)
    f_step = add_static("koi_s1_step", t_int)

    # 1) LobbyLogic.LateUpdate: tao overlay
    a = Asm(b, locals_count=1, max_stack=8)
    a.ldstr("KoiOverlay")
    a.newobj(m_go_ctor, 1)
    a.stloc(0)
    a.ldloc(0)
    a.call(m_dontdestroy, 1)
    a.ldloc(0)
    a.call(m_addcomp, 1)
    a.emit("Pop")
    a.label("end")
    a.emit("Ret", 0)
    mid_create = a.add_method()
    kh.add_fix(b, f"Assets.Scripts.GameLogic.LobbyLogic, {P}", "LateUpdate", [], mid_create)

    # 2) LogConsole.OnGUI
    names = ["am", "list", "enum", "actor", "raw", "meta", "i", "n", "cfg", "skin", "full", "host", "step"]
    L = {n: i for i, n in enumerate(names)}
    g = Asm(b, locals_count=len(names) + 2, max_stack=16)
    g.emit("Ldsfld", f_done)
    g.branch("Brtrue", "ret")

    def mark(v: int) -> None:
        g.ldstr("koi_s1_step")
        g.ldc_i4(v)
        g.call(m_pp_setint, 2)
        g.call(m_pp_save, 0)

    mark(1)
    g.call(m_kf_am, 0)
    g.stloc(L["am"])
    g.ldloc(L["am"])
    g.branch("Brfalse", "ret")
    mark(2)
    g.ldloc(L["am"])
    g.call(m_am_heros, 1)
    g.stloc(L["list"])
    g.ldloc(L["list"])
    g.branch("Brfalse", "ret")
    mark(3)
    g.ldloc(L["list"])
    g.call(m_ienum_getenum, 1)
    g.stloc(L["enum"])
    g.ldloc(L["enum"])
    g.branch("Brfalse", "ret")
    mark(4)
    g.ldc_i4(0)
    g.stloc(L["i"])
    g.ldc_i4(0)
    g.stloc(L["n"])

    g.label("loop")
    g.ldloc(L["i"])
    g.ldc_i4(8)
    g.emit("Cgt")
    g.branch("Brtrue", "done")
    g.ldloc(L["enum"])
    g.call(m_ienum_move, 1)
    g.branch("Brfalse", "done")
    g.ldloc(L["i"])
    g.ldc_i4(1)
    g.emit("Add")
    g.stloc(L["i"])
    g.ldloc(L["enum"])
    g.call(m_ienum_cur, 1)
    g.stloc(L["raw"])
    g.ldloc(L["raw"])
    g.branch("Brfalse", "loop")
    g.ldloc(L["raw"])
    g.call(handle_ext, 1)
    g.stloc(L["actor"])
    g.ldloc(L["actor"])
    g.branch("Brfalse", "loop")

    g.ldloc(L["actor"])
    g.call(m_al_cfg, 1)
    g.stloc(L["cfg"])
    mark(5)
    g.ldloc(L["actor"])
    g.call(m_al_ishost, 1)
    g.stloc(L["host"])
    mark(6)
    g.emit("Ldnull")
    g.stloc(L["meta"])
    g.ldc_i4(0)
    g.stloc(L["skin"])
    g.ldc_i4(0)
    g.stloc(L["full"])
    g.ldloc(L["actor"])
    g.emit("Ldfld", f_themeta)
    g.stloc(L["meta"])
    g.ldloc(L["meta"])
    g.branch("Brfalse", "store")
    mark(7)
    g.ldloc(L["meta"])
    g.emit("Ldfld", f_skinid)
    g.stloc(L["skin"])
    mark(8)
    g.ldloc(L["meta"])
    g.call(m_meta_full, 1)
    g.stloc(L["full"])

    g.label("store")
    def setint(k: str, loc: str) -> None:
        g.ldstr(k)
        g.ldloc(L[loc])
        g.call(m_pp_setint, 2)
    # chon key theo n (n=0..3), tranh string dong
    for idx in range(4):
        if idx == 0:
            g.ldloc(L["n"])
        else:
            g.ldloc(L["n"])
        g.ldc_i4(idx)
        g.emit("Ceq")
        g.branch("Brfalse", f"st_n{idx}")
        setint(f"koi_s1_a{idx}_cfg", "cfg")
        setint(f"koi_s1_a{idx}_skin", "skin")
        setint(f"koi_s1_a{idx}_full", "full")
        setint(f"koi_s1_a{idx}_host", "host")
        g.branch("Br", "st_done")
        g.label(f"st_n{idx}")
        if idx == 3:
            setint("koi_s1_ax_cfg", "cfg")
    g.label("st_done")
    g.ldloc(L["n"])
    g.ldc_i4(1)
    g.emit("Add")
    g.stloc(L["n"])
    g.branch("Br", "loop")

    g.label("done")
    g.ldloc(L["n"])
    g.branch("Brfalse", "ret")
    mark(9)
    g.ldstr("koi_s1_cnt")
    g.ldloc(L["n"])
    g.call(m_pp_setint, 2)
    g.call(m_pp_save, 0)
    g.ldc_i4(1)
    g.emit("Stsfld", f_done)
    g.label("ret")
    g.emit("Ret", 0)
    mid_ongui = g.add_method()
    kh.add_fix(b, LOG, "OnGUI", [], mid_ongui)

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

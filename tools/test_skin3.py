#!/usr/bin/env python3
"""Probe v4: apply runtime skin switch in battle via host player + VAGE ChangeMesh path.

Deploy, restart, enter Training Camp. OnGUI of KoiOverlay tries once hostPlayer exists.
Writes prefs koi_s3_stage/koi_s3_hid/koi_s3_awake/koi_s3_prefab/koi_s3_done.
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

PLAIN = Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_plain\HeroSkin_1.bin")
P = "Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
PPJ = "Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
CORE = "CoreLib, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
STRING = "System.String, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
INT32 = "System.Int32, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
UINT32 = "System.UInt32, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
BOOL = "System.Boolean, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
OBJ = "System.Object, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
INTPTR = "System.IntPtr, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
GO = "UnityEngine.GameObject, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
UOBJ = "UnityEngine.Object, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
LOG = f"com.tencent.pandora.LogConsole, {P}"
AL = f"Kyrios.Actor.ActorLinker, {P}"
KF = f"Kyrios.KyriosFramework, {P}"
VHL = f"Kyrios.VHostLogic, {P}"
PLAYER = f"Assets.Scripts.GameLogic.GameKernal.Player, {P}"
HANDLE = f"PoolObjHandle`1[[Kyrios.Actor.ActorLinker, {P}]], {CORE}"
META = f"ActorMeta, {PPJ}"
CAI = f"Assets.Scripts.GameLogic.CActorInfo, {P}"
CSKIN = f"Assets.Scripts.GameSystem.CSkinInfo, {P}"
AM_CTX = f"Kyrios.VAGE.ChangeActorMeshDuration+ActorMeshContext, {P}"
AM_POOL = f"ClassObjPool`1[[Kyrios.VAGE.ChangeActorMeshDuration+ActorMeshContext, {P}]], {CORE}"
ASSETMGR = f"AssetManager, {P}"
AM_SINGLE = f"Singleton`1[[AssetManager, {P}]], {CORE}"
VUTIL = f"Kyrios.Actor.ActorLinker+VisionUtility, {P}"
AM_CB = f"AssetManager+LoadCallback`1[[PooledClassObject, {CORE}]], {P}"
RES_SKIN = f"ResData.ResHeroSkin, AovTdr, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
EN_RES = "ResCore.enResourceType, ResCore.Runtime, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
ACTORTYPE = f"ActorTypeDef, {PPJ}"
RELEASABLE = f"PooledClassObjectBase, {CORE}"


def add_em(b: ic.IFixBinary, decl_idx: int, name: str, params: list[int],
           gen_args: list[int] | None = None) -> int:
    sig = ic.ExternMethodSig(bool(gen_args), decl_idx, name, list(gen_args or []), list(params))
    b.extern_methods.append(sig)
    return len(b.extern_methods) - 1


def main() -> int:
    tag = sys.argv[1] if len(sys.argv) > 1 else "skin3"
    force = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    b = ic.parse(PLAIN.read_bytes())

    def T(aqn: str) -> int:
        return kh.ensure_type(b, aqn)

    t_str, t_int, t_bool, t_obj = T(STRING), T(INT32), T(BOOL), T(OBJ)
    t_uint = T(UINT32)
    t_go, t_uobj, t_log = T(GO), T(UOBJ), T(LOG)
    t_al, t_kf, t_vhl, t_player = T(AL), T(KF), T(VHL), T(PLAYER)
    t_handle, t_meta, t_cai = T(HANDLE), T(META), T(CAI)
    t_cskin, t_ctx, t_pool = T(CSKIN), T(AM_CTX), T(AM_POOL)
    t_am, t_amsingle, t_vutil, t_cb = T(ASSETMGR), T(AM_SINGLE), T(VUTIL), T(AM_CB)
    t_resskin = T(RES_SKIN)
    t_enres, t_actortype = T(EN_RES), T(ACTORTYPE)
    t_releasable = T(RELEASABLE)

    i_pp = next(i for i, s in enumerate(b.extern_types) if s.startswith("UnityEngine.PlayerPrefs,"))
    ex = kh.playerprefs_exts(b)
    pp_get, pp_set, pp_save = ex["GetInt"], ex["SetInt"], ex["Save"]
    pp_setstr = add_em(b, i_pp, "SetString", [t_str, t_str])

    m_go_ctor = add_em(b, t_go, ".ctor", [t_str])
    m_dontdestroy = add_em(b, t_uobj, "DontDestroyOnLoad", [t_uobj])
    m_addcomp = add_em(b, t_go, "AddComponent", [], gen_args=[t_log])

    m_hostlogic = add_em(b, t_kf, "get_hostLogic", [])
    m_hostplayer = add_em(b, t_vhl, "get_hostPlayer", [])
    m_hasvalue = add_em(b, t_handle, "get_HasValue", [])
    m_handle = add_em(b, t_handle, "get_handle", [])
    m_getcfg = add_em(b, t_al, "get_ConfigId", [])
    m_get_hero_skin = add_em(b, t_cskin, "GetHeroSkin", [t_uint, t_uint])
    m_is_awake = add_em(b, t_cskin, "IsAwakeSkin", [t_uint, t_uint])
    m_str_null = add_em(b, t_str, "IsNullOrEmpty", [t_str])
    m_get_prefab = add_em(b, t_cai, "GetConfigArtPrefabName", [t_int, t_int, t_actortype, t_bool])
    m_ctx_get = add_em(b, t_pool, "Get", [])
    m_am_inst = add_em(b, t_amsingle, "GetInstance", [])
    m_am_mode = add_em(b, t_am, "GetMode", [])
    m_release = add_em(b, t_releasable, "Release", [])
    m_cb_ctor = add_em(b, t_cb, ".ctor", [t_obj, T(INTPTR)])
    m_change_cb = add_em(b, t_vutil, "ChangeMeshCallBack", [T(f"CPooledGameObjectScript, {PPJ}"),
                                                              T(f"PooledClassObject, {CORE}")])
    m_am_load = add_em(b, t_am, "Load", [t_str, t_enres, t_cb, T(f"AssetPriority, {P}"),
                                          T(f"PooledClassObject, {CORE}"), t_bool])

    # external fields (decl type + name, resolved at runtime)
    f_captain = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_player, "CaptainLinker"))
    f_charinfo = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_al, "CharInfo"))
    f_themeta = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_al, "TheActorMeta"))
    f_actortype = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_meta, "ActorType"))
    f_src = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_ctx, "srcActor"))
    f_prefab = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_ctx, "prefabName"))
    f_trans = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_ctx, "inNeedRefreshTranslucent"))
    f_force = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_ctx, "bForceAddAnimEventTrigger"))

    # ---------------- overlay creation ----------------
    a = Asm(b, locals_count=2, max_stack=8)
    a.ldstr("koi_s3_ov")
    a.ldc_i4(0)
    a.call(pp_get, 2)
    a.branch("Brtrue", "end")
    a.ldstr("KoiOverlay")
    a.newobj(m_go_ctor, 1)
    a.stloc(0)
    a.ldloc(0)
    a.call(m_dontdestroy, 1)
    a.ldloc(0)
    a.call(m_addcomp, 1)
    a.emit("Pop")
    a.ldstr("koi_s3_ov")
    a.ldc_i4(1)
    a.call(pp_set, 2)
    a.call(pp_save, 0)
    a.label("end")
    a.emit("Ret", 0)
    mid_create = a.add_method()
    kh.add_fix(b, f"Assets.Scripts.GameLogic.LobbyLogic, {P}", "LateUpdate", [], mid_create)

    # ---------------- OnGUI: apply skin ----------------
    names = ["hl", "pl", "hs", "actor", "ci", "hid", "want", "prefab", "atype", "ctx",
             "am", "cb", "rskin", "tmp", "tmp2"]
    L = {n: i for i, n in enumerate(names)}
    g = Asm(b, locals_count=len(names), max_stack=24)

    def mark(key: str, val: int) -> None:
        g.ldstr(key)
        g.ldc_i4(val)
        g.call(pp_set, 2)

    def done(stage: int) -> None:
        mark("koi_s3_stage", stage)
        mark("koi_s3_done", 1)
        g.call(pp_save, 0)
        g.branch("Br", "ret")

    g.ldstr("koi_s3_done")
    g.ldc_i4(0)
    g.call(pp_get, 2)
    g.branch("Brtrue", "ret")

    # host logic
    g.call(m_hostlogic, 0)
    g.stloc(L["hl"])
    g.ldloc(L["hl"])
    g.branch("Brfalse", "ret")
    g.ldloc(L["hl"])
    g.call(m_hostplayer, 1)
    g.stloc(L["pl"])
    g.ldloc(L["pl"])
    g.branch("Brfalse", "ret")

    # host handle
    g.ldloc(L["pl"])
    g.emit("Ldfld", f_captain)
    g.stloc(L["hs"])
    g.emit("Ldloca", L["hs"])
    g.call(m_hasvalue, 1)
    g.branch("Brfalse", "ret")
    g.emit("Ldloca", L["hs"])
    g.call(m_handle, 1)
    g.stloc(L["actor"])
    g.ldloc(L["actor"])
    g.branch("Brfalse", "ret")

    # actor / charinfo
    g.ldloc(L["actor"])
    g.emit("Ldfld", f_charinfo)
    g.stloc(L["ci"])
    g.ldloc(L["ci"])
    g.branch("Brfalse", "ret")

    mark("koi_s3_stage", 1)
    g.call(pp_save, 0)

    g.ldloc(L["actor"])
    g.call(m_getcfg, 1)
    g.stloc(L["hid"])
    g.ldstr("koi_s3_want")
    g.ldc_i4(force)
    g.call(pp_set, 2)
    g.ldc_i4(force)
    g.stloc(L["want"])
    g.ldstr("koi_s3_hid")
    g.ldloc(L["hid"])
    g.call(pp_set, 2)
    g.call(pp_save, 0)

    # validate skin exists
    g.ldloc(L["hid"])
    g.ldloc(L["want"])
    g.call(m_get_hero_skin, 2)
    g.stloc(L["rskin"])
    g.ldloc(L["rskin"])
    g.branch("Brtrue", "skin_ok")
    g.branch("Br", "fail_skin")
    g.label("skin_ok")

    # awake?
    g.ldloc(L["hid"])
    g.ldloc(L["want"])
    g.call(m_is_awake, 2)
    g.stloc(L["tmp"])
    g.ldstr("koi_s3_awake")
    g.ldloc(L["tmp"])
    g.call(pp_set, 2)
    g.ldloc(L["tmp"])
    g.branch("Brfalse", "not_awake")
    g.branch("Br", "fail_awake")
    g.label("not_awake")

    # actor type from ActorMeta
    g.ldloc(L["actor"])
    g.emit("Ldflda", f_themeta)
    g.emit("Ldfld", f_actortype)
    g.stloc(L["atype"])
    g.ldstr("koi_s3_atype")
    g.ldloc(L["atype"])
    g.call(pp_set, 2)

    # prefab
    g.ldloc(L["ci"])
    g.ldloc(L["want"])
    g.ldc_i4(-1)
    g.ldloc(L["atype"])
    g.ldc_i4(0)
    g.call(m_get_prefab, 5)
    g.stloc(L["prefab"])
    g.ldloc(L["prefab"])
    g.call(m_str_null, 1)
    g.branch("Brtrue", "fail_prefab")
    g.ldstr("koi_s3_prefab")
    g.ldloc(L["prefab"])
    g.call(pp_setstr, 2)
    g.call(pp_save, 0)

    # context
    g.call(m_ctx_get, 0)
    g.stloc(L["ctx"])
    g.ldloc(L["ctx"])
    g.ldloc(L["hs"])
    g.emit("Stfld", f_src)
    g.ldloc(L["ctx"])
    g.ldloc(L["prefab"])
    g.emit("Stfld", f_prefab)
    g.ldloc(L["ctx"])
    g.ldc_i4(1)
    g.emit("Stfld", f_trans)
    g.ldloc(L["ctx"])
    g.ldc_i4(1)
    g.emit("Stfld", f_force)

    g.call(m_am_inst, 0)
    g.stloc(L["am"])
    g.ldloc(L["am"])
    g.branch("Brfalse", "fail_am_null")
    g.ldloc(L["am"])
    g.call(m_am_mode, 1)
    g.stloc(L["tmp"])
    g.ldstr("koi_s3_mode")
    g.ldloc(L["tmp"])
    g.call(pp_set, 2)
    g.ldloc(L["tmp"])
    g.branch("Brfalse", "fail_mode")
    g.branch("Br", "mode_ok")
    g.label("mode_ok")

    g.ldloc(L["am"])
    g.ldloc(L["prefab"])
    g.ldc_i4(0)
    g.ldnull()
    g.emit("Ldftn", m_change_cb)
    g.newobj(m_cb_ctor, 2)
    g.stloc(L["cb"])
    g.ldloc(L["cb"])
    g.ldc_i4(2)
    g.ldloc(L["ctx"])
    g.ldc_i4(0)
    g.call(m_am_load, 7)
    g.emit("Pop")
    g.branch("Br", "ok")

    g.label("fail_skin")
    g.branch("Br", "done_skin")
    g.label("fail_awake")
    g.branch("Br", "done_awake")
    g.label("fail_prefab")
    g.branch("Br", "done_prefab")
    g.label("fail_am_null")
    g.ldloc(L["ctx"])
    g.call(m_release, 1)
    g.branch("Br", "done_am")
    g.label("fail_mode")
    g.ldloc(L["ctx"])
    g.call(m_release, 1)
    g.branch("Br", "done_mode")

    g.label("done_skin")
    done(2)
    g.label("done_awake")
    done(3)
    g.label("done_prefab")
    done(4)
    g.label("done_am")
    done(5)
    g.label("done_mode")
    done(6)
    g.label("ok")
    done(99)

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

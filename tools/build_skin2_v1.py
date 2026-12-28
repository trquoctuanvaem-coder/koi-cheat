#!/usr/bin/env python3
"""Koi Skin engine - phan HeroSkin_2 (Project.Plugins_d).

Hook actor server data de skin da chon trong PlayerPrefs koi_skin_<heroId>
duoc ap vao ca lobby display (hero select) lan battle:
- ActorServerDataProvider.ConvertServerHeroInfo(...)
- ActorServerDataProvider.AddHeroServerInfo(uint, COMDT_CHOICEHERO, Dictionary<int,uint>)
"""
from __future__ import annotations

import os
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
P = "Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
MSC = "mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
AOV = "AovTdr, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
STRING = f"System.String, {MSC}"
INT32 = f"System.Int32, {MSC}"
UINT32 = f"System.UInt32, {MSC}"
UINT16 = f"System.UInt16, {MSC}"
INT64 = f"System.Int64, {MSC}"
BYTE = f"System.Byte, {MSC}"
BOOL = f"System.Boolean, {MSC}"
PP = "UnityEngine.PlayerPrefs, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
ASDP = f"LDataProvider.ActorServerDataProvider, {PPJ}"
AMETA = f"ActorMeta, {PPJ}"
ASD = f"ActorServerData, {PPJ}"
ASD_REF = f"ActorServerData&, {PPJ}"
ASD_MD5 = f"ActorServerData+SkinCheckMD5, {PPJ}"
CHOICE = f"CSProtocol.COMDT_CHOICEHERO, {AOV}"
HEROINFO = f"CSProtocol.COMDT_HEROINFO, {AOV}"
COMMON = f"CSProtocol.COMDT_HERO_COMMON_INFO, {AOV}"
CSKIN = f"Assets.Scripts.GameSystem.CSkinInfo, {P}"
RESSKIN = f"ResData.ResHeroSkin, {AOV}"
DICT = f"System.Collections.Generic.Dictionary`2[[{INT32}],[{UINT32}]], {MSC}"


def add_em(b: ic.IFixBinary, decl_idx: int, name: str, params: list[int],
           gen_args: list[int] | None = None) -> int:
    sig = ic.ExternMethodSig(bool(gen_args), decl_idx, name, list(gen_args or []), list(params))
    b.extern_methods.append(sig)
    return len(b.extern_methods) - 1


def add_skin2_hooks(b: ic.IFixBinary) -> None:
    def T(aqn: str) -> int:
        return kh.ensure_type(b, aqn)

    t_str, t_int, t_uint, t_u16 = T(STRING), T(INT32), T(UINT32), T(UINT16)
    t_i64, t_byte, t_bool = T(INT64), T(BYTE), T(BOOL)
    t_asdp = T(ASDP)
    t_ameta, t_asd, t_asdref = T(AMETA), T(ASD), T(ASD_REF)
    t_md5, t_choice, t_heroinfo, t_common = T(ASD_MD5), T(CHOICE), T(HEROINFO), T(COMMON)
    t_cskin, t_resskin, t_dict = T(CSKIN), T(RESSKIN), T(DICT)

    # extern methods
    m_apply = add_em(b, t_asdp, "ApplyExtraInfoRule", [t_uint, t_choice])
    m_convert = add_em(b, t_asdp, "ConvertServerHeroInfo", [t_uint, t_asdref, t_choice, t_dict])
    m_add2 = add_em(b, t_asdp, "AddHeroServerInfo", [t_uint, t_asd, t_bool])
    m_asd_ctor = add_em(b, t_asd, ".ctor", [])
    m_asd_reset = add_em(b, t_asd, "Reset", [])
    m_getskin = add_em(b, t_cskin, "GetHeroSkin", [t_uint, t_uint])
    m_isawake = add_em(b, t_cskin, "IsAwakeSkin", [t_uint, t_uint])
    m_pp_get = add_em(b, t_pp := T(PP), "GetInt", [t_str, t_int])
    m_uint_tostr = add_em(b, t_uint, "ToString", [])
    m_concat = add_em(b, t_str, "Concat", [t_str, t_str])

    # fields
    f_base = len(b.fields); b.fields.append(ic.FieldDef(False, t_choice, "stBaseInfo"))
    f_common = len(b.fields); b.fields.append(ic.FieldDef(False, t_heroinfo, "stCommonInfo"))
    f_heroid = len(b.fields); b.fields.append(ic.FieldDef(False, t_common, "dwHeroID"))
    f_ws = len(b.fields); b.fields.append(ic.FieldDef(False, t_common, "wSkinID"))
    f_wake = len(b.fields); b.fields.append(ic.FieldDef(False, t_choice, "bSkinWakeLevel"))
    f_mask = len(b.fields); b.fields.append(ic.FieldDef(False, t_choice, "ullSkinWakeFeatureMask"))
    f_needchk = len(b.fields); b.fields.append(ic.FieldDef(False, t_choice, "bSkinNeedCheckFlag"))
    f_skinid = len(b.fields); b.fields.append(ic.FieldDef(False, t_asd, "SkinId"))
    f_meta = len(b.fields); b.fields.append(ic.FieldDef(False, t_asd, "TheActorMeta"))
    f_awaken = len(b.fields); b.fields.append(ic.FieldDef(False, t_asd, "AwakenLevel"))
    f_md5 = len(b.fields); b.fields.append(ic.FieldDef(False, t_asd, "skinMD5"))
    f_metaskin = len(b.fields); b.fields.append(ic.FieldDef(False, t_ameta, "SkinID"))
    f_metaconfig = len(b.fields); b.fields.append(ic.FieldDef(False, t_ameta, "ConfigId"))
    f_md5need = len(b.fields); b.fields.append(ic.FieldDef(False, t_md5, "needCheck"))

    # ---- ConvertServerHeroInfo(uint playerId, ActorServerData& data,
    #                            COMDT_CHOICEHERO choice, Dictionary<int,uint> ori) ----
    # locals: 0=common, 1=heroId, 2=want, 3=wake, 4=base, 5=resSkin, 6=applied, 7=meta
    g = Asm(b, locals_count=8, max_stack=16)
    g.ldc_i4(0); g.stloc(6)

    # read heroId from choice.stBaseInfo.stCommonInfo
    g.ldarg(3); g.branch("Brfalse", "call_native")
    g.ldarg(3); g.emit("Ldfld", f_base); g.stloc(4)
    g.ldloc(4); g.branch("Brfalse", "call_native")
    g.ldloc(4); g.emit("Ldfld", f_common); g.stloc(0)
    g.ldloc(0); g.branch("Brfalse", "call_native")
    g.ldloc(0); g.emit("Ldfld", f_heroid); g.stloc(1)
    g.ldloc(1); g.branch("Brfalse", "call_native")

    # want = PlayerPrefs.GetInt("koi_skin_" + heroId.ToString(), 0)
    g.ldstr("koi_skin_")
    g.ldloc(1); g.call(m_uint_tostr, 1)
    g.call(m_concat, 2)
    g.ldc_i4(0); g.call(m_pp_get, 2)
    g.stloc(2)
    g.ldloc(2); g.ldc_i4(0); g.branch("Ble", "call_native")
    g.ldloc(2); g.ldc_i4(65535); g.branch("Bgt_Un", "call_native")

    # validate skin exists
    g.ldloc(1); g.ldloc(2); g.call(m_getskin, 2); g.stloc(5)
    g.ldloc(5); g.branch("Brfalse", "call_native")

    # wake = (IsAwakeSkin(heroId, want) && GetInt("UnlockEvo5",1)!=0) ? 5 : 0
    g.ldc_i4(0); g.stloc(3)
    g.ldloc(1); g.ldloc(2); g.call(m_isawake, 2); g.branch("Brfalse", "wake_done")
    g.ldstr("UnlockEvo5"); g.ldc_i4(1); g.call(m_pp_get, 2); g.branch("Brfalse", "wake_done")
    g.ldc_i4(5); g.stloc(3)
    g.label("wake_done")

    # override choice fields before native conversion
    g.ldloc(0); g.ldloc(2); g.emit("Conv_U2", 0); g.emit("Stfld", f_ws)
    g.ldarg(3); g.ldloc(3); g.emit("Conv_U1", 0); g.emit("Stfld", f_wake)
    g.ldarg(3)
    g.ldloc(3); g.branch("Brfalse", "mask0")
    g.ldc_i4(-1); g.emit("Conv_I8", 0); g.branch("Br", "mask_store")
    g.label("mask0"); g.ldc_i4(0); g.emit("Conv_I8", 0)
    g.label("mask_store"); g.emit("Stfld", f_mask)
    g.ldarg(3); g.ldc_i4(0); g.emit("Stfld", f_needchk)
    g.ldc_i4(1); g.stloc(6)

    g.label("call_native")
    g.ldarg(0); g.ldarg(1); g.ldarg(2); g.ldarg(3); g.ldarg(4)
    g.call(m_convert, 5)

    g.ldloc(6); g.branch("Brfalse", "ret")

    # force converted data to chosen skin (defeats ori-skin map / defaults)
    g.ldarg(2); g.emit("Ldind_Ref", 0); g.ldloc(2); g.emit("Stfld", f_skinid)
    g.ldarg(2); g.emit("Ldind_Ref", 0); g.ldloc(3); g.emit("Stfld", f_awaken)
    g.ldarg(2); g.emit("Ldind_Ref", 0); g.emit("Ldfld", f_meta); g.stloc(7)
    g.emit("Ldloca", 7); g.ldloc(2); g.emit("Stfld", f_metaskin)
    g.ldarg(2); g.emit("Ldind_Ref", 0); g.ldloc(7); g.emit("Stfld", f_meta)
    g.ldarg(2); g.emit("Ldind_Ref", 0); g.emit("Ldflda", f_md5)
    g.ldc_i4(0); g.emit("Stfld", f_md5need)

    g.label("ret")
    g.emit("Ret", 0)
    mid = g.add_method()
    kh.add_fix(b, ASDP, "ConvertServerHeroInfo", [UINT32, ASD_REF, CHOICE, DICT], mid)

    # ---- AddHeroServerInfo(uint, COMDT_CHOICEHERO, Dictionary<int,uint>) ----
    # locals: 0=common, 1=heroId, 2=want, 3=data, 4=wake, 5=resskin, 6=meta
    g = Asm(b, locals_count=7, max_stack=16)
    g.ldarg(2); g.branch("Brfalse", "ret")
    g.ldarg(2); g.emit("Ldfld", f_base); g.stloc(0)
    g.ldloc(0); g.branch("Brfalse", "ret")
    g.ldloc(0); g.emit("Ldfld", f_common); g.stloc(0)
    g.ldloc(0); g.branch("Brfalse", "ret")
    g.ldloc(0); g.emit("Ldfld", f_heroid); g.stloc(1)
    g.ldloc(1); g.branch("Brfalse", "ret")

    # ApplyExtraInfoRule(playerId, serverHeroInfo)
    g.ldarg(0); g.ldarg(1); g.ldarg(2); g.call(m_apply, 3)

    # want = PlayerPrefs.GetInt("koi_skin_" + heroId.ToString(), 0)
    g.ldstr("koi_skin_"); g.ldloc(1); g.call(m_uint_tostr, 1); g.call(m_concat, 2)
    g.ldc_i4(0); g.call(m_pp_get, 2); g.stloc(2)
    g.ldloc(2); g.ldc_i4(0); g.branch("Ble", "ret")
    g.ldloc(1); g.ldloc(2); g.call(m_getskin, 2); g.stloc(5)
    g.ldloc(5); g.branch("Brfalse", "ret")

    g.ldc_i4(0); g.stloc(4)
    g.ldloc(1); g.ldloc(2); g.call(m_isawake, 2); g.branch("Brfalse", "no_awake")
    g.ldstr("UnlockEvo5"); g.ldc_i4(1); g.call(m_pp_get, 2); g.branch("Brfalse", "no_awake")
    g.ldc_i4(5); g.stloc(4)
    g.ldarg(2); g.ldc_i4(-1); g.emit("Conv_I8", 0); g.emit("Stfld", f_mask)
    g.branch("Br", "set_common")
    g.label("no_awake")
    g.ldarg(2); g.ldc_i4(0); g.emit("Conv_I8", 0); g.emit("Stfld", f_mask)
    g.label("set_common")
    g.ldloc(0); g.ldloc(2); g.emit("Conv_U2", 0); g.emit("Stfld", f_ws)
    g.ldarg(2); g.ldc_i4(0); g.emit("Stfld", f_needchk)
    g.ldarg(2); g.ldloc(4); g.emit("Conv_U1", 0); g.emit("Stfld", f_wake)

    g.newobj(m_asd_ctor, 0); g.stloc(3)
    g.ldloc(3); g.call(m_asd_reset, 1)
    g.ldloc(3); g.emit("Ldflda", f_meta); g.ldloc(1); g.emit("Stfld", f_metaconfig)

    g.ldarg(0); g.ldarg(1); g.emit("Ldloca", 3); g.ldarg(2); g.ldarg(3)
    g.call(m_convert, 5)

    g.ldloc(3); g.ldloc(2); g.emit("Stfld", f_skinid)
    g.ldloc(3); g.ldloc(4); g.emit("Stfld", f_awaken)
    g.ldloc(3); g.emit("Ldfld", f_meta); g.stloc(6)
    g.emit("Ldloca", 6); g.ldloc(2); g.emit("Stfld", f_metaskin)
    g.ldloc(3); g.ldloc(6); g.emit("Stfld", f_meta)
    g.ldloc(3); g.emit("Ldflda", f_md5); g.ldc_i4(0); g.emit("Stfld", f_md5need)

    g.ldarg(0); g.ldarg(1); g.ldloc(3); g.ldc_i4(1); g.call(m_add2, 4)
    g.label("ret")
    g.emit("Ret", 0)
    mid = g.add_method()
    kh.add_fix(b, ASDP, "AddHeroServerInfo", [UINT32, CHOICE, DICT], mid)


def main() -> int:
    tag = sys.argv[1] if len(sys.argv) > 1 else "skin7"
    b = ic.parse(PLAIN.read_bytes())
    add_skin2_hooks(b)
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

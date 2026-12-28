#!/usr/bin/env python3
"""Koi Skin engine - phan HeroSkin_1 (Project_d).

Sinh cac hook mo khoa skin + chon skin theo PlayerPrefs koi_skin_<heroId>:
- CRoleInfo.GetHeroWearSkinId, CSkinInfo.GetSkinCfgId
- CRoleInfo.IsHaveHeroSkin x3, GetSkinOwnState x2, IsCanUseSkin
- CRoleInfo.GetHeroSkinCount, GetHeroSkinWakeData
- AwakeSkinHelper.GetAwakeSkinData
- HeroSelectNormalWindow.OnClickSelectHeroSkin / HeroSelectBanPickWindow.HeroSelect_OnSkinSelect
- CharacterModelParam.InitMasterAwakeSkin
- CharacterCustomizationUtils.IsSkinAwakenLobbyResourceReady

Dung lai tu tools/koi_vm.py + koi_hooklib.py; co the goi add_skin_hooks(b) tu
generator menu khac.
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
from port_old_fixes import port_fixes  # noqa: E402
from koi_vm import Asm  # noqa: E402

PLAIN = Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_plain\HeroSkin_1.bin")
P = "Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
MSC = "mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
STRING = f"System.String, {MSC}"
INT32 = f"System.Int32, {MSC}"
UINT32 = f"System.UInt32, {MSC}"
BOOL = f"System.Boolean, {MSC}"
U64 = f"System.UInt64, {MSC}"
CROLE = f"Assets.Scripts.GameSystem.CRoleInfo, {P}"
CSKIN = f"Assets.Scripts.GameSystem.CSkinInfo, {P}"
OWNSTATE = f"Assets.Scripts.GameSystem.RoleInfoOwnState, {P}"
CMGR = f"Assets.Scripts.GameSystem.CRoleInfoManager, {P}"
AWAKESKIN = f"Assets.Scripts.GameSystem.AwakeSkinHelper, {P}"
CHARPARAM = f"Assets.Scripts.GameSystem.CharacterModelParam, {P}"
CUSTOM = f"Assets.Scripts.GameSystem.CharacterCustomizationUtils, {P}"
HSNW = f"Assets.Scripts.GameSystem.HeroSelectNormalWindow, {P}"
HSBP = f"Assets.Scripts.GameSystem.HeroSelectBanPickWindow, {P}"
CUIEVENT = f"Assets.Scripts.UI.OLDSYS_CUIEvent, {P}"
UIEVENTPARAMS = f"Assets.Scripts.UI.stUIEventParams, {P}"
AOV = "AovTdr, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
WAKE = f"CSProtocol.COMDT_HERO_SKIN_WAKE_DATA, {AOV}"
WAKELIST = f"System.Collections.Generic.List`1[[{WAKE}]], {MSC}"


def add_em(b: ic.IFixBinary, decl_idx: int, name: str, params: list[int]) -> int:
    sig = ic.ExternMethodSig(False, decl_idx, name, [], list(params))
    b.extern_methods.append(sig)
    return len(b.extern_methods) - 1


def find_em(b: ic.IFixBinary, decl_aqn: str, name: str, params: list[int] | None = None) -> int | None:
    for i, m in enumerate(b.extern_methods):
        if b.extern_types[m.decl_type] == decl_aqn and m.name == name:
            if params is None or list(m.params) == params:
                return i
    return None


def add_field(b: ic.IFixBinary, decl_idx: int, name: str, ftype_idx: int) -> int:
    b.fields.append(ic.FieldDef(False, decl_idx, name))
    return len(b.fields) - 1


def pref_key_concat(g: Asm, hero_local: int, m_concat: int, m_uint_tostr: int, prefix: str = "koi_skin_") -> None:
    g.ldstr(prefix)
    g.ldloc(hero_local)
    g.call(m_uint_tostr, 1)
    g.call(m_concat, 2)


def add_skin_hooks(b: ic.IFixBinary) -> None:
    """Append toan bo hook skin vao binary IFix (HeroSkin_1)."""

    def T(aqn: str) -> int:
        return kh.ensure_type(b, aqn)

    t_str, t_int, t_uint, t_bool = T(STRING), T(INT32), T(UINT32), T(BOOL)
    t_u64 = T(U64)
    t_crole, t_cskin, t_own = T(CROLE), T(CSKIN), T(OWNSTATE)
    t_cmgr, t_awake = T(CMGR), T(AWAKESKIN)
    t_charparam, t_custom = T(CHARPARAM), T(CUSTOM)
    t_hsnw, t_hsbp = T(HSNW), T(HSBP)
    t_cuievent, t_uieventparams = T(CUIEVENT), T(UIEVENTPARAMS)
    t_wake, t_wakelist = T(WAKE), T(WAKELIST)

    ex = kh.playerprefs_exts(b)
    pp_get = ex["GetInt"]
    pp_set = ex["SetInt"]
    ex_type = T("UnityEngine.PlayerPrefs, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null")
    pp_has = ex.get("HasKey") or add_em(b, ex_type, "HasKey", [t_str])
    pp_del = ex.get("DeleteKey") or add_em(b, ex_type, "DeleteKey", [t_str])
    pp_save = ex["Save"]
    DBG = os.environ.get("KOI_DEBUG") == "1"

    def dbg(g: Asm, key: str, val) -> None:
        if not DBG:
            return
        g.ldstr(key)
        val(g)
        g.call(pp_set, 2)
        g.call(pp_save, 0)

    m_concat = add_em(b, t_str, "Concat", [t_str, t_str])
    m_uint_tostr = add_em(b, t_uint, "ToString", [])
    m_getskin = add_em(b, t_cskin, "GetHeroSkin", [t_uint, t_uint])
    m_skinid = add_em(b, t_cskin, "GetHeroSkinID", [t_uint, t_uint])
    m_skincnt = add_em(b, t_cskin, "GetHeroSkinCnt", [t_uint])
    m_isawake1 = add_em(b, t_cskin, "IsAwakeSkin", [t_uint])
    m_isawake2 = add_em(b, t_cskin, "IsAwakeSkin", [t_uint, t_uint])

    m_ownhero = add_em(b, t_crole, "IsOwnHero", [t_uint])
    m_wake_data = add_em(b, t_awake, "GetAwakeSkinData", [t_uint])

    m_master = add_em(b, t_cmgr, "GetMasterRoleInfo", [])
    m_list_item = add_em(b, t_wakelist, "get_Item", [t_int])
    m_list_count = add_em(b, t_wakelist, "get_Count", [])
    m_wake_ctor = add_em(b, t_wake, ".ctor", [])

    m_refresh_hero = add_em(b, t_hsnw, "RefreshHeroPanel", [t_bool, t_bool, t_bool])
    m_refresh_skin = add_em(b, t_hsnw, "RefreshSkinPanel", [])
    m_refresh_center = add_em(b, t_hsbp, "RefreshCenter", [])

    # fields
    f_hero_common = add_field(b, t_crole, "HeroSkinWakeDatas", t_wakelist)
    f_wake_skinid = add_field(b, t_wake, "dwWakeSkinID", t_uint)
    f_wake_level = add_field(b, t_wake, "bWakeLevel", T(f"System.Byte, {MSC}"))
    f_wake_mask = add_field(b, t_wake, "ullWakeFeatureMask", t_u64)
    f_wear_level = add_field(b, t_wake, "bCurWearLevel", T(f"System.Byte, {MSC}"))
    f_wear_mask = add_field(b, t_wake, "ullWearFeatureMask", t_u64)

    f_cm_skin = add_field(b, t_charparam, "m_skinEntry", t_uint)
    f_cm_hero = add_field(b, t_charparam, "m_heroEntry", t_uint)
    f_cm_awake = add_field(b, t_charparam, "m_awakeLevel", t_uint)

    f_ev_params = add_field(b, t_cuievent, "m_eventParams", t_uieventparams)
    f_ev_heroid = add_field(b, t_uieventparams, "heroId", t_uint)
    f_ev_skinid = add_field(b, t_uieventparams, "skinId", t_uint)

    # helper: tra selected skin tu PlayerPrefs vao local; tra ve true neu hop le (1..65535)
    def load_selected(g: Asm, hero_local: int, out_local: int, key_local: int) -> None:
        pref_key_concat(g, hero_local, m_concat, m_uint_tostr)
        g.stloc(key_local)
        g.ldloc(key_local)
        g.ldc_i4(0)
        g.call(pp_get, 2)
        g.stloc(out_local)
        g.ldloc(out_local)
        g.ldc_i4(0)
        g.branch("Ble", "bad_" + str(id(g)))
        g.ldloc(out_local)
        g.ldc_i4(65535)
        g.branch("Bgt_Un", "bad_" + str(id(g)))
        g.branch("Br", "ok_" + str(id(g)))
        g.label("bad_" + str(id(g)))
        g.ldc_i4(0)
        g.stloc(out_local)
        g.label("ok_" + str(id(g)))

    # ---- Port 1:1 oldmod fixes 29..37, 40 (unlock + wear skin hooks) ----------
    old_plain = Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\yangjiii\old_HeroSkin_1.plain")
    old = ic.parse(old_plain.read_bytes())
    port_fixes(
        b, old, [29, 30, 31, 32, 33, 34, 35, 36, 37, 40],
        s_remaps={139: "koi_skin_"},
        ldc_remaps={(40, 27): 0},
    )

    # ---- Port 1:1 oldmod fixes 52..64 (AwakeSkinHelper, InitMasterAwakeSkin,
    #      IsSkinAwakenLobbyResourceReady, CameraSystem.GetZoomRate, TriggerParticle) ----
    old_plain = Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\yangjiii\old_HeroSkin_1.plain")
    old = ic.parse(old_plain.read_bytes())
    port_fixes(
        b, old, [52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64],
        s_remaps={213: "koi_camera_zoom", 139: "koi_skin_"},
        ldc_remaps={(62, 29): 0},
    )

    # ---- HeroSelectNormalWindow.OnClickSelectHeroSkin(heroId, skinId) -----
    g = Asm(b, locals_count=2, max_stack=8)
    dbg(g, "koi_dbg_click", lambda x: x.ldarg(2))
    g.ldstr("koi_skin_")
    g.ldarg(1); g.call(m_uint_tostr, 1)
    g.call(m_concat, 2)
    g.stloc(0)
    g.ldloc(0); g.ldarg(2); g.call(pp_set, 2)
    g.ldstr("koi_cur_hero"); g.ldarg(1); g.call(pp_set, 2)
    g.call(pp_save, 0)
    g.ldarg(0); g.ldc_i4(1); g.ldc_i4(1); g.ldc_i4(1); g.call(m_refresh_hero, 4)
    g.ldarg(0); g.call(m_refresh_skin, 1)
    g.emit("Ret", 0)
    mid = g.add_method()
    kh.add_fix(b, HSNW, "OnClickSelectHeroSkin", [UINT32, UINT32], mid)

    # ---- HeroSelectBanPickWindow.HeroSelect_OnSkinSelect(CUIEvent) --------
    g = Asm(b, locals_count=3, max_stack=8)
    g.ldarg(1); g.branch("Brfalse", "ret")
    g.ldarg(1)
    g.emit("Ldflda", f_ev_params)
    g.emit("Ldfld", f_ev_heroid)
    g.stloc(0)
    g.ldarg(1)
    g.emit("Ldflda", f_ev_params)
    g.emit("Ldfld", f_ev_skinid)
    g.stloc(1)
    g.ldstr("koi_skin_")
    g.ldloc(0); g.call(m_uint_tostr, 1)
    g.call(m_concat, 2)
    g.stloc(2)
    g.ldloc(2); g.ldloc(1); g.call(pp_set, 2)
    g.ldstr("koi_cur_hero"); g.ldloc(0); g.call(pp_set, 2)
    g.call(pp_save, 0)
    g.ldarg(0); g.call(m_refresh_center, 1)
    g.label("ret")
    g.emit("Ret", 0)
    mid = g.add_method()
    kh.add_fix(b, HSBP, "HeroSelect_OnSkinSelect", [CUIEVENT], mid)


def main() -> int:
    tag = sys.argv[1] if len(sys.argv) > 1 else "skin8"
    b = ic.parse(PLAIN.read_bytes())
    add_skin_hooks(b)
    if os.environ.get("KOI_NO_MENU") != "1":
        from test_esp17 import add_koi_menu
        add_koi_menu(b, tag)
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

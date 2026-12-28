import sys
from pathlib import Path
src = Path('tools/test_esp14.py').read_text(encoding='utf-8')
s = src

s = s.replace(
    'MMSYS = "Assets.Scripts.GameSystem.MinimapSys, Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"',
    'MMSYS = "Assets.Scripts.GameSystem.MinimapSys, Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"\n'
    'MMUT = "Assets.Scripts.GameSystem.MiniMapSysUT, Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"'
)
s = s.replace(
    '    t_mm = kh.ensure_type(b, MMSYS)',
    '    t_mm = kh.ensure_type(b, MMSYS)\n    t_mmut = kh.ensure_type(b, MMUT)'
)
s = s.replace(
    '    m_mm_scale = add_em(b, t_mm, "get_MinimapScale", [])',
    '    m_mm_scale = add_em(b, t_mm, "get_MinimapScale", [])\n'
    '    m_ut_wp2 = add_em(b, t_mmut, "Set3DUIWorldPos_ByScreenPoint", [t_vec3, t_bool])'
)
s = s.replace(
    '    f_mytr = len(b.fields)\n    b.fields.append(ic.FieldDef(False, t_al, "myTransform"))',
    '    f_mytr = len(b.fields)\n    b.fields.append(ic.FieldDef(False, t_al, "myTransform"))\n'
    '    f_mm_bpos = len(b.fields)\n    b.fields.append(ic.FieldDef(False, t_mm, "mmBGMap_3dui_Pos"))\n'
    '    f_mm_bscr = len(b.fields)\n    b.fields.append(ic.FieldDef(False, t_mm, "mmBGMap_3dui_screenPos"))\n'
    '    f_mm_bw = len(b.fields)\n    b.fields.append(ic.FieldDef(False, t_mm, "mmBGMap_3dui_width"))'
)
s = s.replace(
    '        "omenu", "oicon", "fx", "fy", "frame", "tr",\n    ]',
    '        "omenu", "oicon", "fx", "fy", "frame", "tr",\n'
    '        "mmo", "p3a", "p0", "p1", "p2", "hl", "he", "ha", "hf", "idx", "mmscr",\n    ]'
)
anchor = '''    g.call(m_kf_am, 0)
    g.stloc(L["am"])
    g.ldloc(L["am"])
    g.branch("Brfalse", "esp_done")
'''
assert anchor in s
probe = anchor + '''    # ================= PROBE minimap =================
    g.call(m_time, 0)
    g.emit("Conv_I4")
    g.stloc(L["t"])
    g.ldstr("koi_p13_t")
    g.ldc_i4(-1)
    g.call(get, 2)
    g.ldloc(L["t"])
    g.emit("Ceq")
    g.branch("Brtrue", "p13_skip")
    g.ldstr("koi_p13_t")
    g.ldloc(L["t"])
    g.call(set_, 2)
    g.call(m_hub_mm, 0)
    g.stloc(L["mmo"])
    g.ldloc(L["mmo"])
    g.branch("Brfalse", "p13_save")

    def stf(fld, key, base_loc):
        g.ldstr(key)
        g.ldloc(L[base_loc]); g.emit("Ldfld", fld)
        g.call(m_pp_setfloat, 2)

    def store_v2(ext, prefix):
        g.ldloc(L["mmo"]); g.call(ext, 1); g.stloc(L["mmscr"])
        stf(f_v2x, prefix + "x", "mmscr"); stf(f_v2y, prefix + "y", "mmscr")

    store_v2(m_mm_screenpos, "k13_p")
    store_v2(m_mm_screensize, "k13_s")
    store_v2(m_mm_texsize, "k13_t")
    g.ldloc(L["mmo"]); g.emit("Ldfld", f_mm_bpos); g.stloc(L["p0"])
    for ax, fl in (("x", f_v3x), ("y", f_v3y), ("z", f_v3z)):
        g.ldstr("k13_b" + ax); g.ldloc(L["p0"]); g.emit("Ldfld", fl); g.call(m_pp_setfloat, 2)
    g.ldloc(L["mmo"]); g.emit("Ldfld", f_mm_bscr); g.stloc(L["mmscr"])
    stf(f_v2x, "k13_bscx", "mmscr"); stf(f_v2y, "k13_bscy", "mmscr")
    g.ldstr("k13_bw"); g.ldloc(L["mmo"]); g.emit("Ldfld", f_mm_bw); g.call(m_pp_setfloat, 2)

    def mm_wp(fx, fy, loc):
        g.ldloc(L["mmo"]); g.ldc_r4(fx); g.ldc_r4(fy); g.call(m_mm_worldpos, 3); g.stloc(L[loc])
        for ax, fl in (("x", f_v3x), ("y", f_v3y), ("z", f_v3z)):
            g.ldstr(f"k13_{loc}_{ax}"); g.ldloc(L[loc]); g.emit("Ldfld", fl); g.call(m_pp_setfloat, 2)

    mm_wp(0.0, 0.0, "p0")
    mm_wp(202.5, 0.0, "p1")
    mm_wp(0.0, 202.5, "p2")

    # enemy hero dau tien
    g.ldloc(L["am"]); g.call(m_am_heros, 1); g.stloc(L["hl"])
    g.ldloc(L["hl"]); g.branch("Brfalse", "p13_save")
    g.ldloc(L["hl"]); g.call(m_ienum_getenum, 1); g.stloc(L["he"])
    g.ldc_i4(0); g.stloc(L["idx"])
    g.label("p13_loop")
    g.ldloc(L["he"]); g.call(m_ienum_move, 1); g.branch("Brfalse", "p13_save")
    g.ldloc(L["he"]); g.call(m_ienum_cur, 1); g.stloc(L["ha"])
    g.ldloc(L["ha"]); g.branch("Brfalse", "p13_loop")
    g.ldloc(L["ha"]); g.call(handle_ext, 1); g.stloc(L["ha"])
    g.ldloc(L["ha"]); g.branch("Brfalse", "p13_loop")
    g.ldloc(L["ha"]); g.call(m_al_ishost, 1); g.branch("Brtrue", "p13_loop")
    g.ldloc(L["ha"]); g.call(m_al_pos, 1); g.stloc(L["p3a"])
    g.ldstr("k13_cfg"); g.ldloc(L["ha"]); g.call(m_al_cfg, 1); g.emit("Conv_R4"); g.call(m_pp_setfloat, 2)
    for ax, fl in (("x", f_v3x), ("y", f_v3y), ("z", f_v3z)):
        g.ldstr("k13_w" + ax); g.ldloc(L["p3a"]); g.emit("Ldfld", fl); g.call(m_pp_setfloat, 2)
    g.ldloc(L["p3a"]); g.ldc_i4(1); g.call(m_ut_wp2, 2); g.stloc(L["p3a"])
    for ax, fl in (("x", f_v3x), ("y", f_v3y), ("z", f_v3z)):
        g.ldstr("k13_3d" + ax); g.ldloc(L["p3a"]); g.emit("Ldfld", fl); g.call(m_pp_setfloat, 2)
    g.label("p13_save")
    g.call(save, 0)
    g.label("p13_skip")
    # ================= END PROBE =================
'''
s = s.replace(anchor, probe)
Path('tools/test_esp14p.py').write_text(s, encoding='utf-8')
print('written', len(s))

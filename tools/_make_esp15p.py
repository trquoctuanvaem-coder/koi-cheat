from pathlib import Path

src = Path('tools/test_esp14.py').read_text(encoding='utf-8')
s = src

# types
s = s.replace(
    'MMSYS = "Assets.Scripts.GameSystem.MinimapSys, Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"',
    'MMSYS = "Assets.Scripts.GameSystem.MinimapSys, Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"\n'
    'MMUT = "Assets.Scripts.GameSystem.MiniMapSysUT, Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"'
)
s = s.replace(
    '    t_mm = kh.ensure_type(b, MMSYS)',
    '    t_mm = kh.ensure_type(b, MMSYS)\n    t_mmut = kh.ensure_type(b, MMUT)'
)
# externs
s = s.replace(
    '    m_mm_scale = add_em(b, t_mm, "get_MinimapScale", [])',
    '    m_mm_scale = add_em(b, t_mm, "get_MinimapScale", [])\n'
    '    m_ut_wp2 = add_em(b, t_mmut, "Set3DUIWorldPos_ByScreenPoint", [t_vec3, t_bool])\n'
    '    m_v3_ctor = add_em(b, t_vec3, ".ctor", [t_single, t_single, t_single])'
)
# locals
s = s.replace(
    '        "omenu", "oicon", "fx", "fy", "frame", "tr",\n    ]',
    '        "omenu", "oicon", "fx", "fy", "frame", "tr",\n'
    '        "mmo", "mmscr", "wpv", "r3", "hl", "he", "ha", "idx", "msx", "msy", "hex", "hey",\n    ]'
)
# insert probe after am null check
anchor = '''    g.call(m_kf_am, 0)
    g.stloc(L["am"])
    g.ldloc(L["am"])
    g.branch("Brfalse", "esp_done")
'''
assert anchor in s
probe = anchor + '''    # ================= PROBE minimap v2 =================
    g.call(m_time, 0)
    g.emit("Conv_I4")
    g.stloc(L["t"])
    g.ldstr("koi_p15_t")
    g.ldc_i4(-1)
    g.call(get, 2)
    g.ldloc(L["t"])
    g.emit("Ceq")
    g.branch("Brtrue", "p15_skip")
    g.ldstr("koi_p15_t")
    g.ldloc(L["t"])
    g.call(set_, 2)
    g.call(m_hub_mm, 0)
    g.stloc(L["mmo"])
    g.ldloc(L["mmo"])
    g.branch("Brfalse", "p15_save")

    def st_v2(ext, prefix):
        g.ldloc(L["mmo"]); g.call(ext, 1); g.stloc(L["mmscr"])
        g.ldstr(prefix + "x"); g.ldloc(L["mmscr"]); g.emit("Ldfld", f_v2x); g.call(m_pp_setfloat, 2)
        g.ldstr(prefix + "y"); g.ldloc(L["mmscr"]); g.emit("Ldfld", f_v2y); g.call(m_pp_setfloat, 2)

    st_v2(m_mm_screenpos, "k15_p")
    st_v2(m_mm_screensize, "k15_s")
    st_v2(m_mm_texsize, "k15_t")
    # minimap scale
    g.ldloc(L["mmo"]); g.call(m_mm_scale, 1); g.stloc(L["mmscr"])
    g.ldstr("k15_scx"); g.ldloc(L["mmscr"]); g.emit("Ldfld", f_v2x); g.call(m_pp_setfloat, 2)
    g.ldstr("k15_scy"); g.ldloc(L["mmscr"]); g.emit("Ldfld", f_v2y); g.call(m_pp_setfloat, 2)

    # Get3DUIObj_WorldPos at absolute final screen corners and local
    def store3(loc, key):
        for ax, fl in (("x", f_v3x), ("y", f_v3y), ("z", f_v3z)):
            g.ldstr(key + ax); g.ldloc(L[loc]); g.emit("Ldfld", fl); g.call(m_pp_setfloat, 2)

    def mmwp(fx, fy, key):
        g.ldloc(L["mmo"]); g.ldc_r4(fx); g.ldc_r4(fy); g.call(m_mm_worldpos, 3); g.stloc(L["r3"])
        store3("r3", key)

    mmwp(113.90625, 603.0, "k15_a00")
    mmwp(341.71875, 603.0, "k15_a10")
    mmwp(113.90625, 830.8125, "k15_a01")
    mmwp(341.71875, 830.8125, "k15_a11")
    mmwp(0.0, 0.0, "k15_l00")
    mmwp(227.8125, 0.0, "k15_l10")
    mmwp(0.0, 227.8125, "k15_l01")

    # grid world points through MiniMapSysUT.Set3DUIWorldPos_ByScreenPoint
    def ut_point(key, x, y, z):
        g.ldc_r4(x); g.ldc_r4(y); g.ldc_r4(z); g.newobj(m_v3_ctor, 3); g.stloc(L["wpv"])
        g.ldloc(L["wpv"]); g.ldc_i4(1); g.call(m_ut_wp2, 2); g.stloc(L["r3"])
        store3("r3", key)

    ut_point("k15_w000", 0.0, 0.0, 0.0)
    ut_point("k15_w200", 20.0, 0.0, 0.0)
    ut_point("k15_wn20", -20.0, 0.0, 0.0)
    ut_point("k15_w020", 0.0, 0.0, 20.0)
    ut_point("k15_w0n2", 0.0, 0.0, -20.0)
    ut_point("k15_w505", 50.0, 0.0, 50.0)
    ut_point("k15_wn5n", -50.0, 0.0, -50.0)
    ut_point("k15_w50n", 50.0, 0.0, -50.0)
    ut_point("k15_wn50", -50.0, 0.0, 50.0)

    # heroes: store host + enemy positions and helper outputs
    g.ldloc(L["am"]); g.call(m_am_heros, 1); g.stloc(L["hl"])
    g.ldloc(L["hl"]); g.branch("Brfalse", "p15_save")
    g.ldloc(L["hl"]); g.call(m_ienum_getenum, 1); g.stloc(L["he"])
    g.ldc_i4(0); g.stloc(L["idx"])
    g.label("p15_loop")
    g.ldloc(L["he"]); g.call(m_ienum_move, 1); g.branch("Brfalse", "p15_save")
    g.ldloc(L["he"]); g.call(m_ienum_cur, 1); g.stloc(L["ha"])
    g.ldloc(L["ha"]); g.branch("Brfalse", "p15_loop")
    g.ldloc(L["ha"]); g.call(handle_ext, 1); g.stloc(L["ha"])
    g.ldloc(L["ha"]); g.branch("Brfalse", "p15_loop")
    g.ldloc(L["ha"]); g.call(m_al_pos, 1); g.stloc(L["wpv"])
    g.ldloc(L["wpv"]); g.ldc_i4(1); g.call(m_ut_wp2, 2); g.stloc(L["r3"])
    # hero 0 = data keys k15_h0_*, hero 1 = k15_h1_*
    g.ldloc(L["idx"]); g.branch("Brtrue", "p15_h1")
    g.ldstr("k15_h0cfg"); g.ldloc(L["ha"]); g.call(m_al_cfg, 1); g.emit("Conv_R4"); g.call(m_pp_setfloat, 2)
    g.ldstr("k15_h0host"); g.ldloc(L["ha"]); g.call(m_al_ishost, 1); g.emit("Conv_R4"); g.call(m_pp_setfloat, 2)
    for ax, fl in (("x", f_v3x), ("y", f_v3y), ("z", f_v3z)):
        g.ldstr("k15_h0w" + ax); g.ldloc(L["wpv"]); g.emit("Ldfld", fl); g.call(m_pp_setfloat, 2)
        g.ldstr("k15_h0u" + ax); g.ldloc(L["r3"]); g.emit("Ldfld", fl); g.call(m_pp_setfloat, 2)
    g.branch("Br", "p15_next")
    g.label("p15_h1")
    g.ldloc(L["idx"]); g.ldc_i4(1); g.emit("Ceq"); g.branch("Brfalse", "p15_next")
    g.ldstr("k15_h1cfg"); g.ldloc(L["ha"]); g.call(m_al_cfg, 1); g.emit("Conv_R4"); g.call(m_pp_setfloat, 2)
    g.ldstr("k15_h1host"); g.ldloc(L["ha"]); g.call(m_al_ishost, 1); g.emit("Conv_R4"); g.call(m_pp_setfloat, 2)
    for ax, fl in (("x", f_v3x), ("y", f_v3y), ("z", f_v3z)):
        g.ldstr("k15_h1w" + ax); g.ldloc(L["wpv"]); g.emit("Ldfld", fl); g.call(m_pp_setfloat, 2)
        g.ldstr("k15_h1u" + ax); g.ldloc(L["r3"]); g.emit("Ldfld", fl); g.call(m_pp_setfloat, 2)
    g.label("p15_next")
    g.ldloc(L["idx"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["idx"])
    g.branch("Br", "p15_loop")
    g.label("p15_save")
    g.call(save, 0)
    g.label("p15_skip")
    # ================= END PROBE =================
'''
s = s.replace(anchor, probe)
Path('tools/test_esp15p.py').write_text(s, encoding='utf-8')
print('written esp15p', len(s))

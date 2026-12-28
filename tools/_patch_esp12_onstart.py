from pathlib import Path

P = Path(__file__).parent / "test_esp12.py"
lines = P.read_text(encoding="utf-8").splitlines(keepends=True)
start = next(i for i, l in enumerate(lines) if l.startswith("    names = ["))
end = next(i for i, l in enumerate(lines) if l.startswith("    # ---- helper: mot vong actors ----"))

NEW = r'''    names = [
        "evt", "etype", "mpos", "mx", "my", "esp", "tab", "obox", "oname", "omon", "opos",
        "mmx", "tex", "skin", "base", "st_lbl", "st_bold", "st_small", "st_hdr", "st_center",
        "st_right", "st_micro", "st_small_r", "st_title", "st_tab", "st_val",
        "am", "list", "enum", "actor", "vec3", "cam", "sp", "sx", "sy", "z",
        "cfg", "hp", "hpt", "vc", "draw", "count", "t", "sw", "sh", "inside", "lblname",
        "zdist", "tmp", "tmpf", "mlist", "menum", "mdraw", "mcnt", "tabx", "oline", "omin", "li",
        "p_sq", "p_pf", "p_spr", "p_tex", "p_rect", "p_uv", "p_tw", "p_th", "p_pos",
        "omenu", "oicon", "fx", "fy", "frame", "tr",
    ]
    L = {n: i for i, n in enumerate(names)}
    g = Asm(b, locals_count=len(names) + 2, max_stack=32)

    CFG_KEYS = (("koi_esp", "esp"), ("koi_tab", "tab"), ("koi_o_box", "obox"),
                ("koi_o_icon", "oicon"), ("koi_o_name", "oname"), ("koi_o_mon", "omon"),
                ("koi_o_pos", "opos"), ("koi_menu", "omenu"))

    def getint(key: str, dflt: int) -> None:
        g.ldstr(key)
        g.ldc_i4(dflt)
        g.call(get, 2)

    # ---- event info (chi doc mouse khi thuc su click) ----
    g.call(m_evt_current, 0)
    g.stloc(L["evt"])
    g.ldloc(L["evt"])
    g.call(m_evt_type, 1)
    g.stloc(L["etype"])

    # ---- config cache: lan dau doc PlayerPrefs, sau do dung static field ----
    g.emit("Ldsfld", f_init)
    g.branch("Brtrue", "cfg_load")
    for key, loc in CFG_KEYS:
        getint(key, 0)
        g.emit("Stsfld", f_cfg[loc])
        g.stloc(L[loc])
    g.call(m_scr_w, 0)
    g.emit("Stsfld", f_sw)
    g.stloc(L["sw"])
    g.call(m_scr_h, 0)
    g.emit("Stsfld", f_sh)
    g.stloc(L["sh"])
    g.call(m_time_frame, 0)
    g.emit("Stsfld", f_cfgfr)
    g.ldc_i4(1)
    g.emit("Stsfld", f_init)
    g.branch("Br", "cfg_loaded")
    g.label("cfg_load")
    for key, loc in CFG_KEYS:
        g.emit("Ldsfld", f_cfg[loc])
        g.stloc(L[loc])
    g.emit("Ldsfld", f_sw)
    g.stloc(L["sw"])
    g.emit("Ldsfld", f_sh)
    g.stloc(L["sh"])
    g.label("cfg_loaded")

    def calc_mmx() -> None:
        # mmx = 430 + opos * 620
        g.ldc_i4(430)
        g.ldloc(L["opos"])
        g.ldc_i4(620)
        g.emit("Mul")
        g.emit("Add")
        g.stloc(L["mmx"])

    calc_mmx()

    # ---- click handling (MouseDown == 0) ----
    g.ldloc(L["etype"])
    g.branch("Brtrue", "click_done")

    g.call(m_evt_mousepos, 1)
    g.stloc(L["mpos"])
    g.ldloc(L["mpos"])
    g.emit("Ldfld", f_v2x)
    g.emit("Conv_I4")
    g.stloc(L["mx"])
    g.ldloc(L["mpos"])
    g.emit("Ldfld", f_v2y)
    g.emit("Conv_I4")
    g.stloc(L["my"])

    # FAB: x in [sw-44, sw-4], y in [sh/2-26, sh/2+26]
    g.ldloc(L["mx"]); g.ldloc(L["sw"]); g.ldc_i4(44); g.emit("Sub"); g.emit("Clt")
    g.branch("Brtrue", "fab_hit_end")
    g.ldloc(L["mx"]); g.ldloc(L["sw"]); g.ldc_i4(4); g.emit("Sub"); g.emit("Cgt")
    g.branch("Brtrue", "fab_hit_end")
    g.ldloc(L["sh"]); g.ldc_i4(2); g.emit("Div"); g.ldc_i4(26); g.emit("Sub"); g.stloc(L["tmp"])
    g.ldloc(L["my"]); g.ldloc(L["tmp"]); g.emit("Clt")
    g.branch("Brtrue", "fab_hit_end")
    g.ldloc(L["tmp"]); g.ldc_i4(52); g.emit("Add"); g.stloc(L["tmp"])
    g.ldloc(L["my"]); g.ldloc(L["tmp"]); g.emit("Cgt")
    g.branch("Brtrue", "fab_hit_end")
    g.ldloc(L["omenu"])
    g.branch("Brtrue", "fab_off")
    g.ldstr("koi_menu"); g.ldc_i4(1); g.call(set_, 2)
    g.ldc_i4(1); g.stloc(L["omenu"])
    g.ldc_i4(1); g.emit("Stsfld", f_cfg["omenu"])
    g.branch("Br", "fab_save")
    g.label("fab_off")
    g.ldstr("koi_menu"); g.ldc_i4(0); g.call(set_, 2)
    g.ldc_i4(0); g.stloc(L["omenu"])
    g.ldc_i4(0); g.emit("Stsfld", f_cfg["omenu"])
    g.label("fab_save")
    g.call(save, 0)
    g.branch("Br", "click_done")
    g.label("fab_hit_end")

    # menu dang an -> bo qua click menu
    g.ldloc(L["omenu"])
    g.branch("Brfalse", "click_done")

    # nut thu gon header: mx in [mmx+430, mmx+470], my in [22,46]
    g.ldloc(L["my"]); g.ldc_i4(22); g.emit("Clt"); g.branch("Brtrue", "min_hit_end")
    g.ldloc(L["my"]); g.ldc_i4(46); g.emit("Cgt"); g.branch("Brtrue", "min_hit_end")
    g.ldloc(L["mx"]); g.ldloc(L["mmx"]); g.ldc_i4(430); g.emit("Add"); g.emit("Clt")
    g.branch("Brtrue", "min_hit_end")
    g.ldloc(L["mx"]); g.ldloc(L["mmx"]); g.ldc_i4(470); g.emit("Add"); g.emit("Cgt")
    g.branch("Brtrue", "min_hit_end")
    g.ldstr("koi_menu"); g.ldc_i4(0); g.call(set_, 2)
    g.ldc_i4(0); g.stloc(L["omenu"])
    g.ldc_i4(0); g.emit("Stsfld", f_cfg["omenu"])
    g.call(save, 0)
    g.branch("Br", "click_done")
    g.label("min_hit_end")

    # tabs: my in [54,88]
    g.ldloc(L["my"])
    g.ldc_i4(54)
    g.emit("Clt")
    g.branch("Brtrue", "tabs_done")
    g.ldloc(L["my"])
    g.ldc_i4(88)
    g.emit("Cgt")
    g.branch("Brtrue", "tabs_done")
    g.ldloc(L["mx"])
    g.ldloc(L["mmx"])
    g.emit("Sub")
    g.stloc(L["tmp"])
    g.ldloc(L["tmp"])
    g.ldc_i4(0)
    g.emit("Clt")
    g.branch("Brtrue", "tabs_done")
    g.ldloc(L["tmp"])
    g.ldc_i4(480)
    g.emit("Cgt")
    g.branch("Brtrue", "tabs_done")
    g.ldloc(L["tmp"])
    g.ldc_i4(160)
    g.emit("Div")
    g.stloc(L["tmp"])
    g.ldstr("koi_tab")
    g.ldloc(L["tmp"])
    g.call(set_, 2)
    g.call(save, 0)
    g.ldloc(L["tmp"])
    g.stloc(L["tab"])
    g.ldloc(L["tmp"])
    g.emit("Stsfld", f_cfg["tab"])
    g.label("tabs_done")

    # rows: my in [96,312], mx in [mmx+8, mmx+472], row = (my-96)/44
    g.ldloc(L["my"])
    g.ldc_i4(96)
    g.emit("Clt")
    g.branch("Brtrue", "rows_done")
    g.ldloc(L["my"])
    g.ldc_i4(312)
    g.emit("Cgt")
    g.branch("Brtrue", "rows_done")
    g.ldloc(L["mx"])
    g.ldloc(L["mmx"])
    g.ldc_i4(8)
    g.emit("Add")
    g.emit("Clt")
    g.branch("Brtrue", "rows_done")
    g.ldloc(L["mx"])
    g.ldloc(L["mmx"])
    g.ldc_i4(472)
    g.emit("Add")
    g.emit("Cgt")
    g.branch("Brtrue", "rows_done")
    g.ldloc(L["my"])
    g.ldc_i4(96)
    g.emit("Sub")
    g.ldc_i4(44)
    g.emit("Div")
    g.stloc(L["tmp"])

    def toggle(key: str, loc_name: str) -> None:
        g.ldstr(key)
        g.ldc_i4(0)
        g.call(get, 2)
        g.branch("Brfalse", f"tg_{key}_on")
        g.ldstr(key)
        g.ldc_i4(0)
        g.call(set_, 2)
        g.ldc_i4(0)
        g.stloc(L[loc_name])
        g.ldc_i4(0)
        g.emit("Stsfld", f_cfg[loc_name])
        g.branch("Br", f"tg_{key}_done")
        g.label(f"tg_{key}_on")
        g.ldstr(key)
        g.ldc_i4(1)
        g.call(set_, 2)
        g.ldc_i4(1)
        g.stloc(L[loc_name])
        g.ldc_i4(1)
        g.emit("Stsfld", f_cfg[loc_name])
        g.label(f"tg_{key}_done")
        g.call(save, 0)

    # tab 0: 4 rows
    g.ldloc(L["tab"])
    g.branch("Brtrue", "not_tab0")
    for row, (key, loc_name) in enumerate((("koi_esp", "esp"), ("koi_o_box", "obox"),
                                           ("koi_o_icon", "oicon"), ("koi_o_name", "oname"))):
        g.ldloc(L["tmp"])
        g.ldc_i4(row)
        g.emit("Ceq")
        g.branch("Brfalse", f"t0r{row}_skip")
        toggle(key, loc_name)
        g.branch("Br", "rows_done")
        g.label(f"t0r{row}_skip")
    g.branch("Br", "rows_done")
    g.label("not_tab0")
    # tab 1
    g.ldloc(L["tab"])
    g.ldc_i4(1)
    g.emit("Ceq")
    g.branch("Brfalse", "not_tab1")
    g.branch("Br", "rows_done")
    g.label("not_tab1")
    # tab 2
    g.ldloc(L["tab"])
    g.ldc_i4(2)
    g.emit("Ceq")
    g.branch("Brfalse", "rows_done")
    g.ldloc(L["tmp"])
    g.branch("Brtrue", "t2_not0")
    g.ldstr("koi_o_pos")
    g.ldc_i4(0)
    g.call(get, 2)
    g.branch("Brfalse", "pos_is0")
    g.ldstr("koi_o_pos")
    g.ldc_i4(0)
    g.call(set_, 2)
    g.ldc_i4(0)
    g.stloc(L["opos"])
    g.ldc_i4(0)
    g.emit("Stsfld", f_cfg["opos"])
    g.branch("Br", "pos_done")
    g.label("pos_is0")
    g.ldstr("koi_o_pos")
    g.ldc_i4(1)
    g.call(set_, 2)
    g.ldc_i4(1)
    g.stloc(L["opos"])
    g.ldc_i4(1)
    g.emit("Stsfld", f_cfg["opos"])
    g.label("pos_done")
    g.call(save, 0)
    g.branch("Br", "rows_done")
    g.label("t2_not0")
    g.ldloc(L["tmp"])
    g.ldc_i4(2)
    g.emit("Ceq")
    g.branch("Brfalse", "rows_done")
    # row 2: an menu
    g.ldstr("koi_menu"); g.ldc_i4(0); g.call(set_, 2)
    g.ldc_i4(0); g.stloc(L["omenu"])
    g.ldc_i4(0); g.emit("Stsfld", f_cfg["omenu"])
    g.call(save, 0)
    g.branch("Br", "rows_done")
    g.label("rows_done")
    g.label("click_done")

    # ---- chi ve o Repaint; cac event khac thoat ngay ----
    g.ldloc(L["etype"])
    g.ldc_i4(7)
    g.emit("Ceq")
    g.branch("Brfalse", "ongui_ret")

    # frame hien tai (dung cho refresh dinh ky)
    g.call(m_time_frame, 0)
    g.stloc(L["frame"])

    # refresh prefs moi 120 frame (~2s) de dong bo thay doi tu ngoai
    g.ldloc(L["frame"])
    g.emit("Ldsfld", f_cfgfr)
    g.emit("Sub")
    g.ldc_i4(120)
    g.emit("Clt")
    g.branch("Brtrue", "cfg_upd_done")
    for key, loc in CFG_KEYS:
        getint(key, 0)
        g.emit("Stsfld", f_cfg[loc])
        g.stloc(L[loc])
    g.ldloc(L["frame"])
    g.emit("Stsfld", f_cfgfr)
    calc_mmx()
    g.label("cfg_upd_done")

    # ---- texture trang co san (cache tinh) ----
    g.emit("Ldsfld", f_white)
    g.branch("Brtrue", "tex_ok")
    g.call(m_tex_white, 0)
    g.emit("Stsfld", f_white)
    g.label("tex_ok")
    g.emit("Ldsfld", f_white)
    g.stloc(L["tex"])

    # ---- styles: tao 1 lan duy nhat, cache static (khong new GUIStyle moi frame) ----
    g.emit("Ldsfld", f_stinit)
    g.branch("Brtrue", "st_ok")
    g.call(m_gui_skin, 0)
    g.stloc(L["skin"])
    g.ldloc(L["skin"])
    g.call(m_skin_label, 1)
    g.stloc(L["base"])

    for nm, size, fstyle, align in STYLE_SPECS:
        g.ldloc(L["base"])
        g.newobj(m_style_ctor, 1)
        g.stloc(L[nm])
        g.ldloc(L[nm])
        g.ldc_i4(size)
        g.call(m_style_font, 2)
        if fstyle:
            g.ldloc(L[nm])
            g.ldc_i4(fstyle)
            g.call(m_style_fstyle, 2)
        if align >= 0:
            g.ldloc(L[nm])
            g.ldc_i4(align)
            g.call(m_style_align, 2)
        g.ldloc(L[nm])
        g.emit("Stsfld", f_st[nm])
    g.ldc_i4(1)
    g.emit("Stsfld", f_stinit)
    g.label("st_ok")
    for nm, _, _, _ in STYLE_SPECS:
        g.emit("Ldsfld", f_st[nm])
        g.stloc(L[nm])

    # ---- colors: tao 1 lan, cache static (khong new Color moi lan ve) ----
    g.emit("Ldsfld", f_colinit)
    g.branch("Brtrue", "col_ok")
    for col in _COLORS:
        for x in col:
            g.ldc_r4(float(x))
        g.newobj(m_color_ctor, 4)
        g.emit("Stsfld", f_col[col])
    g.ldc_i4(1)
    g.emit("Stsfld", f_colinit)
    g.label("col_ok")

    D = Draw(g, L["tex"], m_rect_ctor, m_color_ctor, m_gui_setcolor, m_gui_drawtex,
             m_label_style, m_i2s, m_concat, color_map=f_col)

    # =====================================================================
    # 4) ESP
    # =====================================================================
    g.ldloc(L["esp"])
    g.branch("Brfalse", "esp_done")

    # camera cache: Camera.main rat dat, chi refresh moi 120 frame
    g.emit("Ldsfld", f_cam)
    g.branch("Brfalse", "cam_reload")
    g.ldloc(L["frame"])
    g.emit("Ldsfld", f_camfr)
    g.emit("Sub")
    g.ldc_i4(120)
    g.emit("Clt")
    g.branch("Brtrue", "cam_ready")
    g.label("cam_reload")
    g.call(m_cam_main, 0)
    g.stloc(L["cam"])
    g.ldloc(L["cam"])
    g.branch("Brfalse", "cam_store_done")
    g.ldloc(L["cam"])
    g.emit("Stsfld", f_cam)
    g.ldloc(L["frame"])
    g.emit("Stsfld", f_camfr)
    g.label("cam_store_done")
    g.label("cam_ready")
    g.emit("Ldsfld", f_cam)
    g.stloc(L["cam"])
    g.ldloc(L["cam"])
    g.branch("Brfalse", "esp_done")

    g.call(m_kf_am, 0)
    g.stloc(L["am"])
    g.ldloc(L["am"])
    g.branch("Brfalse", "esp_done")
    # (da bo tam ngam giua man hinh)

'''
lines[start:end] = [NEW]
P.write_text("".join(lines), encoding="utf-8")
print("patched", start, end)

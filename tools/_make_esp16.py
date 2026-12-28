from pathlib import Path

s = Path('tools/test_esp14.py').read_text(encoding='utf-8')

# ---- A) them 6 slot cache icon cho minimap ----
old = '''        ic_slots.append((fci, fti, fri))
'''
new = '''        ic_slots.append((fci, fti, fri))
    mm_slots = []
    for i in range(6):
        fci = len(b.fields)
        b.fields.append(ic.FieldDef(True, t_cui, f"koi_mm_c{i}", t_int, -1))
        fti = len(b.fields)
        b.fields.append(ic.FieldDef(True, t_cui, f"koi_mm_t{i}", t_tex, -1))
        fri = len(b.fields)
        b.fields.append(ic.FieldDef(True, t_cui, f"koi_mm_r{i}", t_rect, -1))
        mm_slots.append((fci, fti, fri))
'''
assert old in s
s = s.replace(old, new, 1)

# ---- B) init v5: bat minimap mac dinh ----
old = '''    a.label("cfg4_done")
    a.call(save, 0)
'''
new = '''    a.label("cfg4_done")
    a.ldstr("koi_cfg_v5")
    a.ldc_i4(0)
    a.call(get, 2)
    a.branch("Brtrue", "cfg5_done")
    for k, v in (("koi_o_mm", 1), ("koi_cfg_v5", 1)):
        a.ldstr(k)
        a.ldc_i4(v)
        a.call(set_, 2)
    a.label("cfg5_done")
    a.call(save, 0)
'''
assert old in s
s = s.replace(old, new, 1)

# ---- C) CFG_KEYS + locals ----
old = '''                ("koi_o_pos", "opos"), ("koi_menu", "omenu"))'''
new = '''                ("koi_o_pos", "opos"), ("koi_menu", "omenu"), ("koi_o_mm", "omm"))'''
assert old in s
s = s.replace(old, new, 1)

old = '''        "omenu", "oicon", "fx", "fy", "frame", "tr",
    ]'''
new = '''        "omenu", "oicon", "fx", "fy", "frame", "tr",
        "omm", "gx1", "gy1",
    ]'''
assert old in s
s = s.replace(old, new, 1)

old = '''    for loc in ("esp", "tab", "obox", "oicon", "oname", "omon", "opos", "omenu"):
        f_cfg[loc] = add_static(f"koi_s_cfg_{loc}", t_int)'''
new = '''    for loc in ("esp", "tab", "obox", "oicon", "oname", "omon", "opos", "omenu", "omm"):
        f_cfg[loc] = add_static(f"koi_s_cfg_{loc}", t_int)'''
assert old in s
s = s.replace(old, new, 1)

# ---- D) click rows: them row 4 minimap ----
old = '''    for row, (key, loc_name) in enumerate((("koi_esp", "esp"), ("koi_o_box", "obox"),
                                           ("koi_o_icon", "oicon"), ("koi_o_name", "oname"))):'''
new = '''    for row, (key, loc_name) in enumerate((("koi_esp", "esp"), ("koi_o_box", "obox"),
                                           ("koi_o_icon", "oicon"), ("koi_o_name", "oname"),
                                           ("koi_o_mm", "omm"))):'''
assert old in s
s = s.replace(old, new, 1)

# ---- E) ve row 4 ----
old = '''    draw_row(3, "TÊN + KHOẢNG CÁCH", "oname")
'''
new = '''    draw_row(3, "TÊN + KHOẢNG CÁCH", "oname")
    draw_row(4, "ESP MINIMAP", "omm")
'''
assert old in s
s = s.replace(old, new, 1)

# ---- F) chen minimap ESP trong vong lap hero, truoc projection ----
anchor = '''        g.label(f"{tag_name}_pos_done")
        g.ldloc(L["cam"])
'''
assert anchor in s
mm = '''        g.label(f"{tag_name}_pos_done")
        # ---------------- ESP MINIMAP (icon that tren ban do nho) ----------------
        if is_hero:
            g.ldloc(L["omm"])
            g.branch("Brfalse", f"{tag_name}_mmdone")
            g.ldloc(L["actor"])
            g.call(m_al_cfg, 1)
            g.stloc(L["cfg"])
            g.emit("Ldnull")
            g.stloc(L["p_tex"])
            for si, (fci, fti, fri) in enumerate(mm_slots):
                g.emit("Ldsfld", fci)
                g.branch("Brfalse", f"{tag_name}_mmtry{si}")
                g.emit("Ldsfld", fci)
                g.ldloc(L["cfg"])
                g.emit("Ceq")
                g.branch("Brtrue", f"{tag_name}_mmhit{si}")
                g.branch("Br", f"{tag_name}_mmskip{si}")
                g.label(f"{tag_name}_mmtry{si}")
                g.ldloc(L["cfg"])
                g.emit("Conv_U4")
                g.call(m_cui_sq, 1)
                g.stloc(L["p_sq"])
                g.ldloc(L["p_sq"])
                g.branch("Brtrue", f"{tag_name}_mmsqok{si}")
                g.branch("Br", f"{tag_name}_mmfail{si}")
                g.label(f"{tag_name}_mmsqok{si}")
                g.ldloc(L["p_sq"])
                g.ldc_i4(1)
                g.ldc_i4(0)
                g.call(m_cui_prefab, 3)
                g.stloc(L["p_pf"])
                g.ldloc(L["p_pf"])
                g.branch("Brtrue", f"{tag_name}_mmpfok{si}")
                g.branch("Br", f"{tag_name}_mmfail{si}")
                g.label(f"{tag_name}_mmpfok{si}")
                g.ldloc(L["p_pf"])
                g.call(m_cui_spr, 1)
                g.stloc(L["p_spr"])
                g.ldloc(L["p_spr"])
                g.branch("Brtrue", f"{tag_name}_mmspok{si}")
                g.branch("Br", f"{tag_name}_mmfail{si}")
                g.label(f"{tag_name}_mmspok{si}")
                g.ldloc(L["p_spr"])
                g.call(m_spr_tex, 1)
                g.stloc(L["p_tex"])
                g.ldloc(L["p_tex"])
                g.branch("Brtrue", f"{tag_name}_mmtxok{si}")
                g.branch("Br", f"{tag_name}_mmfail{si}")
                g.label(f"{tag_name}_mmtxok{si}")
                g.ldloc(L["p_tex"])
                g.call(m_tex_w, 1)
                g.stloc(L["p_tw"])
                g.ldloc(L["p_tex"])
                g.call(m_tex_h, 1)
                g.stloc(L["p_th"])
                g.ldloc(L["p_spr"])
                g.call(m_spr_trect, 1)
                g.stloc(L["p_rect"])
                g.ldloc(L["p_rect"]); g.emit("Ldfld", f_rx)
                g.ldloc(L["p_tw"]); g.emit("Conv_R4"); g.emit("Div")
                g.ldloc(L["p_rect"]); g.emit("Ldfld", f_ry)
                g.ldloc(L["p_th"]); g.emit("Conv_R4"); g.emit("Div")
                g.ldloc(L["p_rect"]); g.emit("Ldfld", f_rw)
                g.ldloc(L["p_tw"]); g.emit("Conv_R4"); g.emit("Div")
                g.ldloc(L["p_rect"]); g.emit("Ldfld", f_rh)
                g.ldloc(L["p_th"]); g.emit("Conv_R4"); g.emit("Div")
                g.newobj(m_rect_ctor, 4)
                g.stloc(L["p_uv"])
                g.ldloc(L["p_tex"]); g.emit("Stsfld", fti)
                g.ldloc(L["p_uv"]); g.emit("Stsfld", fri)
                g.ldloc(L["cfg"]); g.emit("Stsfld", fci)
                g.branch("Br", f"{tag_name}_mmloaded")
                g.label(f"{tag_name}_mmfail{si}")
                g.ldloc(L["cfg"]); g.emit("Stsfld", fci)
                g.branch("Br", f"{tag_name}_mmloaded")
                g.label(f"{tag_name}_mmskip{si}")
            g.branch("Br", f"{tag_name}_mmloaded")
            for si, (fci, fti, fri) in enumerate(mm_slots):
                g.label(f"{tag_name}_mmhit{si}")
                g.emit("Ldsfld", fti); g.stloc(L["p_tex"])
                g.emit("Ldsfld", fri); g.stloc(L["p_uv"])
                g.branch("Br", f"{tag_name}_mmloaded")
            g.label(f"{tag_name}_mmloaded")

            # toa do GUI: left=91.125, top=55.35, size=182.25; world -> [0..1] = w/109 + 0.5
            g.ldc_r4(91.125)
            g.ldc_r4(0.5)
            g.ldloc(L["vec3"]); g.emit("Ldfld", f_v3x)
            g.ldc_r4(0.009174312); g.emit("Mul"); g.emit("Add")
            g.ldc_r4(182.25); g.emit("Mul"); g.emit("Add")
            g.stloc(L["gx1"])
            g.ldc_r4(55.35)
            g.ldc_r4(0.5)
            g.ldloc(L["vec3"]); g.emit("Ldfld", f_v3z)
            g.ldc_r4(0.009174312); g.emit("Mul"); g.emit("Sub")
            g.ldc_r4(182.25); g.emit("Mul"); g.emit("Add")
            g.stloc(L["gy1"])
            # clamp trong minimap
            g.ldloc(L["gx1"]); g.ldc_r4(102.0); g.emit("Clt")
            g.branch("Brfalse", f"{tag_name}_mmx1")
            g.ldc_r4(102.0); g.stloc(L["gx1"]); g.branch("Br", f"{tag_name}_mmx2")
            g.label(f"{tag_name}_mmx1")
            g.ldloc(L["gx1"]); g.ldc_r4(262.5); g.emit("Cgt")
            g.branch("Brfalse", f"{tag_name}_mmx2")
            g.ldc_r4(262.5); g.stloc(L["gx1"])
            g.label(f"{tag_name}_mmx2")
            g.ldloc(L["gy1"]); g.ldc_r4(66.5); g.emit("Clt")
            g.branch("Brfalse", f"{tag_name}_mmy1")
            g.ldc_r4(66.5); g.stloc(L["gy1"]); g.branch("Br", f"{tag_name}_mmy2")
            g.label(f"{tag_name}_mmy1")
            g.ldloc(L["gy1"]); g.ldc_r4(226.5); g.emit("Cgt")
            g.branch("Brfalse", f"{tag_name}_mmy2")
            g.ldc_r4(226.5); g.stloc(L["gy1"])
            g.label(f"{tag_name}_mmy2")
            # nen toi + vien do
            ex = ("l", L["gx1"])
            ey = ("l", L["gy1"])
            D.fill(("sub", ex, 11.0), ("sub", ey, 11.0), 22, 22, (0.02, 0.03, 0.05, 0.86))
            D.frame(("sub", ex, 11.0), ("sub", ey, 11.0), 22, 22, 1.6, c_edge)
            g.ldloc(L["p_tex"])
            g.branch("Brfalse", f"{tag_name}_mmnotex")
            D.set_color((1.0, 1.0, 1.0, 1.0))
            g.ldloc(L["gx1"]); g.ldc_r4(9.0); g.emit("Sub")
            g.ldloc(L["gy1"]); g.ldc_r4(9.0); g.emit("Sub")
            g.ldc_r4(18.0)
            g.ldc_r4(18.0)
            g.newobj(m_rect_ctor, 4)
            g.stloc(L["p_pos"])
            g.ldloc(L["p_pos"])
            g.ldloc(L["p_tex"])
            g.ldloc(L["p_uv"])
            g.call(m_gui_drawtc, 3)
            g.branch("Br", f"{tag_name}_mmnotex_end")
            g.label(f"{tag_name}_mmnotex")
            D.fill(("sub", ex, 4.0), ("sub", ey, 4.0), 8, 8, c_edge)
            g.label(f"{tag_name}_mmnotex_end")
            g.label(f"{tag_name}_mmdone")
        g.ldloc(L["cam"])
'''
s = s.replace(anchor, mm, 1)

# ---- G) version bump ----
s = s.replace('v4.0 · IFIX', 'v4.1 · IFIX')
s = s.replace('"4.0 · IFIX"', '"4.1 · IFIX"')

Path('tools/test_esp16.py').write_text(s, encoding='utf-8')
print('written esp16', len(s))

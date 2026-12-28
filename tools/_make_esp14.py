from pathlib import Path

src = Path('tools/test_esp12.py').read_text(encoding='utf-8')
s = src

# ---- 1) FAB click: vung bam rong, vi tri moi phia tren ben phai ----
old_fab_click = '''    # FAB: x in [sw-44, sw-4], y in [sh/2-26, sh/2+26]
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
'''
new_fab_click = '''    # FAB: x in [sw-56, sw-4], y in [sh/2-146, sh/2-90] (tranh nut game ben phai)
    g.ldloc(L["mx"]); g.ldloc(L["sw"]); g.ldc_i4(56); g.emit("Sub"); g.emit("Clt")
    g.branch("Brtrue", "fab_hit_end")
    g.ldloc(L["mx"]); g.ldloc(L["sw"]); g.ldc_i4(4); g.emit("Sub"); g.emit("Cgt")
    g.branch("Brtrue", "fab_hit_end")
    g.ldloc(L["sh"]); g.ldc_i4(2); g.emit("Div"); g.ldc_i4(146); g.emit("Sub"); g.stloc(L["tmp"])
    g.ldloc(L["my"]); g.ldloc(L["tmp"]); g.emit("Clt")
    g.branch("Brtrue", "fab_hit_end")
    g.ldloc(L["tmp"]); g.ldc_i4(56); g.emit("Add"); g.stloc(L["tmp"])
    g.ldloc(L["my"]); g.ldloc(L["tmp"]); g.emit("Cgt")
    g.branch("Brtrue", "fab_hit_end")
'''
assert old_fab_click in s
s = s.replace(old_fab_click, new_fab_click)

# ---- 2) Nut thu gon header: vung bam rong hon ----
old_min = '''    # nut thu gon header: mx in [mmx+430, mmx+470], my in [22,46]
    g.ldloc(L["my"]); g.ldc_i4(22); g.emit("Clt"); g.branch("Brtrue", "min_hit_end")
    g.ldloc(L["my"]); g.ldc_i4(46); g.emit("Cgt"); g.branch("Brtrue", "min_hit_end")
    g.ldloc(L["mx"]); g.ldloc(L["mmx"]); g.ldc_i4(430); g.emit("Add"); g.emit("Clt")
    g.branch("Brtrue", "min_hit_end")
    g.ldloc(L["mx"]); g.ldloc(L["mmx"]); g.ldc_i4(470); g.emit("Add"); g.emit("Cgt")
    g.branch("Brtrue", "min_hit_end")
'''
new_min = '''    # nut thu gon header (lon hon): mx in [mmx+428, mmx+476], my in [16,50]
    g.ldloc(L["my"]); g.ldc_i4(16); g.emit("Clt"); g.branch("Brtrue", "min_hit_end")
    g.ldloc(L["my"]); g.ldc_i4(50); g.emit("Cgt"); g.branch("Brtrue", "min_hit_end")
    g.ldloc(L["mx"]); g.ldloc(L["mmx"]); g.ldc_i4(428); g.emit("Add"); g.emit("Clt")
    g.branch("Brtrue", "min_hit_end")
    g.ldloc(L["mx"]); g.ldloc(L["mmx"]); g.ldc_i4(476); g.emit("Add"); g.emit("Cgt")
    g.branch("Brtrue", "min_hit_end")
'''
assert old_min in s
s = s.replace(old_min, new_min)

# ---- 3) Ve nut thu gon header to hon + icon X ro rang ----
old_hdr_btn = '''    # nut thu gon header (22x22)
    D.fill(("add", mx_e, 448), 23, 22, 22, (0.0, 0.24, 0.42, 0.90))
    D.frame(("add", mx_e, 448), 23, 22, 22, 1.0, (0.35, 0.88, 1.0, 0.75))
    D.fill(("add", mx_e, 453), 33, 12, 2.4, (1.0, 1.0, 1.0, 0.96))
'''
new_hdr_btn = '''    # nut thu gon header (32x26) - dau X ro rang
    D.fill(("add", mx_e, 436), 18, 36, 30, (0.0, 0.24, 0.42, 0.95))
    D.frame(("add", mx_e, 436), 18, 36, 30, 1.0, (0.35, 0.88, 1.0, 0.85))
    D.label(("add", mx_e, 436), 21, 36, 24, "×", L["st_center"], (1, 1, 1, 0.98))
'''
assert old_hdr_btn in s
s = s.replace(old_hdr_btn, new_hdr_btn)

# ---- 4) FAB moi: vi tri tren ben phai, to hon, icon hamburger / X ----
old_fab_draw = '''    # =====================================================================
    # 4) FAB bat/tat menu (luon hien, mep phai giua man hinh)
    # =====================================================================
    g.ldloc(L["sw"]); g.ldc_i4(40); g.emit("Sub"); g.stloc(L["fx"])
    g.ldloc(L["sh"]); g.ldc_i4(2); g.emit("Div"); g.ldc_i4(22); g.emit("Sub"); g.stloc(L["fy"])
    fx_i = ("i", L["fx"])
    fy_i = ("i", L["fy"])
    D.fill(("sub", fx_i, 3.0), ("sub", fy_i, 3.0), 40, 50, (0.0, 0.72, 1.0, 0.10))
    D.fill(fx_i, fy_i, 34, 44, (0.035, 0.048, 0.075, 0.90))
    D.frame(fx_i, fy_i, 34, 44, 1.5, (0.0, 0.72, 1.0, 0.75))
    D.fill(("add", fx_i, 8.0), ("add", fy_i, 13.0), 18, 2.6, (0.75, 0.96, 1.0, 0.98))
    D.fill(("add", fx_i, 8.0), ("add", fy_i, 20.7), 18, 2.6, (0.75, 0.96, 1.0, 0.98))
    D.fill(("add", fx_i, 8.0), ("add", fy_i, 28.4), 18, 2.6, (0.75, 0.96, 1.0, 0.98))
'''
new_fab_draw = '''    # =====================================================================
    # 4) FAB bat/tat menu (luon hien, tren ben phai, to hon)
    # =====================================================================
    g.ldloc(L["sw"]); g.ldc_i4(52); g.emit("Sub"); g.stloc(L["fx"])
    g.ldloc(L["sh"]); g.ldc_i4(2); g.emit("Div"); g.ldc_i4(142); g.emit("Sub"); g.stloc(L["fy"])
    fx_i = ("i", L["fx"])
    fy_i = ("i", L["fy"])
    D.fill(("sub", fx_i, 3.0), ("sub", fy_i, 3.0), 46, 54, (0.0, 0.72, 1.0, 0.12))
    D.fill(fx_i, fy_i, 40, 48, (0.035, 0.048, 0.075, 0.93))
    D.frame(fx_i, fy_i, 40, 48, 1.5, (0.0, 0.72, 1.0, 0.80))
    g.ldloc(L["omenu"])
    g.branch("Brfalse", "fab_draw_closed")
    # menu dang mo -> ve dau X
    D.label(fx_i, ("add", fy_i, 6.0), 40, 32, "×", L["st_center"], (1.0, 0.95, 0.55, 1.0))
    g.branch("Br", "fab_draw_done")
    g.label("fab_draw_closed")
    D.fill(("add", fx_i, 9.0), ("add", fy_i, 13.0), 22, 3.0, (0.75, 0.96, 1.0, 0.98))
    D.fill(("add", fx_i, 9.0), ("add", fy_i, 22.0), 22, 3.0, (0.75, 0.96, 1.0, 0.98))
    D.fill(("add", fx_i, 9.0), ("add", fy_i, 31.0), 22, 3.0, (0.75, 0.96, 1.0, 0.98))
    g.label("fab_draw_done")
'''
assert old_fab_draw in s
s = s.replace(old_fab_draw, new_fab_draw)

# ---- 5) Version label ----
s = s.replace('v3.9 · IFIX', 'v4.0 · IFIX')
s = s.replace('"3.9 · IFIX"', '"4.0 · IFIX"')

Path('tools/test_esp14.py').write_text(s, encoding='utf-8')
print('written esp14', len(s))

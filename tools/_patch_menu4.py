from pathlib import Path

p = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\tools\test_esp17.py")
t = p.read_text(encoding="utf-8")


def rep(old: str, new: str, count: int = 1) -> None:
    global t
    if old not in t:
        raise SystemExit("NOT FOUND:\n" + old[:400])
    t = t.replace(old, new, count)


# 1) extra locals
rep(
    '        "ic_col", "ic_r", "ic_g", "ic_b", "ic_a", "ic_fx", "ic_fy", "ic_r2",\n    ]',
    '        "ic_col", "ic_r", "ic_g", "ic_b", "ic_a", "ic_fx", "ic_fy", "ic_r2",\n'
    '        "scol", "sidx", "srow", "sel",\n    ]',
)

# 2) tabs hit test: 4 tabs, width 103
rep(
    '''    g.ldloc(L["tmp"])
    g.ldc_i4(24)
    g.emit("Sub")
    g.ldc_i4(137)
    g.emit("Div")
    g.stloc(L["tmp"])
    g.ldloc(L["tmp"])
    g.ldc_i4(2)
    g.emit("Cgt")
    g.branch("Brtrue", "tabs_done")''',
    '''    g.ldloc(L["tmp"])
    g.ldc_i4(24)
    g.emit("Sub")
    g.ldc_i4(103)
    g.emit("Div")
    g.stloc(L["tmp"])
    g.ldloc(L["tmp"])
    g.ldc_i4(3)
    g.emit("Cgt")
    g.branch("Brtrue", "tabs_done")''',
)

# 3) rows click: tab 1 = skin grid, old tab1 (placeholder) -> tab2 skip, old tab2 (settings) -> tab 3
old_rows = '''    g.branch("Br", "rows_done")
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
    g.branch("Brtrue", "t2_not0")'''
new_rows = '''    g.branch("Br", "rows_done")
    g.label("not_tab0")
    # tab 1: Trang phuc Nakroth (2 cot x 4 hang)
    g.ldloc(L["tab"])
    g.ldc_i4(1)
    g.emit("Ceq")
    g.branch("Brfalse", "not_tab1")
    g.ldloc(L["tmp"])
    g.stloc(L["srow"])
    g.ldloc(L["mx"]); g.ldloc(L["mmx"]); g.emit("Sub"); g.ldc_i4(24); g.emit("Sub")
    g.stloc(L["tmp"])
    g.ldc_i4(0); g.stloc(L["scol"])
    g.ldloc(L["tmp"]); g.ldc_i4(203); g.emit("Clt")
    g.branch("Brtrue", "skin_col_ok")
    g.ldc_i4(1); g.stloc(L["scol"])
    g.label("skin_col_ok")
    g.ldloc(L["srow"]); g.ldc_i4(2); g.emit("Mul"); g.ldloc(L["scol"]); g.emit("Add")
    g.stloc(L["sidx"])
    g.ldloc(L["sidx"]); g.ldc_i4(8); g.emit("Clt")
    g.branch("Brfalse", "rows_done")
'''
for k, v in enumerate([12, 15, 13, 9, 3, 7, 16, 18]):
    new_rows += f'''    g.ldloc(L["sidx"]); g.ldc_i4({k}); g.emit("Ceq")
    g.branch("Brfalse", "sk_{k}_next")
    g.ldstr("koi_skin_150"); g.ldc_i4({v}); g.call(set_, 2); g.call(save, 0)
    g.branch("Br", "rows_done")
    g.label("sk_{k}_next")
'''
new_rows += '''    g.branch("Br", "rows_done")
    g.label("not_tab1")
    # tab 2: Quai (placeholder)
    g.ldloc(L["tab"])
    g.ldc_i4(2)
    g.emit("Ceq")
    g.branch("Brfalse", "not_tab2")
    g.branch("Br", "rows_done")
    g.label("not_tab2")
    # tab 3: Cai dat
    g.ldloc(L["tab"])
    g.ldc_i4(3)
    g.emit("Ceq")
    g.branch("Brfalse", "rows_done")
    g.ldloc(L["tmp"])
    g.branch("Brtrue", "t2_not0")'''
rep(old_rows, new_rows)

# 4) tab header drawing
rep(
    '''    tab_names = ["Tướng", "Quái", "Cài đặt"]
    for i, tn in enumerate(tab_names):
        tx = _off(mx_e, 27 + i * 137.333)''',
    '''    tab_names = ["Tướng", "Trang phục", "Quái", "Cài đặt"]
    for i, tn in enumerate(tab_names):
        tx = _off(mx_e, 27 + i * 103.0)''',
)
rep(
    '''        rr_fill(tx, 239, 135.333, 30, 8, (1.0, 1.0, 1.0, 0.10))
        D.label(tx, 239, 135.333, 30, tn, L["st_tab"], (0.96, 0.96, 0.96, 1.0))
        g.branch("Br", f"tab{i}_done")
        g.label(f"tab{i}_off")
        D.label(tx, 239, 135.333, 30, tn, L["st_tabn"], (0.55, 0.56, 0.58, 1.0))''',
    '''        rr_fill(tx, 239, 100.0, 30, 8, (1.0, 1.0, 1.0, 0.10))
        D.label(tx, 239, 100.0, 30, tn, L["st_tab"], (0.96, 0.96, 0.96, 1.0))
        g.branch("Br", f"tab{i}_done")
        g.label(f"tab{i}_off")
        D.label(tx, 239, 100.0, 30, tn, L["st_tabn"], (0.55, 0.56, 0.58, 1.0))''',
)

# 5) content rendering: tab0 ESP, tab1 skins, tab2 placeholder, tab3 settings
old_content = '''    g.label("content_not0")
    g.ldloc(L["tab"])
    g.ldc_i4(1)
    g.emit("Ceq")
    g.branch("Brfalse", "content_not1")
    D.label(_off(mx_e, 24), 376, 412, 24, "Quái & lính", L["st_qtitle"], (0.957, 0.961, 0.969, 1.0))
    D.label(_off(mx_e, 24), 402, 412, 20, "ESP quái rừng và lính đang được hoàn thiện.", L["st_center"], (0.525, 0.529, 0.553, 1.0))
    rr_fill(_off(mx_e, 174), 440, 112, 26, 10, (1.0, 1.0, 1.0, 0.045))
    D.frame(_off(mx_e, 174.5), 440.5, 111, 25, 1.0, (1.0, 1.0, 1.0, 0.14))
    D.label(_off(mx_e, 174), 440, 112, 26, "SẮP RA MẮT", L["st_micro"], (0.79, 0.79, 0.82, 1.0))
    g.branch("Br", "content_done")

    g.label("content_not1")'''
new_content = '''    g.label("content_not0")
    g.ldloc(L["tab"])
    g.ldc_i4(1)
    g.emit("Ceq")
    g.branch("Brfalse", "content_not1")
    # ---- Trang phuc Nakroth: 2 cot x 4 hang ----
    rr_fill(_off(mx_e, 24), 286, 412, 240, 10, (1.0, 1.0, 1.0, 0.028))
    D.frame(_off(mx_e, 24.5), 286.5, 411, 239, 1.0, (1.0, 1.0, 1.0, 0.06))
    D.label(_off(mx_e, 36), 293, 388, 22, "Trang phục Nakroth", L["st_qtitle"], (0.957, 0.961, 0.969, 1.0))
    g.ldstr("koi_skin_150"); g.ldc_i4(12); g.call(get, 2); g.stloc(L["sel"])
    SKIN_CARDS = [(12, "Killua"), (15, "Bạch Diện chiến thương"),
                  (13, "Quỷ thương Liệp đế"), (9, "Thứ nguyên vệ thần"),
                  (3, "Bboy công nghệ"), (7, "Lôi quang sứ"),
                  (16, "Levi"), (18, "Thiên Lãng Thủy Thần")]
    for k, (v, nm) in enumerate(SKIN_CARDS):
        cx = _off(mx_e, 36 + (k % 2) * 200)
        cy = 320 + (k // 2) * 51
        g.ldloc(L["sel"]); g.ldc_i4(v); g.emit("Ceq")
        g.branch("Brfalse", f"card{k}_norm")
        rr_fill(cx, cy, 192, 46, 10, (1.0, 1.0, 1.0, 0.105))
        D.frame(cx + 0.5, cy + 0.5, 191, 45, 1.0, (0.86, 0.90, 0.96, 0.34))
        D.label(_off(cx, 12), cy + 4, 168, 22, nm, L["st_bold"], (0.97, 0.98, 0.99, 1.0))
        D.label(_off(cx, 12), cy + 24, 168, 18, "ĐANG DÙNG", L["st_small"], (0.60, 0.86, 0.96, 1.0))
        g.branch("Br", f"card{k}_done")
        g.label(f"card{k}_norm")
        rr_fill(cx, cy, 192, 46, 10, (1.0, 1.0, 1.0, 0.045))
        D.frame(cx + 0.5, cy + 0.5, 191, 45, 1.0, (1.0, 1.0, 1.0, 0.075))
        D.label(_off(cx, 12), cy + 4, 168, 22, nm, L["st_lbl"], (0.83, 0.84, 0.87, 1.0))
        D.label(_off(cx, 12), cy + 24, 168, 18, "Chạm để chọn", L["st_small"], (0.52, 0.53, 0.56, 1.0))
        g.label(f"card{k}_done")
    g.branch("Br", "content_done")

    g.label("content_not1")
    g.ldloc(L["tab"])
    g.ldc_i4(2)
    g.emit("Ceq")
    g.branch("Brfalse", "content_not2")
    D.label(_off(mx_e, 24), 376, 412, 24, "Quái & lính", L["st_qtitle"], (0.957, 0.961, 0.969, 1.0))
    D.label(_off(mx_e, 24), 402, 412, 20, "ESP quái rừng và lính đang được hoàn thiện.", L["st_center"], (0.525, 0.529, 0.553, 1.0))
    rr_fill(_off(mx_e, 174), 440, 112, 26, 10, (1.0, 1.0, 1.0, 0.045))
    D.frame(_off(mx_e, 174.5), 440.5, 111, 25, 1.0, (1.0, 1.0, 1.0, 0.14))
    D.label(_off(mx_e, 174), 440, 112, 26, "SẮP RA MẮT", L["st_micro"], (0.79, 0.79, 0.82, 1.0))
    g.branch("Br", "content_done")

    g.label("content_not2")'''
rep(old_content, new_content)

p.write_text(t, encoding="utf-8")
print("patched, lines", len(t.splitlines()))

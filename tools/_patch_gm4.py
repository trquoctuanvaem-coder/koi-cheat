from pathlib import Path
p = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\tools\test_esp17.py")
t = p.read_text(encoding="utf-8")

def rep(old, new):
    global t
    if old not in t:
        raise SystemExit("NOT FOUND:\n" + old[:300])
    t = t.replace(old, new, 1)

def dbg(n):
    return f'    g.ldstr("koi_dbg"); g.ldc_i4({n}); g.call(set_, 2); g.call(save, 0)\n'

for k, v in enumerate([12, 15, 13, 9, 3, 7, 16, 18]):
    old = (
        f'    g.ldc_i4(0); g.stloc(L["rid"])\n'
        f'    g.call(m_get_hl, 0); g.stloc(L["hl"])\n'
        f'    g.ldloc(L["hl"]); g.branch("Brfalse", "sk_{k}_nochg")\n'
        f'    g.ldloc(L["hl"]); g.call(m_hostid, 1); g.stloc(L["rid"])\n'
        f'    g.ldloc(L["rid"]); g.branch("Brfalse", "sk_{k}_nochg")\n'
        f'    g.ldloc(L["hl"]); g.call(m_hl_gethost, 1); g.stloc(L["hl"])\n'
        f'    g.ldloc(L["hl"]); g.branch("Brfalse", "sk_{k}_nochg")\n'
        f'    g.ldloc(L["hl"]); g.call(m_lhp_bl, 1); g.stloc(L["hl"])\n'
        f'    g.ldloc(L["hl"]); g.branch("Brfalse", "sk_{k}_nochg")\n'
        f'    g.ldloc(L["hl"]); g.call(m_bl_gam, 1); g.stloc(L["hl"])\n'
        f'    g.ldloc(L["hl"]); g.branch("Brfalse", "sk_{k}_nochg")\n'
        f'    g.ldloc(L["hl"])\n'
        f'    g.ldloc(L["rid"]); g.ldc_i4(150); g.ldc_i4({v}); g.ldc_i4(0); g.ldc_i4(1)\n'
        f'    g.call(m_gmchange, 6)\n'
        f'    g.label("sk_{k}_nochg")\n'
    )
    new = (
        f'    g.ldc_i4(0); g.stloc(L["rid"])\n'
        f'    g.call(m_get_hl, 0); g.stloc(L["hl"])\n'
        + dbg(1) +
        f'    g.ldloc(L["hl"]); g.branch("Brfalse", "sk_{k}_nochg")\n'
        f'    g.ldloc(L["hl"]); g.call(m_hostid, 1); g.stloc(L["rid"])\n'
        + dbg(2) +
        f'    g.ldloc(L["rid"]); g.branch("Brfalse", "sk_{k}_nochg")\n'
        f'    g.ldloc(L["hl"]); g.call(m_hl_gethost, 1); g.stloc(L["hl"])\n'
        + dbg(3) +
        f'    g.ldloc(L["hl"]); g.branch("Brfalse", "sk_{k}_nochg")\n'
        f'    g.ldloc(L["hl"]); g.call(m_lhp_bl, 1); g.stloc(L["hl"])\n'
        + dbg(4) +
        f'    g.ldloc(L["hl"]); g.branch("Brfalse", "sk_{k}_nochg")\n'
        f'    g.ldloc(L["hl"]); g.call(m_bl_gam, 1); g.stloc(L["hl"])\n'
        + dbg(5) +
        f'    g.ldloc(L["hl"]); g.branch("Brfalse", "sk_{k}_nochg")\n'
        f'    g.ldloc(L["hl"])\n'
        f'    g.ldloc(L["rid"]); g.ldc_i4(150); g.ldc_i4({v}); g.ldc_i4(0); g.ldc_i4(1)\n'
        f'    g.call(m_gmchange, 6)\n'
        + dbg(6) +
        f'    g.label("sk_{k}_nochg")\n'
    )
    rep(old, new)
p.write_text(t, encoding="utf-8")
print("ok")

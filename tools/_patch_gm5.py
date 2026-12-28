from pathlib import Path
p = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\tools\test_esp17.py")
t = p.read_text(encoding="utf-8")

def rep(old, new):
    global t
    if old not in t:
        raise SystemExit("NOT FOUND:\n" + old[:300])
    t = t.replace(old, new, 1)

rep(
    'LBLOGIC = "NucleusDrive.Logic.LBattleLogic, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"',
    'LBLOGIC = "NucleusDrive.Logic.LBattleLogic, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"\n'
    'LFEP = "NucleusDrive.Proxy.LFrameworkEditorProxy, Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"',
)
rep(
    '    t_bl = kh.ensure_type(b, LBLOGIC)\n',
    '    t_bl = kh.ensure_type(b, LBLOGIC)\n'
    '    t_lfep = kh.ensure_type(b, LFEP)\n',
)
rep(
    '    m_hl_gethost = add_em(b, t_vhost, "get_hostPlayer", [])\n'
    '    m_lhp_bl = add_em(b, t_lhp, "get_battleLogic", [])\n'
    '    m_bl_gam = add_em(b, t_bl, "get_gameActorMgr", [])\n',
    '    m_fep_bl = add_em(b, t_lfep, "get_ActiveBattleLogic", [])\n'
    '    m_bl_gam = add_em(b, t_bl, "get_gameActorMgr", [])\n',
)
rep(
    '        "scol", "sidx", "srow", "sel", "rid", "hl",\n    ]',
    '        "scol", "sidx", "srow", "sel", "rid", "hl",\n    ]',
)
rep(
    '    g.ldloc(L["hl"]); g.call(m_hl_gethost, 1); g.stloc(L["hl"])\n',
    '    g.call(m_fep_bl, 0); g.stloc(L["hl"])\n',
    )
# replace remaining 7 occurrences of old chain (hl_gethost / lhp_bl)
old_chain = (
    '    g.ldloc(L["hl"]); g.call(m_hl_gethost, 1); g.stloc(L["hl"])\n'
    '    g.ldloc(L["hl"]); g.branch("Brfalse", "sk_{k}_nochg")\n'
    '    g.ldloc(L["hl"]); g.call(m_lhp_bl, 1); g.stloc(L["hl"])\n'
)
for k in range(8):
    old = old_chain.replace("{k}", str(k))
    new = '    g.call(m_fep_bl, 0); g.stloc(L["hl"])\n'
    if old in t:
        t = t.replace(old, new, 1)
        continue
    # previous single replace may have handled k=0's first line only; handle partial
    old2 = (
        '    g.call(m_fep_bl, 0); g.stloc(L["hl"])\n'
        '    g.ldloc(L["hl"]); g.branch("Brfalse", "sk_{k}_nochg")\n'
        '    g.ldloc(L["hl"]); g.call(m_lhp_bl, 1); g.stloc(L["hl"])\n'
    ).replace("{k}", str(k))
    if old2 in t:
        t = t.replace(old2, '    g.call(m_fep_bl, 0); g.stloc(L["hl"])\n', 1)
    else:
        raise SystemExit("chain not found for k=%d" % k)

p.write_text(t, encoding="utf-8")
print("ok")

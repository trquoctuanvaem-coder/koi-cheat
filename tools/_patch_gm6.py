from pathlib import Path
p = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\tools\test_esp17.py")
t = p.read_text(encoding="utf-8")

def rep(old, new, count=1):
    global t
    assert old in t, ("NOT FOUND:\n" + old[:300])
    t = t.replace(old, new, count)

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
    '    g.ldloc(L["hl"]); g.call(m_hl_gethost, 1); g.stloc(L["hl"])\n',
    '    g.call(m_fep_bl, 0); g.stloc(L["hl"])\n',
    t.count('    g.ldloc(L["hl"]); g.call(m_hl_gethost, 1); g.stloc(L["hl"])\n'),
)
rep(
    '    g.ldloc(L["hl"]); g.call(m_lhp_bl, 1); g.stloc(L["hl"])\n',
    '',
    t.count('    g.ldloc(L["hl"]); g.call(m_lhp_bl, 1); g.stloc(L["hl"])\n'),
)
assert 'm_hl_gethost' not in t and 'm_lhp_bl' not in t
p.write_text(t, encoding="utf-8")
print("ok")

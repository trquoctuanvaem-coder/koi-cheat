from pathlib import Path
p = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\tools\test_esp17.py")
t = p.read_text(encoding="utf-8")

def rep(old, new):
    global t
    if old not in t:
        raise SystemExit("NOT FOUND:\n" + old[:300])
    t = t.replace(old, new, 1)

rep(
    'LGAM = "NucleusDrive.Logic.LGameActorMgr, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"',
    'LGAM = "NucleusDrive.Logic.LGameActorMgr, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"\n'
    'LHPLAYER = "LHostPlayer, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"\n'
    'LBLOGIC = "NucleusDrive.Logic.LBattleLogic, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"',
)
rep(
    '    t_lgam = kh.ensure_type(b, LGAM)\n',
    '    t_lgam = kh.ensure_type(b, LGAM)\n'
    '    t_lhp = kh.ensure_type(b, LHPLAYER)\n'
    '    t_bl = kh.ensure_type(b, LBLOGIC)\n',
)
rep(
    '    m_get_hl = add_em(b, t_kf, "get_hostLogic", [])\n'
    '    m_hostid = add_em(b, t_vhost, "get_HostPlayerId", [])\n'
    '    m_gmchange = add_em(b, t_lgam, "GMChangeHero", [t_uint, t_uint, t_uint, t_uint, t_bool])\n',
    '    m_get_hl = add_em(b, t_kf, "get_hostLogic", [])\n'
    '    m_hostid = add_em(b, t_vhost, "get_HostPlayerId", [])\n'
    '    m_hl_gethost = add_em(b, t_vhost, "get_hostPlayer", [])\n'
    '    m_lhp_bl = add_em(b, t_lhp, "get_battleLogic", [])\n'
    '    m_bl_gam = add_em(b, t_bl, "get_gameActorMgr", [])\n'
    '    m_gmchange = add_em(b, t_lgam, "GMChangeHero", [t_uint, t_uint, t_uint, t_uint, t_bool])\n',
)

for k, v in enumerate([12, 15, 13, 9, 3, 7, 16, 18]):
    old = (
        f'    g.ldc_i4(0); g.stloc(L["rid"])\n'
        f'    g.call(m_get_hl, 0); g.stloc(L["hl"])\n'
        f'    g.ldloc(L["hl"]); g.branch("Brfalse", "sk_{k}_nochg")\n'
        f'    g.ldloc(L["hl"]); g.call(m_hostid, 1); g.stloc(L["rid"])\n'
        f'    g.ldloc(L["rid"]); g.branch("Brfalse", "sk_{k}_nochg")\n'
        f'    g.ldloc(L["rid"]); g.ldc_i4(150); g.ldc_i4({v}); g.ldc_i4(0); g.ldc_i4(1)\n'
        f'    g.call(m_gmchange, 5)\n'
        f'    g.label("sk_{k}_nochg")\n'
    )
    new = (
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
    rep(old, new)

p.write_text(t, encoding="utf-8")
print("ok")

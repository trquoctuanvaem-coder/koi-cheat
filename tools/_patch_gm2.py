from pathlib import Path
p = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\tools\test_esp17.py")
t = p.read_text(encoding="utf-8")

def rep(old, new):
    global t
    if old not in t:
        raise SystemExit("NOT FOUND:\n" + old[:300])
    t = t.replace(old, new, 1)

rep(
    '    m_hostid = add_em(b, t_vhost, "get_HostPlayerId", [])\n',
    '    m_get_hl = add_em(b, t_kf, "get_hostLogic", [])\n'
    '    m_hostid = add_em(b, t_vhost, "get_HostPlayerId", [])\n',
)
rep(
    '        "scol", "sidx", "srow", "sel", "rid",\n    ]',
    '        "scol", "sidx", "srow", "sel", "rid", "hl",\n    ]',
)
for k, v in enumerate([12, 15, 13, 9, 3, 7, 16, 18]):
    old = (
        f'    g.call(m_hostid, 0); g.stloc(L["rid"])\n'
        f'    g.ldloc(L["rid"]); g.branch("Brfalse", "sk_{k}_nochg")\n'
    )
    new = (
        f'    g.ldc_i4(0); g.stloc(L["rid"])\n'
        f'    g.call(m_get_hl, 0); g.stloc(L["hl"])\n'
        f'    g.ldloc(L["hl"]); g.branch("Brfalse", "sk_{k}_nochg")\n'
        f'    g.ldloc(L["hl"]); g.call(m_hostid, 1); g.stloc(L["rid"])\n'
        f'    g.ldloc(L["rid"]); g.branch("Brfalse", "sk_{k}_nochg")\n'
    )
    rep(old, new)
p.write_text(t, encoding="utf-8")
print("patched")

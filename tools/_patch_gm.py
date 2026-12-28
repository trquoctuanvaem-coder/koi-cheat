from pathlib import Path

p = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\tools\test_esp17.py")
t = p.read_text(encoding="utf-8")


def rep(old: str, new: str) -> None:
    global t
    if old not in t:
        raise SystemExit("NOT FOUND:\n" + old[:300])
    t = t.replace(old, new, 1)


rep(
    'GRAPHICS = "UnityEngine.Graphics, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"',
    'GRAPHICS = "UnityEngine.Graphics, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"\n'
    'UINT64 = "System.UInt64, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"\n'
    'VHOST = "Kyrios.VHostLogic, Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"\n'
    'LGAM = "NucleusDrive.Logic.LGameActorMgr, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"',
)

rep(
    "    t_texfmt = kh.ensure_type(b, TEXFMT)\n",
    "    t_texfmt = kh.ensure_type(b, TEXFMT)\n"
    "    t_u64 = kh.ensure_type(b, UINT64)\n"
    "    t_vhost = kh.ensure_type(b, VHOST)\n"
    "    t_lgam = kh.ensure_type(b, LGAM)\n",
)

rep(
    "    m_tex2d_apply = add_em(b, t_tex2d, \"Apply\", [])\n",
    "    m_tex2d_apply = add_em(b, t_tex2d, \"Apply\", [])\n"
    "    m_hostid = add_em(b, t_vhost, \"get_HostPlayerId\", [])\n"
    "    m_gmchange = add_em(b, t_lgam, \"GMChangeHero\", [t_u64, t_int, t_int, t_int, t_bool])\n",
)

rep(
    '        "scol", "sidx", "srow", "sel",\n    ]',
    '        "scol", "sidx", "srow", "sel", "rid",\n    ]',
)

# per-skin click action: pref + native GMChangeHero
for k, v in enumerate([12, 15, 13, 9, 3, 7, 16, 18]):
    old = (
        f'    g.ldstr("koi_skin_150"); g.ldc_i4({v}); g.call(set_, 2); g.call(save, 0)\n'
        f'    g.branch("Br", "rows_done")\n'
        f'    g.label("sk_{k}_next")'
    )
    new = (
        f'    g.ldstr("koi_skin_150"); g.ldc_i4({v}); g.call(set_, 2); g.call(save, 0)\n'
        f'    g.call(m_hostid, 0); g.stloc(L["rid"])\n'
        f'    g.ldloc(L["rid"]); g.branch("Brfalse", "sk_{k}_nochg")\n'
        f'    g.ldloc(L["rid"]); g.ldc_i4(150); g.ldc_i4({v}); g.ldc_i4(0); g.ldc_i4(1)\n'
        f'    g.call(m_gmchange, 5)\n'
        f'    g.label("sk_{k}_nochg")\n'
        f'    g.branch("Br", "rows_done")\n'
        f'    g.label("sk_{k}_next")'
    )
    rep(old, new)

p.write_text(t, encoding="utf-8")
print("ok")

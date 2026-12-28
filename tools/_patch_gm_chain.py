import re
from pathlib import Path

p = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\tools\test_esp17.py")
t = p.read_text(encoding="utf-8")

# 1) constants + externs
if "GAMEPLAYERCENTER" not in t:
    old = 'LFEP = "NucleusDrive.Proxy.LFrameworkEditorProxy, Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"\n'
    assert old in t
    t = t.replace(old, old +
        'GAMEPLAYERCENTER = "NucleusDrive.Logic.GameKernal.GamePlayerCenter, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"\n'
        'LPLAYER = "NucleusDrive.Logic.GameKernal.LPlayer, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"\n', 1)

old = '    m_gmchange = add_em(b, t_lgam, "GMChangeHero", [t_uint, t_uint, t_uint, t_uint, t_bool])\n'
assert old in t
if "m_kf_pc = add_em" not in t:
    t = t.replace(old, old +
        '    t_gpc = kh.ensure_type(b, GAMEPLAYERCENTER)\n'
        '    t_lplayer = kh.ensure_type(b, LPLAYER)\n'
        '    m_kf_pc = add_em(b, t_kf, "get_playerCenter", [])\n'
        '    m_pc_getplayer = add_em(b, t_gpc, "GetPlayer", [t_uint])\n'
        '    m_pl_bl = add_em(b, t_lplayer, "get_battleLogic", [])\n', 1)

# 2) replace chain blocks
pat = re.compile(
    r'    g\.ldc_i4\(0\); g\.stloc\(L\["rid"\]\)\n'
    r'    g\.call\(m_get_hl, 0\); g\.stloc\(L\["hl"\]\)\n'
    r'    g\.ldstr\("koi_dbg"\); g\.ldc_i4\(1\); g\.call\(set_, 2\); g\.call\(save, 0\)\n'
    r'    g\.ldloc\(L\["hl"\]\); g\.branch\("Brfalse", "sk_(\d+)_nochg"\)\n'
    r'    g\.ldloc\(L\["hl"\]\); g\.call\(m_hostid, 1\); g\.stloc\(L\["rid"\]\)\n'
    r'    g\.ldstr\("koi_dbg"\); g\.ldc_i4\(2\); g\.call\(set_, 2\); g\.call\(save, 0\)\n'
    r'    g\.ldloc\(L\["rid"\]\); g\.branch\("Brfalse", "sk_\1_nochg"\)\n'
    r'    g\.call\(m_fep_bl, 0\); g\.stloc\(L\["hl"\]\)\n'
    r'    g\.ldstr\("koi_dbg"\); g\.ldc_i4\(3\); g\.call\(set_, 2\); g\.call\(save, 0\)\n'
    r'    g\.ldloc\(L\["hl"\]\); g\.branch\("Brfalse", "sk_\1_nochg"\)\n'
    r'    g\.ldstr\("koi_dbg"\); g\.ldc_i4\(4\); g\.call\(set_, 2\); g\.call\(save, 0\)\n'
    r'    g\.ldloc\(L\["hl"\]\); g\.branch\("Brfalse", "sk_\1_nochg"\)\n'
    r'    g\.ldloc\(L\["hl"\]\); g\.call\(m_bl_gam, 1\); g\.stloc\(L\["hl"\]\)\n'
    r'    g\.ldstr\("koi_dbg"\); g\.ldc_i4\(5\); g\.call\(set_, 2\); g\.call\(save, 0\)\n'
    r'    g\.ldloc\(L\["hl"\]\); g\.branch\("Brfalse", "sk_\1_nochg"\)\n'
    r'    g\.ldloc\(L\["hl"\]\)\n'
    r'    g\.ldloc\(L\["rid"\]\); g\.ldc_i4\(150\); g\.ldc_i4\((\d+)\); g\.ldc_i4\(0\); g\.ldc_i4\(1\)\n'
    r'    g\.call\(m_gmchange, 6\)\n'
    r'    g\.ldstr\("koi_dbg"\); g\.ldc_i4\(6\); g\.call\(set_, 2\); g\.call\(save, 0\)\n'
    r'    g\.label\("sk_\1_nochg"\)\n'
)
assert "sk_0_nochg" not in t.split("def build_standalone")[0] or True

def repl(m):
    n, v = m.group(1), m.group(2)
    lab = f"sk_{n}_nochg"
    lines = [
        '    g.ldc_i4(0); g.stloc(L["rid"])',
        '    g.call(m_get_hl, 0); g.stloc(L["hl"])',
        '    g.ldstr("koi_dbg"); g.ldc_i4(1); g.call(set_, 2); g.call(save, 0)',
        f'    g.ldloc(L["hl"]); g.branch("Brfalse", "{lab}")',
        '    g.ldloc(L["hl"]); g.call(m_hostid, 1); g.stloc(L["rid"])',
        '    g.ldstr("koi_dbg"); g.ldc_i4(2); g.call(set_, 2); g.call(save, 0)',
        f'    g.ldloc(L["rid"]); g.branch("Brfalse", "{lab}")',
        '    g.call(m_kf_pc, 0); g.stloc(L["hl"])',
        '    g.ldstr("koi_dbg"); g.ldc_i4(3); g.call(set_, 2); g.call(save, 0)',
        f'    g.ldloc(L["hl"]); g.branch("Brfalse", "{lab}")',
        '    g.ldloc(L["hl"]); g.ldloc(L["rid"]); g.call(m_pc_getplayer, 2); g.stloc(L["hl"])',
        '    g.ldstr("koi_dbg"); g.ldc_i4(4); g.call(set_, 2); g.call(save, 0)',
        f'    g.ldloc(L["hl"]); g.branch("Brfalse", "{lab}")',
        '    g.ldloc(L["hl"]); g.call(m_pl_bl, 1); g.stloc(L["hl"])',
        '    g.ldstr("koi_dbg"); g.ldc_i4(5); g.call(set_, 2); g.call(save, 0)',
        f'    g.ldloc(L["hl"]); g.branch("Brfalse", "{lab}")',
        '    g.ldloc(L["hl"]); g.call(m_bl_gam, 1); g.stloc(L["hl"])',
        '    g.ldstr("koi_dbg"); g.ldc_i4(6); g.call(set_, 2); g.call(save, 0)',
        f'    g.ldloc(L["hl"]); g.branch("Brfalse", "{lab}")',
        '    g.ldloc(L["hl"])',
        f'    g.ldloc(L["rid"]); g.ldc_i4(150); g.ldc_i4({v}); g.ldc_i4(0); g.ldc_i4(0)',
        '    g.call(m_gmchange, 6)',
        '    g.ldstr("koi_dbg"); g.ldc_i4(7); g.call(set_, 2); g.call(save, 0)',
        f'    g.label("{lab}")',
    ]
    return "\n".join(lines) + "\n"

t2, n = pat.subn(repl, t)
print("replaced", n)
assert n == 8, n
p.write_text(t2, encoding="utf-8")

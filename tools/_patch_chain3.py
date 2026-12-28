import re
from pathlib import Path

p = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\tools\test_esp17.py")
t = p.read_text(encoding="utf-8")

old = '    m_lf_mainbl = add_em(b, t_lframework, "get_mainBattleLogic", [])\n'
assert old in t
if "m_pc_bl" not in t:
    t = t.replace(old, old +
        '    m_pc_bl = add_em(b, t_gpc, "get_battleLogic", [])\n'
        '    m_bl_hostid = add_em(b, t_bl, "get_HostPlayerId", [])\n', 1)

pat = re.compile(
    r'    g\.call\(m_get_hl, 0\); g\.stloc\(L\["hl"\]\)\n'
    r'.*?'
    r'(?=    g\.ldloc\(L\["hl"\]\)\n    g\.ldloc\(L\["rid"\]\); g\.ldc_i4\(150\);)',
    re.S,
)

def repl(m):
    txt = m.group(0)
    n = re.search(r'"sk_(\d+)_nochg"', txt)
    assert n, txt[:200]
    k = n.group(1)
    return "\n".join([
        '    g.call(m_kf_pc, 0); g.stloc(L["hl"])',
        '    g.ldstr("koi_dbg"); g.ldc_i4(3); g.call(set_, 2); g.call(save, 0)',
        f'    g.ldloc(L["hl"]); g.branch("Brfalse", "sk_{k}_nochg")',
        '    g.ldloc(L["hl"]); g.call(m_pc_bl, 1); g.stloc(L["hl"])',
        '    g.ldstr("koi_dbg"); g.ldc_i4(5); g.call(set_, 2); g.call(save, 0)',
        f'    g.ldloc(L["hl"]); g.branch("Brfalse", "sk_{k}_nochg")',
        '    g.ldloc(L["hl"]); g.call(m_bl_hostid, 1); g.stloc(L["rid"])',
        '    g.ldstr("koi_dbg"); g.ldc_i4(6); g.call(set_, 2); g.call(save, 0)',
        '    g.ldloc(L["hl"]); g.call(m_bl_gam, 1); g.stloc(L["hl"])',
        '    g.ldstr("koi_dbg"); g.ldc_i4(7); g.call(set_, 2); g.call(save, 0)',
        f'    g.ldloc(L["hl"]); g.branch("Brfalse", "sk_{k}_nochg")',
        '',
    ]) + ""

t2, n = pat.subn(repl, t)
print("replaced", n)
assert n == 8, n
p.write_text(t2, encoding="utf-8")

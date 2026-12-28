import re
from pathlib import Path

p = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\tools\test_esp17.py")
t = p.read_text(encoding="utf-8")

anchor = '    m_bl_hostid = add_em(b, t_bl, "get_HostPlayerId", [])\n'
assert anchor in t
if "m_pc_num" not in t:
    t = t.replace(anchor, anchor +
        '    m_pc_num = add_em(b, t_gpc, "GetPlayerNum", [])\n'
        '    m_pc_first = add_em(b, t_gpc, "GetFirstPlayer", [])\n'
        '    m_pc_byidx = add_em(b, t_gpc, "GetPlayerByIndex", [t_int])\n', 1)

pat = re.compile(
    r'    g\.call\(m_kf_pc, 0\); g\.stloc\(L\["hl"\]\)\n'
    r'.*?'
    r'    g\.label\("sk_(\d+)_nochg"\)\n',
    re.S,
)

def dbg(n, line='koi_dbg'):
    return f'    g.ldstr("{line}"); g.ldc_i4({n}); g.call(set_, 2); g.call(save, 0)\n'

def repl(m):
    k = m.group(1)
    lab = f"sk_{k}_nochg"
    out = []
    out.append('    g.call(m_kf_pc, 0); g.stloc(L["hl"])\n')
    out.append(dbg(3))
    out.append(f'    g.ldloc(L["hl"]); g.branch("Brfalse", "{lab}")\n')
    out.append('    g.ldloc(L["hl"]); g.call(m_pc_num, 1); g.stloc(L["rid"])\n')
    out.append('    g.ldstr("koi_dbg_num"); g.ldloc(L["rid"]); g.call(set_, 2); g.call(save, 0)\n')
    out.append(dbg(4))
    out.append('    g.ldloc(L["hl"]); g.call(m_pc_first, 1); g.stloc(L["hl"])\n')
    out.append(f'    g.ldloc(L["hl"]); g.branch("Brtrue", "sk_{k}_gotfirst")\n')
    out.append('    g.call(m_kf_pc, 0); g.stloc(L["hl"])\n')
    out.append('    g.ldloc(L["hl"]); g.ldc_i4(0); g.call(m_pc_byidx, 2); g.stloc(L["hl"])\n')
    out.append(f'    g.label("sk_{k}_gotfirst")\n')
    out.append(f'    g.ldloc(L["hl"]); g.branch("Brfalse", "{lab}")\n')
    out.append(dbg(5))
    out.append('    g.ldloc(L["hl"]); g.call(m_pl_bl, 1); g.stloc(L["hl"])\n')
    out.append(f'    g.ldloc(L["hl"]); g.branch("Brfalse", "{lab}")\n')
    out.append(dbg(6))
    out.append('    g.ldloc(L["hl"]); g.call(m_bl_hostid, 1); g.stloc(L["rid"])\n')
    out.append('    g.ldloc(L["hl"]); g.call(m_bl_gam, 1); g.stloc(L["hl"])\n')
    out.append(f'    g.ldloc(L["hl"]); g.branch("Brfalse", "{lab}")\n')
    out.append(dbg(7))
    out.append('    g.ldloc(L["hl"])\n')
    out.append('    g.ldloc(L["rid"]); g.ldc_i4(150); g.ldc_i4(12); g.ldc_i4(0); g.ldc_i4(0)\n')
    out.append('    g.call(m_gmchange, 6)\n')
    out.append(dbg(8))
    out.append(f'    g.label("{lab}")\n')
    return "".join(out)

t2, n = pat.subn(repl, t)
print("replaced", n)
assert n == 8, n
p.write_text(t2, encoding="utf-8")

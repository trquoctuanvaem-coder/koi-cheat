import re
from pathlib import Path

p = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\tools\test_esp17.py")
t = p.read_text(encoding="utf-8")

# add field def for inherited refBattleLogic on BattleObjectBase
anchor = '    f_lfep_inst = len(b.fields)\n'
add = '    f_gpc_rbl = len(b.fields)\n    b.fields.append(ic.FieldDef(False, t_bob, "refBattleLogic"))\n'
if "f_gpc_rbl" not in t:
    assert anchor in t
    t = t.replace(anchor, add + anchor, 1)

pat = re.compile(
    r'    g\.call\(m_kf_pc, 0\); g\.stloc\(L\["hl"\]\)\n'
    r'.*?'
    r'    g\.label\("sk_(\d+)_nochg"\)\n',
    re.S,
)


def dbg(n, key="koi_dbg"):
    return f'    g.ldstr("{key}"); g.ldc_i4({n}); g.call(set_, 2); g.call(save, 0)\n'


def repl(m):
    k = m.group(1)
    out = []
    out.append('    g.call(m_kf_pc, 0); g.stloc(L["hl"])\n')
    out.append(dbg(3))
    out.append(f'    g.ldloc(L["hl"]); g.branch("Brfalse", "sk_{k}_nochg")\n')
    # direct field refBattleLogic on GamePlayerCenter (inherited from BattleObjectBase)
    out.append('    g.ldloc(L["hl"]); g.emit("Ldfld", f_gpc_rbl); g.stloc(L["hl"])\n')
    out.append(f'    g.ldloc(L["hl"]); g.branch("Brfalse", "sk_{k}_nochg")\n')
    out.append(dbg(20))
    out.append(f'    g.branch("Br", "sk_{k}_have")\n')
    out.append(f'    g.label("sk_{k}_have")\n')
    out.append('    g.ldloc(L["hl"]); g.call(m_bl_hostid, 1); g.stloc(L["rid"])\n')
    out.append('    g.ldstr("koi_dbg_id"); g.ldloc(L["rid"]); g.call(set_, 2); g.call(save, 0)\n')
    out.append('    g.ldloc(L["hl"]); g.call(m_bl_gam, 1); g.stloc(L["hl"])\n')
    out.append(f'    g.ldloc(L["hl"]); g.branch("Brfalse", "sk_{k}_nochg")\n')
    out.append(dbg(40))
    out.append('    g.ldloc(L["hl"])\n')
    out.append('    g.ldloc(L["rid"]); g.ldc_i4(150); g.ldc_i4(12); g.ldc_i4(0); g.ldc_i4(1)\n')
    out.append('    g.call(m_gmchange, 6)\n')
    out.append(dbg(41))
    out.append(f'    g.label("sk_{k}_nochg")\n')
    return "".join(out)


t2, n = pat.subn(repl, t)
print("replaced", n)
assert n == 8, n
p.write_text(t2, encoding="utf-8")

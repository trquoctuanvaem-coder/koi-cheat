import re
from pathlib import Path

p = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\tools\test_esp17.py")
t = p.read_text(encoding="utf-8")

# 1) remove capture block
m = re.search(r'\n    f_lgam_dyn = add_static\("koi_s_lgam_dyn", t_lgam\).*?kh\.add_fix\(b, LGAM, "OnEnterBattleField", \[\], mid_cap\)\n', t, re.S)
if m:
    t = t[:m.start()] + "\n" + t[m.end():]
    print("removed capture block")

# 2) add externs & existing static field def
old = '    m_pl_bl = add_em(b, t_lplayer, "get_battleLogic", [])\n    # LFEP static field probe disabled (new static field on LFEP breaks hotfix load)\n'
assert old in t, "anchor"
new = ('    m_pl_bl = add_em(b, t_lplayer, "get_battleLogic", [])\n'
       '    t_lframework = kh.ensure_type(b, LFRAMEWORK)\n'
       '    m_lf_mainbl = add_em(b, t_lframework, "get_mainBattleLogic", [])\n'
       '    f_lfep_inst = len(b.fields)\n'
       '    b.fields.append(ic.FieldDef(False, t_lfep, "instance"))\n')
t = t.replace(old, new, 1)

pat = re.compile(
    r'    g\.emit\("Ldsfld", f_lgam_dyn\); g\.stloc\(L\["hl"\]\)\n'
    r'    g\.ldstr\("koi_dbg"\); g\.ldc_i4\(5\); g\.call\(set_, 2\); g\.call\(save, 0\)\n'
    r'    g\.ldloc\(L\["hl"\]\); g\.branch\("Brfalse", "sk_(\d+)_nochg"\)\n'
    r'    g\.ldstr\("koi_dbg"\); g\.ldc_i4\(6\); g\.call\(set_, 2\); g\.call\(save, 0\)\n'
    r'    g\.ldloc\(L\["hl"\]\)\n'
)

def repl(m):
    n = m.group(1)
    lab = f"sk_{n}_nochg"
    return "\n".join([
        '    g.call(m_fep_bl, 0); g.stloc(L["hl"])',
        '    g.ldstr("koi_dbg"); g.ldc_i4(3); g.call(set_, 2); g.call(save, 0)',
        f'    g.ldloc(L["hl"]); g.branch("Brtrue", "sk_{n}_gotbl")',
        '    g.emit("Ldsfld", f_lfep_inst); g.stloc(L["hl"])',
        '    g.ldstr("koi_dbg"); g.ldc_i4(4); g.call(set_, 2); g.call(save, 0)',
        f'    g.ldloc(L["hl"]); g.branch("Brfalse", "{lab}")',
        '    g.ldloc(L["hl"]); g.call(m_lf_mainbl, 1); g.stloc(L["hl"])',
        f'    g.label("sk_{n}_gotbl")',
        '    g.ldstr("koi_dbg"); g.ldc_i4(5); g.call(set_, 2); g.call(save, 0)',
        f'    g.ldloc(L["hl"]); g.branch("Brfalse", "{lab}")',
        '    g.ldloc(L["hl"]); g.call(m_bl_gam, 1); g.stloc(L["hl"])',
        '    g.ldstr("koi_dbg"); g.ldc_i4(6); g.call(set_, 2); g.call(save, 0)',
        f'    g.ldloc(L["hl"]); g.branch("Brfalse", "{lab}")',
        '    g.ldloc(L["hl"])',
    ]) + "\n"

t2, n = pat.subn(repl, t)
print("replaced", n)
assert n == 8, n
p.write_text(t2, encoding="utf-8")

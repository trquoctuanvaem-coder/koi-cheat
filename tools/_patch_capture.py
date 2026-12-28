import re
from pathlib import Path

p = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\tools\test_esp17.py")
t = p.read_text(encoding="utf-8")

if "LFRAMEWORK" not in t:
    old = 'LPLAYER = "NucleusDrive.Logic.GameKernal.LPlayer, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"\n'
    assert old in t
    t = t.replace(old, old +
        'LFRAMEWORK = "NucleusDrive.Logic.LFramework, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"\n', 1)

old = '    m_pl_bl = add_em(b, t_lplayer, "get_battleLogic", [])\n'
assert old in t
if "m_lf_mainbl" not in t:
    t = t.replace(old, old +
        '    t_lframework = kh.ensure_type(b, LFRAMEWORK)\n'
        '    m_lf_mainbl = add_em(b, t_lframework, "get_mainBattleLogic", [])\n'
        '    f_lfep_inst = len(b.fields)\n'
        '    b.fields.append(ic.FieldDef(True, t_lfep, "instance", t_lframework, -1))\n', 1)

# static captured field + extern for base proxy and hook method, inserted after pref externs
anchor = '    ex = kh.playerprefs_exts(b)\n    get, set_, save = ex["GetInt"], ex["SetInt"], ex["Save"]\n'
assert anchor in t
if "f_lgam_dyn" not in t:
    inject = anchor + '''
    f_lgam_dyn = add_static("koi_s_lgam_dyn", t_lgam)
    m_base_enter = add_em(b, t_lgam, "<>iFixBaseProxy_OnEnterBattleField", [])
    a2 = Asm(b, locals_count=0, max_stack=8)
    a2.ldarg(0)
    a2.emit("Stsfld", f_lgam_dyn)
    a2.ldstr("koi_hook_enter"); a2.ldc_i4(1); a2.call(set_, 2); a2.call(save, 0)
    a2.ldarg(0); a2.call(m_base_enter, 1)
    a2.emit("Ret", 0)
    mid_cap = a2.add_method()
    kh.add_fix(b, LGAM, "OnEnterBattleField", [], mid_cap)
'''
    t = t.replace(anchor, inject, 1)

pat = re.compile(
    r'    g\.call\(m_kf_pc, 0\); g\.stloc\(L\["hl"\]\)\n'
    r'    g\.ldstr\("koi_dbg"\); g\.ldc_i4\(3\); g\.call\(set_, 2\); g\.call\(save, 0\)\n'
    r'    g\.ldloc\(L\["hl"\]\); g\.branch\("Brfalse", "sk_(\d+)_nochg"\)\n'
    r'    g\.ldloc\(L\["hl"\]\); g\.ldloc\(L\["rid"\]\); g\.call\(m_pc_getplayer, 2\); g\.stloc\(L\["hl"\]\)\n'
    r'    g\.ldstr\("koi_dbg"\); g\.ldc_i4\(4\); g\.call\(set_, 2\); g\.call\(save, 0\)\n'
    r'    g\.ldloc\(L\["hl"\]\); g\.branch\("Brfalse", "sk_\1_nochg"\)\n'
    r'    g\.ldloc\(L\["hl"\]\); g\.call\(m_pl_bl, 1\); g\.stloc\(L\["hl"\]\)\n'
    r'    g\.ldstr\("koi_dbg"\); g\.ldc_i4\(5\); g\.call\(set_, 2\); g\.call\(save, 0\)\n'
    r'    g\.ldloc\(L\["hl"\]\); g\.branch\("Brfalse", "sk_\1_nochg"\)\n'
    r'    g\.ldloc\(L\["hl"\]\); g\.call\(m_bl_gam, 1\); g\.stloc\(L\["hl"\]\)\n'
    r'    g\.ldstr\("koi_dbg"\); g\.ldc_i4\(6\); g\.call\(set_, 2\); g\.call\(save, 0\)\n'
    r'    g\.ldloc\(L\["hl"\]\); g\.branch\("Brfalse", "sk_\1_nochg"\)\n'
    r'    g\.ldloc\(L\["hl"\]\)\n'
    r'    g\.ldloc\(L\["rid"\]\); g\.ldc_i4\(150\); g\.ldc_i4\((\d+)\); g\.ldc_i4\(0\); g\.ldc_i4\(0\)\n'
    r'    g\.call\(m_gmchange, 6\)\n'
)

def repl(m):
    n, v = m.group(1), m.group(2)
    lab = f"sk_{n}_nochg"
    lines = [
        '    g.emit("Ldsfld", f_lgam_dyn); g.stloc(L["hl"])',
        '    g.ldstr("koi_dbg"); g.ldc_i4(5); g.call(set_, 2); g.call(save, 0)',
        f'    g.ldloc(L["hl"]); g.branch("Brfalse", "{lab}")',
        '    g.ldstr("koi_dbg"); g.ldc_i4(6); g.call(set_, 2); g.call(save, 0)',
        '    g.ldloc(L["hl"])',
        f'    g.ldloc(L["rid"]); g.ldc_i4(150); g.ldc_i4({v}); g.ldc_i4(0); g.ldc_i4(0)',
        '    g.call(m_gmchange, 6)',
    ]
    return "\n".join(lines) + "\n"

t2, n = pat.subn(repl, t)
print("replaced", n)
assert n == 8, n
p.write_text(t2, encoding="utf-8")

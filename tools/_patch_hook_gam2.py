import re
from pathlib import Path

p = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\tools\test_esp17.py")
t = p.read_text(encoding="utf-8")

# remove old field def + bad hook block
t = re.sub(
    r'    f_bl_gamfield = len\(b\.fields\)\n    b\.fields\.append\(ic\.FieldDef\(False, t_bl, "<gameActorMgr>k__BackingField"\)\)\n',
    '', t)
t = re.sub(
    r'    f_koi_bl = add_static\("koi_s_bl", t_bl\)\n.*?    kh\.add_fix\(b, LBLOGIC, "get_gameActorMgr", \[\], mid_cap_gam\)\n',
    '', t, flags=re.S)

anchor = '    f_sh = add_static("koi_s_sh", t_int)\n'
assert anchor in t
hook = (
    '    f_koi_gam = add_static("koi_s_gam", t_lgam)\n'
    '    m_base_enter = add_em(b, t_lgam, "<>iFixBaseProxy_OnEnterBattleField", [])\n'
    '\n'
    '    # hook LGameActorMgr.OnEnterBattleField: capture this -> static, call original via base proxy\n'
    '    gh = Asm(b, locals_count=0, max_stack=4)\n'
    '    gh.ldarg(0); gh.emit("Stsfld", f_koi_gam)\n'
    '    gh.ldarg(0); gh.call(m_base_enter, 1)\n'
    '    gh.emit("Ret", 0)\n'
    '    mid_cap_gam = gh.add_method()\n'
    '    kh.add_fix(b, LGAM, "OnEnterBattleField", [], mid_cap_gam)\n'
)
t = t.replace(anchor, anchor + hook, 1)

pat = re.compile(
    r'    g\.emit\("Ldsfld", f_koi_bl\); g\.stloc\(L\["hl"\]\)\n'
    r'.*?'
    r'    g\.label\("sk_(\d+)_nochg"\)\n',
    re.S,
)


def dbg(n, key="koi_dbg"):
    return f'    g.ldstr("{key}"); g.ldc_i4({n}); g.call(set_, 2); g.call(save, 0)\n'


def repl(m):
    k = m.group(1)
    out = []
    out.append('    g.emit("Ldsfld", f_koi_gam); g.stloc(L["hl"])\n')
    out.append(dbg(1))
    out.append(f'    g.ldloc(L["hl"]); g.branch("Brfalse", "sk_{k}_nochg")\n')
    out.append('    g.call(m_get_hl, 0); g.stloc(L["hl"])\n')
    out.append(f'    g.ldloc(L["hl"]); g.branch("Brfalse", "sk_{k}_nochg")\n')
    out.append('    g.ldloc(L["hl"]); g.call(m_hostid, 1); g.stloc(L["rid"])\n')
    out.append('    g.ldstr("koi_dbg_id"); g.ldloc(L["rid"]); g.call(set_, 2); g.call(save, 0)\n')
    out.append(dbg(2))
    out.append('    g.emit("Ldsfld", f_koi_gam)\n')
    out.append('    g.ldloc(L["rid"]); g.ldc_i4(150); g.ldc_i4(12); g.ldc_i4(0); g.ldc_i4(1)\n')
    out.append('    g.call(m_gmchange, 6)\n')
    out.append(dbg(3))
    out.append(f'    g.label("sk_{k}_nochg")\n')
    return "".join(out)


t2, n = pat.subn(repl, t)
print("replaced", n)
assert n == 8, n
p.write_text(t2, encoding="utf-8")

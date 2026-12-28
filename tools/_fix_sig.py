from pathlib import Path
p = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\tools\test_esp17.py")
t = p.read_text(encoding="utf-8")
old = 'UINT64 = "System.UInt64, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"\n'
assert old in t
t = t.replace(old, "", 1)
old2 = "    t_u64 = kh.ensure_type(b, UINT64)\n"
assert old2 in t
t = t.replace(old2, "", 1)
old3 = 'm_gmchange = add_em(b, t_lgam, "GMChangeHero", [t_u64, t_int, t_int, t_int, t_bool])'
assert old3 in t
t = t.replace(old3, 'm_gmchange = add_em(b, t_lgam, "GMChangeHero", [t_uint, t_uint, t_uint, t_uint, t_bool])', 1)
p.write_text(t, encoding="utf-8")
print("patched")

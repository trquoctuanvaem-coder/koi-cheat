from pathlib import Path

p = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\tools\build_skin1.py")
ls = p.read_text(encoding="utf-8").splitlines(True)
start = next(i for i, l in enumerate(ls) if l.strip().startswith("# ---- CRoleInfo.GetHeroWearSkinId"))
end = next(i for i, l in enumerate(ls) if l.strip().startswith("# ---- Port 1:1 oldmod fixes 52..64"))
block = '''    # ---- Port 1:1 oldmod fixes 29..37, 40 (unlock + wear skin hooks) ----------
    old_plain = Path(r"C:\\Users\\TUF FX607\\AppData\\Local\\Temp\\opencode\\yangjiii\\old_HeroSkin_1.plain")
    old = ic.parse(old_plain.read_bytes())
    port_fixes(
        b, old, [29, 30, 31, 32, 33, 34, 35, 36, 37, 40],
        s_remaps={139: "koi_skin_"},
        ldc_remaps={(40, 27): 0},
    )

'''
out = ''.join(ls[:start]) + block + ''.join(ls[end:])
p.write_text(out, encoding="utf-8")
print('lines', len(out.splitlines()))

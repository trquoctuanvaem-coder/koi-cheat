from pathlib import Path
p = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\tools\test_esp17.py")
t = p.read_text(encoding="utf-8")
old = '    g.emit("Conv_I4")\n    g.stloc(L["my"])\n'
assert old in t
new = old + (
    '    g.ldstr("koi_mx"); g.ldloc(L["mx"]); g.call(set_, 2)\n'
    '    g.ldstr("koi_my"); g.ldloc(L["my"]); g.call(set_, 2)\n'
    '    g.ldstr("koi_sw"); g.ldloc(L["sw"]); g.call(set_, 2)\n'
    '    g.ldstr("koi_sh"); g.ldloc(L["sh"]); g.call(set_, 2)\n'
    '    g.ldstr("koi_om"); g.ldloc(L["omenu"]); g.call(set_, 2)\n'
    '    g.call(save, 0)\n'
)
t = t.replace(old, new, 1)
p.write_text(t, encoding="utf-8")
print("ok")

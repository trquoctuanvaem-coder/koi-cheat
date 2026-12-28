from pathlib import Path
t = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\tools\test_esp17.py").read_text(encoding="utf-8")
i = t.find('g.label("sk_0_next")')
j = t.find('g.label("sk_1_next")')
k = t.rfind('g.ldloc(L["sidx"]); g.ldc_i4(0); g.emit("Ceq")', 0, i)
print(t[k:j])

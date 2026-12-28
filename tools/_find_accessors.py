import sys, json
sys.path.insert(0, r"C:\Users\TUF FX607\Downloads\koi cheat\tools")
from metadata_parser import Metadata, DEFAULT_META
m = Metadata(DEFAULT_META)
names = json.loads(open(r"C:\Users\TUF FX607\Downloads\koi cheat\data\type_names.json", encoding="utf-8").read())
def tn(i):
    v = names.get(str(i))
    return v if v else "?" + str(i)
TARGETS = {"NucleusDrive.Logic.LBattleLogic", "NucleusDrive.Logic.LGameActorMgr", "NucleusDrive.Logic.LFramework",
           "NucleusDrive.Logic.LMainBattleLogic", "LHostPlayer", "NucleusDrive.Logic.LGameBuilder",
           "NucleusDrive.Logic.GameKernal.GamePlayerCenter", "LDataProvider.PlayerBase",
           "NucleusDrive.Logic.GameKernal.LPlayer"}
print("--- methods returning/accepting targets")
for t in m.types:
    for me in m.methods_of(t):
        ret = tn(me.return_type)
        ps = [tn(x[2]) for x in m.params_of(me)]
        if ret in TARGETS or any(p in TARGETS for p in ps):
            st = "static" if (me.flags & 0x10) else "inst"
            print("%s.%s(%s) -> %s [%s] m[%d]" % (t.fullname, me.name, ", ".join(ps), ret, st, me.index))
print("--- fields")
for t in m.types:
    for idx, name, ti, tok in m.fields_of(t):
        ty = tn(ti)
        if ty in TARGETS or t.fullname in TARGETS:
            st = ""
            print("%s.%s: %s" % (t.fullname, name, ty))
for i in (72380, 46477, 47453, 46721, 72375, 46446, 46769, 47438, 47837, 47546, 39624, 46747, 46764, 46443, 46719, 47266):
    print(i, tn(i))

import sys, json
from collections import deque
sys.path.insert(0, r"C:\Users\TUF FX607\Downloads\koi cheat\tools")
from metadata_parser import Metadata, DEFAULT_META
m = Metadata(DEFAULT_META)
names = json.loads(open(r"C:\Users\TUF FX607\Downloads\koi cheat\data\type_names.json", encoding="utf-8").read())
def tn(i):
    v = names.get(str(i))
    return v if v else None

FULL = {}
for t in m.types:
    FULL[t.fullname] = t

PRIM = {"System.Int32", "System.UInt32", "System.Single", "System.Boolean", "System.String", "System.Byte", "System.UInt64", "System.Int64", "System.Int16", "System.UInt16"}
TARGETS = {"NucleusDrive.Logic.LGameActorMgr", "NucleusDrive.Logic.LBattleLogic", "LHostPlayer", "NucleusDrive.Logic.GameKernal.LPlayer", "NucleusDrive.Logic.LFramework", "NucleusDrive.Logic.LMainBattleLogic", "Kyrios.VHostLogic"}

start = ["Kyrios.Actor.ActorLinker", "Kyrios.Actor.ActorManager", "Kyrios.KyriosFramework", "NucleusDrive.Logic.GameKernal.LPlayer"]
# BFS over metadata types present in FULL; prefer types that exist in metadata (non-obfuscated)
edges = {}
def add_edge(t, desc):
    edges.setdefault(t, []).append(desc)

for t in m.types:
    ft = t.fullname
    for me in m.methods_of(t):
        ret = tn(me.return_type)
        if not ret or ret not in FULL or ret in PRIM:
            continue
        ps = [tn(x[2]) for x in m.params_of(me)]
        if any(p is None for p in ps):
            continue
        if all(p in PRIM for p in ps):
            st = "static " if (me.flags & 0x10) else ""
            add_edge(ft, (ret, f"{st}{me.name}({', '.join(ps)}) m[{me.index}]"))
    for idx, name, ti, tok in m.fields_of(t):
        rt = tn(ti)
        if rt and rt in FULL and rt not in PRIM:
            add_edge(ft, (rt, f"field .{name}"))

def bfs(src):
    prev = {src: None}
    dq = deque([src])
    found = []
    while dq:
        cur = dq.popleft()
        for (nxt, desc) in edges.get(cur, ()):
            if nxt in prev:
                continue
            prev[nxt] = (cur, desc)
            if nxt in TARGETS:
                # reconstruct
                path = []
                x = nxt
                while prev[x]:
                    p, d = prev[x]
                    path.append(f"{p} --{d}--> {x}")
                    x = p
                found.append((len(path), list(reversed(path))))
            dq.append(nxt)
    found.sort(key=lambda z: z[0])
    return found[:6]

for s in start:
    print("==== FROM", s)
    for d, path in bfs(s):
        for line in path:
            print("   ", line)
        print("   --")

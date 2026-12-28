import sys, struct
sys.path.insert(0, r"C:\Users\TUF FX607\Downloads\koi cheat\tools")
from metadata_parser import Metadata, DEFAULT_META
from pathlib import Path
PTRS = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\data\method_ptrs.bin")
raw = PTRS.read_bytes()
ptrs = list(struct.unpack(f"<{len(raw)//8}Q", raw))
m = Metadata(DEFAULT_META)
BASE = 0x400024800000
# build index method index -> name
mlist = []
for t in m.types:
    for me in m.methods_of(t):
        mlist.append((me.index, t.fullname, me.name, [x[2] for x in m.params_of(me)], me.return_type))
byname = {x[0]: x for x in mlist}

targets = [int(x, 16) for x in sys.argv[1:]]
for rva in targets:
    ptr = BASE + rva
    found = False
    for i, p in enumerate(ptrs):
        if p == ptr:
            x = byname.get(i)
            print(hex(rva), "ptr idx", i, x[:3] if x else byname.get(i))
            found = True
    if not found:
        print(hex(rva), "no direct method ptr match; searching near")
        for i, p in enumerate(ptrs):
            if abs(p - ptr) < 0x40:
                x = byname.get(i)
                print("  near", hex(p - BASE), i, x[:3] if x else None)

import sys, struct, bisect
from pathlib import Path
sys.path.insert(0, r"C:\Users\TUF FX607\Downloads\koi cheat\tools")
from metadata_parser import Metadata, parse_method_sig, DEFAULT_META
import capstone
md = Metadata(DEFAULT_META)
raw = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\data\method_ptrs.bin").read_bytes()
ptrs = struct.unpack("<%dQ" % (len(raw) // 8), raw)
base = 0x400024800000
by_rva = {}
for t in md.types:
    for m in md.methods_of(t):
        if m.index < len(ptrs) and ptrs[m.index] >= base:
            by_rva[ptrs[m.index] - base] = (t, m)
va = int(sys.argv[1], 0)
cnt = int(sys.argv[2]) if len(sys.argv) > 2 else 200
so = Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_android\libil2cpp.so").read_bytes()
code = so[va - 0x4000: va - 0x4000 + cnt * 4]
cs = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
for i, ins in enumerate(cs.disasm(code, va)):
    note = ""
    if ins.mnemonic in ("bl", "b") and ins.op_str.startswith("#0x"):
        target = int(ins.op_str[1:], 16)
        hit = by_rva.get(target)
        if hit:
            t, m = hit
            note = f"  ; {t.fullname}::{parse_method_sig(md, m)[:110]}"
        else:
            note = f"  ; -> 0x{target:x}"
    print(f"{ins.address:08x}: {ins.mnemonic:9s} {ins.op_str}{note}")
    if i + 1 >= cnt:
        break

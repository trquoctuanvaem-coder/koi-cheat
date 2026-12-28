#!/usr/bin/env python3
"""Dump vùng code runtime (đã giải mã) của libil2cpp.so từ tiến trình MuMu qua Frida.

File libil2cpp.so trên đĩa bị mã hoá cục bộ một số vùng code (ví dụ method Yarp ở RVA
0x9fa9974 đọc đĩa ra byte rác, đọc memory ra ARM64 hợp lệ). Script copy file gốc rồi
ghi đè segment code (p_flags=5) bằng bản đọc từ /proc/pid/mem qua Frida.

Kết quả: thanos_android/libil2cpp_runtime.so dùng cho tools/arm64_disasm.py --so ...
"""
from __future__ import annotations

import argparse
import shutil
import struct
import sys
from pathlib import Path

import frida

DEFAULT_SO = r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_android\libil2cpp.so"
DEFAULT_OUT = r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_android\libil2cpp_runtime.so"
DEFAULT_BASE = 0x400024800000

JS = r"""
rpc.exports = {
  readbytes: function(addr, n) { return ptr(addr).readByteArray(n); }
};
"""


def parse_segments(data: bytes):
    e_phoff = struct.unpack_from("<Q", data, 32)[0]
    e_phentsize, e_phnum = struct.unpack_from("<HH", data, 54)
    segs = []
    for i in range(e_phnum):
        typ, flags, off, va, pa, fsz, msz, align = struct.unpack_from(
            "<IIQQQQQQ", data, e_phoff + i * e_phentsize)
        segs.append(dict(type=typ, flags=flags, off=off, va=va, fsz=fsz, msz=msz))
    return segs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--so", default=DEFAULT_SO)
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--base", type=lambda x: int(x, 0), default=DEFAULT_BASE)
    ap.add_argument("--device", default="127.0.0.1:27042")
    ap.add_argument("--pid", type=int, default=2304)
    ap.add_argument("--segments", default="code", help="code | all | <comma indexes>")
    args = ap.parse_args()

    data = Path(args.so).read_bytes()
    segs = parse_segments(data)
    if args.segments == "code":
        chosen = [i for i, s in enumerate(segs) if s["type"] == 1 and s["flags"] == 5]
    elif args.segments == "all":
        chosen = [i for i, s in enumerate(segs) if s["type"] == 1]
    else:
        chosen = [int(x) for x in args.segments.split(",")]

    out = Path(args.out)
    if out.resolve() != Path(args.so).resolve():
        shutil.copyfile(args.so, out)
    else:
        out = out
    print("output", out, "size", out.stat().st_size)
    print("segments chosen:", chosen)
    for i in chosen:
        s = segs[i]
        print(f"  [{i}] va=0x{s['va']:x} off=0x{s['off']:x} fsz=0x{s['fsz']:x} "
              f"msz=0x{s['msz']:x} flags={s['flags']}")

    dev = frida.get_device_manager().add_remote_device(args.device)
    session = dev.attach(args.pid)
    script = session.create_script(JS)
    script.load()
    e = script.exports_sync

    chunk = 4 * 1024 * 1024
    changed_bytes = 0
    with open(out, "r+b") as f:
        for i in chosen:
            s = segs[i]
            total = s["fsz"]
            pos = 0
            seg_changed = 0
            while pos < total:
                n = min(chunk, total - pos)
                buf = e.readbytes(args.base + s["va"] + pos, n)
                if buf is None:
                    raise RuntimeError(f"read failed at 0x{s['va'] + pos:x}+{n}")
                b = bytes(buf) if not isinstance(buf, str) else buf.encode("latin-1")
                if len(b) != n:
                    raise RuntimeError(f"short read got {len(b)} want {n}")
                f.seek(s["off"] + pos)
                old = f.read(n)
                if old != b:
                    seg_changed += sum(1 for a, c in zip(old, b) if a != c)
                    f.seek(s["off"] + pos)
                    f.write(b)
                pos += n
                print(f"  seg {i}: {pos}/{total} ({100 * pos // total}%)", end="\r", flush=True)
            print(f"  seg {i}: done, changed bytes={seg_changed}")
            changed_bytes += seg_changed
    print("changed bytes total:", changed_bytes)
    session.detach()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

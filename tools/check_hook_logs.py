#!/usr/bin/env python3
"""Quet log Unity/bqLog tren MuMu de tim dau vet hook (KOI_*, Fix, HeroSkin...)."""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ADB = r"C:\Program Files\Netease\MuMuPlayer\nx_main\adb.exe"
DEV = "127.0.0.1:16384"
TMP = Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode")


def sh(cmd: str, binary: bool = False):
    p = subprocess.run([ADB, "-s", DEV, "shell", cmd], capture_output=True)
    return p.stdout if binary else (p.stdout.decode("utf-8", "replace") + p.stderr.decode("utf-8", "replace"))


def main() -> int:
    pid = sh("pidof com.garena.game.kgvn").strip()
    print("pid:", pid)
    base = "/data/data/com.garena.game.kgvn/files/bqlog_mmap"
    print(sh(f"find {base} -type f 2>/dev/null | xargs ls -la 2>/dev/null").strip())
    pats = [s.encode() for s in sys.argv[1:]] or [b"KOI_", b"GetHOKDeviceDefaultLevel", b"HeroSkin", b"IFix", b"PatchReceiver"]
    # quet tat ca file trong bqlog_mmap + logcat + normal log
    files = sh(f"find {base} -type f 2>/dev/null").split()
    for f in files:
        raw = sh(f"cat {f} 2>/dev/null", binary=True)
        hits = []
        for pat in pats:
            for m in re.finditer(re.escape(pat), raw):
                s = max(0, m.start() - 80)
                e = min(len(raw), m.end() + 120)
                ctx = raw[s:e].replace(b"\x00", b".").decode("utf-8", "replace")
                hits.append(ctx)
                if len(hits) >= 6:
                    break
            if len(hits) >= 6:
                break
        if hits:
            print(f"== {f} ({len(raw)} B) hits={len(hits)}")
            for h in hits[:6]:
                print("   ", h.replace("\n", "\\n")[:260])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

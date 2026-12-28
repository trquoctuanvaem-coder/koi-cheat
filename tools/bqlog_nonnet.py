#!/usr/bin/env python3
"""Phan tich nhanh bqLog normal: loc bo BQNetWorker/BQPingWorker, xem cac dong khac."""
from __future__ import annotations

import re
import subprocess
import sys

ADB = r"C:\Program Files\Netease\MuMuPlayer\nx_main\adb.exe"
DEV = "127.0.0.1:16384"
DIR = "/sdcard/Android/data/com.garena.game.kgvn/files/bqLog/ccs_log"


def sh(cmd: str) -> str:
    p = subprocess.run([ADB, "-s", DEV, "shell", cmd], capture_output=True)
    return p.stdout.decode("utf-8", "replace") + p.stderr.decode("utf-8", "replace")


def main() -> int:
    name = sys.argv[1] if len(sys.argv) > 1 else "normal_20261227_2.log"
    pat = sys.argv[2] if len(sys.argv) > 2 else None
    lines = sh(f"cat {DIR}/{name}").splitlines()
    out = []
    for ln in lines:
        if not ln.startswith("+07 "):
            continue
        if any(x in ln for x in ("BQNetWorker", "BQPingWorker", "BQDLNetWorker", "BQDNetWorker")):
            continue
        if pat and not re.search(pat, ln, re.I):
            continue
        out.append(ln[:420])
    print("\n".join(out[-100:]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

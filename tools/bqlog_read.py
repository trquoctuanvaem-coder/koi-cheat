#!/usr/bin/env python3
"""Tien ich doc bqLog normal + logcat cua game tren MuMu (tranh quoting PowerShell)."""
from __future__ import annotations

import re
import subprocess
import sys

ADB = r"C:\Program Files\Netease\MuMuPlayer\nx_main\adb.exe"
DEV = "127.0.0.1:16384"
LOG = "/sdcard/Android/data/com.garena.game.kgvn/files/bqLog/ccs_log/normal_20261227_2.log"


def sh(cmd: str) -> str:
    p = subprocess.run([ADB, "-s", DEV, "shell", cmd], capture_output=True)
    return p.stdout.decode("utf-8", "replace") + p.stderr.decode("utf-8", "replace")


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else "grep"
    if mode == "grep":
        pat = sys.argv[2] if len(sys.argv) > 2 else "download|cures|res|check|check"
        raw = sh(f"cat {LOG}")
        rx = re.compile(pat, re.I)
        lines = raw.splitlines()
        out = []
        for i, ln in enumerate(lines):
            if rx.search(ln):
                out.append(ln[:400])
        print("\n".join(out[-120:]))
    elif mode == "range":
        t0, t1 = sys.argv[2], sys.argv[3]
        raw = sh(f"cat {LOG}")
        lines = raw.splitlines()
        on = False
        for ln in lines:
            if ln.startswith("+07 "):
                ts = ln[5:24]
                on = (t0 <= ts <= t1)
                if on:
                    print(ln[:300])
            elif on:
                print(ln[:300])
    elif mode == "logcat":
        pat = sys.argv[2] if len(sys.argv) > 2 else "KOI|Unity|Fix"
        p = subprocess.run([ADB, "-s", DEV, "logcat", "-d", "-v", "time"], capture_output=True)
        txt = p.stdout.decode("utf-8", "replace")
        rx = re.compile(pat)
        for ln in txt.splitlines():
            if rx.search(ln):
                print(ln[:400])
    else:
        print("unknown mode")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

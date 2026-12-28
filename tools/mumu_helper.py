#!/usr/bin/env python3
"""Helper thao tac MuMu qua adb (root shell) cho test payload HeroSkin.

Usage:
  python tools/mumu_helper.py status
  python tools/mumu_helper.py deploy <local_wrapped.bytes> <N>     # day HeroSkin_N.bytes vao game
  python tools/mumu_helper.py restore <N>                            # tra lai ban goc tu thanos_android/Thanos
  python tools/mumu_helper.py restart                                # force-stop + monkey launch
  python tools/mumu_helper.py tap <x> <y> [sleep]
  python tools/mumu_helper.py shot [out.jpg]                         # screenshot -> jpg (1600x900)
  python tools/mumu_helper.py logs [pattern]
"""
from __future__ import annotations

import re
import subprocess
import sys
import time
from pathlib import Path

ADB = r"C:\Program Files\Netease\MuMuPlayer\nx_main\adb.exe"
DEV = "127.0.0.1:16384"
PKG = "com.garena.game.kgvn"
THANOS_DIR = "/sdcard/Android/data/com.garena.game.kgvn/files/Resources/1.64.1/Thanos"
BACKUP_DIR = Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_android\Thanos")
TMP = Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode")


def adb(*args: str, binary: bool = False, check: bool = False):
    cmd = [ADB, "-s", DEV, *args]
    p = subprocess.run(cmd, capture_output=True)
    if check and p.returncode != 0:
        raise RuntimeError(f"adb {args} failed: {p.stderr.decode('utf-8', 'replace')}")
    if binary:
        return p.stdout
    return p.stdout.decode("utf-8", "replace") + p.stderr.decode("utf-8", "replace")


def sh(cmd: str) -> str:
    return adb("shell", cmd)


def status() -> None:
    print("pid:", sh(f"pidof {PKG}").strip())
    print(sh(f"ls -la {THANOS_DIR}/; sha256sum {THANOS_DIR}/HeroSkin_*.bytes"))


def deploy(local: str, n: int) -> None:
    tmp = f"/data/local/tmp/koi_hs{n}.bytes"
    dst = f"{THANOS_DIR}/HeroSkin_{n}.bytes"
    adb("push", local, tmp)
    out = sh(f"cp {tmp} {dst} && chown u0_a59:ext_data_rw {dst} && chmod 640 {dst} && ls -la {dst} && sha256sum {dst}")
    print(out.strip())


def restore(n: int) -> None:
    src = BACKUP_DIR / f"HeroSkin_{n}.bytes"
    deploy(str(src), n)


def restart(wait: float = 0) -> None:
    sh(f"am force-stop {PKG}; sleep 1; monkey -p {PKG} -c android.intent.category.LAUNCHER 1")
    if wait:
        time.sleep(wait)


def tap(x: int, y: int, sleep: float = 3) -> None:
    sh(f"input tap {x} {y}")
    if sleep:
        time.sleep(sleep)


def shot(out: str | None = None) -> str:
    out_path = Path(out) if out else (TMP / "mumu_shot.jpg")
    sh("screencap -p /sdcard/koi_screen.png")
    png = TMP / "koi_screen.png"
    adb("pull", "/sdcard/koi_screen.png", str(png))
    from PIL import Image
    im = Image.open(png).convert("RGB")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path, quality=82)
    return f"{out_path} {im.size}"


def logs(pattern: str | None = None, since_clear: bool = False) -> None:
    args = ["logcat", "-d", "-v", "time"]
    txt = adb(*args)
    if pattern:
        rx = re.compile(pattern)
        for line in txt.splitlines():
            if rx.search(line):
                print(line)
    else:
        print("\n".join(txt.splitlines()[-30:]))


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    cmd = sys.argv[1]
    if cmd == "status":
        status()
    elif cmd == "deploy":
        deploy(sys.argv[2], int(sys.argv[3]))
    elif cmd == "restore":
        restore(int(sys.argv[2]))
    elif cmd == "restart":
        restart(float(sys.argv[2]) if len(sys.argv) > 2 else 0)
    elif cmd == "tap":
        tap(int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]) if len(sys.argv) > 4 else 3)
    elif cmd == "shot":
        print(shot(sys.argv[2] if len(sys.argv) > 2 else None))
    elif cmd == "logs":
        logs(sys.argv[2] if len(sys.argv) > 2 else None)
    else:
        print("unknown cmd")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

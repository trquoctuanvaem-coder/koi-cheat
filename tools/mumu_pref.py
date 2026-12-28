#!/usr/bin/env python3
"""Read/edit MuMu playerprefs XML safely (root shell, preserve owner/mode)."""
from __future__ import annotations
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ADB = r"C:\Program Files\Netease\MuMuPlayer\nx_main\adb.exe"
DEV = "127.0.0.1:16384"
PREFS = "/data/data/com.garena.game.kgvn/shared_prefs/com.garena.game.kgvn.v2.playerprefs.xml"


def adb(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run([ADB, "-s", DEV, *args], capture_output=True, check=check)


def pull() -> str:
    tmp = Path(tempfile.gettempdir()) / "koi_prefs_pull.xml"
    adb("pull", PREFS, str(tmp))
    return tmp.read_text(encoding="utf-8", errors="replace")


def push(xml: str) -> None:
    tmp = Path(tempfile.gettempdir()) / "koi_prefs_push.xml"
    tmp.write_text(xml, encoding="utf-8", newline="\n")
    adb("push", str(tmp), "/sdcard/koi_prefs_push.xml")
    adb("shell", f"cat /sdcard/koi_prefs_push.xml > {PREFS}")
    adb("shell", "rm -f /sdcard/koi_prefs_push.xml")


def set_int(xml: str, key: str, value: int) -> str:
    xml = re.sub(rf'^.*<int name="{re.escape(key)}" value="[^"]*" />\n?', "", xml, flags=re.M)
    xml = re.sub(rf'^.*<string name="{re.escape(key)}">.*</string>\n?', "", xml, flags=re.M)
    entry = f'    <int name="{key}" value="{value}" />\n'
    return xml.replace("</map>", entry + "</map>")


def del_key(xml: str, key: str) -> str:
    return re.sub(rf'^.*name="{re.escape(key)}".*\n?', "", xml, flags=re.M)


def get_int(xml: str, key: str) -> int | None:
    m = re.search(rf'<int name="{re.escape(key)}" value="([^"]*)"', xml)
    return int(m.group(1)) if m else None


def main() -> int:
    cmd = sys.argv[1]
    xml = pull()
    if cmd == "set":
        xml = set_int(xml, sys.argv[2], int(sys.argv[3]))
        push(xml)
        print(sys.argv[2], "=", sys.argv[3])
    elif cmd == "del":
        for k in sys.argv[2:]:
            xml = del_key(xml, k)
            if k.endswith("*"):
                pass
        push(xml)
        print("deleted", sys.argv[2:])
    elif cmd == "delprefix":
        prefix = sys.argv[2]
        xml = re.sub(rf'^.*name="{re.escape(prefix)}[^"]*".*\n?', "", xml, flags=re.M)
        push(xml)
        print("deleted prefix", prefix)
    elif cmd == "get":
        for k in sys.argv[2:]:
            print(k, "=", get_int(xml, k))
    else:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

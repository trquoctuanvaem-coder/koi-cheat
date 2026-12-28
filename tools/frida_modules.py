#!/usr/bin/env python3
"""Attach Frida vào tiến trình game trên MuMu (adb forward tcp:27042) và liệt kê module.

Usage:
    python tools/frida_modules.py [--pid 2304|--name "Liên Quân Mobile"] [--filter lua,il2cpp]
"""
from __future__ import annotations

import argparse
import time

import frida


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1:27042")
    ap.add_argument("--pid", type=int, default=0)
    ap.add_argument("--name", default="Liên Quân Mobile")
    ap.add_argument("--filter", default="")
    args = ap.parse_args()

    dev = frida.get_device_manager().add_remote_device(args.host)
    pid = args.pid
    if not pid:
        for proc in dev.enumerate_processes():
            if args.name.lower() in proc.name.lower():
                pid = proc.pid
                if proc.name == args.name:
                    break
    if not pid:
        print("không tìm thấy tiến trình", args.name)
        return 1
    session = dev.attach(pid)
    messages: list[dict] = []
    script = session.create_script(
        """
        const out = Process.enumerateModules().map(m => ({
            name: m.name, base: m.base.toString(), size: m.size, path: m.path,
        }));
        send({mods: out});
        """
    )
    script.on("message", lambda msg, data: messages.append(msg))
    script.load()
    for _ in range(50):
        if messages:
            break
        time.sleep(0.1)
    session.detach()

    if not messages or messages[0].get("type") != "send":
        print("không nhận được kết quả:", messages)
        return 1
    mods = messages[0]["payload"]["mods"]
    keys = [k.strip().lower() for k in args.filter.split(",") if k.strip()]
    print(f"pid={pid} modules={len(mods)}")
    for m in mods:
        if keys and not any(k in m["name"].lower() or k in m["path"].lower() for k in keys):
            continue
        print(f"  {m['name']:36s} base={m['base']:>16s} size=0x{m['size']:08x}  {m['path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

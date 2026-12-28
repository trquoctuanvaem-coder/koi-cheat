#!/usr/bin/env python3
"""Kiểm tra nhanh Frida attach + load script vào tiến trình game (debug)."""
from __future__ import annotations

import argparse
import sys
import threading
import time

import frida


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1:27042")
    ap.add_argument("--pid", type=int, default=2304)
    ap.add_argument("--script", default="send({ok: true, arch: Process.arch, ptr: Process.pointerSize});")
    ap.add_argument("--wait", type=float, default=5.0)
    args = ap.parse_args()

    print("[1] connect", args.host, flush=True)
    dev = frida.get_device_manager().add_remote_device(args.host)
    print("[2] attach pid", args.pid, flush=True)
    session = dev.attach(args.pid)
    print("[3] attached, create script", flush=True)
    msgs: list[object] = []
    done = threading.Event()
    script = session.create_script(args.script)
    script.on("message", lambda m, d: (msgs.append(m), done.set()))
    print("[4] loading script", flush=True)
    script.load()
    print("[5] script loaded", flush=True)
    done.wait(args.wait)
    print("[6] messages:", msgs, flush=True)
    session.detach()
    print("[7] detached", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

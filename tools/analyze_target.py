#!/usr/bin/env python3
"""Inspect the Liên Quân iOS IPA (fact sheet + string grep).

Only reads the archive; writes nothing.

Examples:
    python tools/analyze_target.py --ipa ../com.garena.game.kgvn_v1.64.1.14_und3fined.ipa
    python tools/analyze_target.py --ipa <ipa> --grep Thanos --grep HeroSkin
"""
from __future__ import annotations

import argparse
import hashlib
import plistlib
import re
import sys
import zipfile
from pathlib import Path

MACHO_MAGICS = {
    b"\xcf\xfa\xed\xfe": "mach-o arm64",
    b"\xce\xfa\xed\xfe": "mach-o arm32",
    b"\xca\xfe\xba\xbe": "fat",
}


def app_root(names: list[str]) -> str:
    for name in names:
        if name.startswith("Payload/") and name.count("/") >= 2 and name.endswith(".app/"):
            return name.rstrip("/") + "/"
    raise SystemExit("no Payload/*.app/ in archive")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Analyze a target iOS IPA")
    parser.add_argument("--ipa", required=True)
    parser.add_argument("--grep", action="append", default=[],
                        help="string to search in key binaries (repeatable)")
    parser.add_argument("--max-hits", type=int, default=5)
    args = parser.parse_args(argv)

    path = Path(args.ipa)
    if not path.is_file():
        print(f"missing IPA: {path}", file=sys.stderr)
        return 1

    data = path.read_bytes()
    print(f"ipa: {path}")
    print(f"size: {len(data)} B")
    print(f"sha256: {hashlib.sha256(data).hexdigest()}")

    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        root = app_root(names)
        print(f"entries: {len(names)}  app: {root}")

        info_name = root + "Info.plist"
        if info_name in names:
            plist = plistlib.loads(zf.read(info_name))
            for key in ("CFBundleIdentifier", "CFBundleShortVersionString",
                        "CFBundleVersion", "MinimumOSVersion", "CFBundleExecutable"):
                print(f"{key}: {plist.get(key)}")

        print("\nTop-level dirs under app:")
        tops: dict[str, int] = {}
        for name in names:
            if not name.startswith(root):
                continue
            rest = name[len(root):]
            top = rest.split("/", 1)[0] or "."
            tops[top] = tops.get(top, 0) + 1
        for key, count in sorted(tops.items(), key=lambda kv: -kv[1])[:25]:
            print(f"  {count:4d}  {key}")

        print("\nLargest entries:")
        infos = sorted((i for i in zf.infolist() if not i.is_dir()),
                       key=lambda i: i.file_size, reverse=True)[:15]
        for info in infos:
            print(f"  {info.file_size:>12d}  {info.filename}")

        # Mach-O magic of the main binary
        exe = None
        if info_name in names:
            exe = plist.get("CFBundleExecutable")
        if exe and (root + exe) in names:
            with zf.open(root + exe) as fh:
                magic = fh.read(4)
            print(f"\nmain binary magic: {magic.hex()} ({MACHO_MAGICS.get(magic, 'unknown')})")

        if args.grep:
            candidates = [
                n for n in names
                if not n.endswith("/") and (
                    n.endswith("/UnityFramework") or n.endswith("global-metadata.dat")
                    or n.endswith("/" + (exe or "___"))
                    or n.endswith(".dylib")
                )
            ]
            print(f"\nGrep ({len(candidates)} binaries):")
            for needle in args.grep:
                raw = needle.encode("utf-8")
                total = 0
                hits = 0
                for name in candidates:
                    with zf.open(name) as fh:
                        blob = fh.read()
                    count = blob.count(raw)
                    if count:
                        total += count
                        for match in list(re.finditer(re.escape(raw), blob))[:args.max_hits]:
                            i = match.start()
                            ctx = blob[max(0, i - 60):i + len(raw) + 60]
                            ctx = ctx.replace(b"\x00", b"|").decode("utf-8", "replace")
                            print(f"  [{Path(name).name}] @{i}: {ctx!r}")
                            hits += 1
                print(f"  {needle!r}: total {total} occurrences")
                if total == 0:
                    print("    (not found)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

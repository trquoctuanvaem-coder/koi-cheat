#!/usr/bin/env python3
"""Package a built KoiCheat.app into an unsigned IPA, and verify it.

Usage:
    python tools/build_ipa.py --app path/to/KoiCheat.app --out dist/KoiCheat-unsigned.ipa
    python tools/build_ipa.py --check dist/KoiCheat-unsigned.ipa
"""
from __future__ import annotations

import argparse
import hashlib
import plistlib
import stat
import sys
import zipfile
from pathlib import Path

MACHO_ARM64 = b"\xcf\xfa\xed\xfe"
MACHO_ARM64_32 = b"\xce\xfa\xed\xfe"
MACHO_FAT = b"\xca\xfe\xba\xbe"


def package(app: Path, out: Path) -> int:
    if not app.is_dir():
        print(f"not a directory: {app}", file=sys.stderr)
        return 1
    info_path = app / "Info.plist"
    if not info_path.is_file():
        print(f"missing {info_path}", file=sys.stderr)
        return 1
    with info_path.open("rb") as fh:
        plist = plistlib.load(fh)
    exe = plist.get("CFBundleExecutable")
    if not exe or not (app / exe).is_file():
        print(f"missing executable {exe!r} in {app}", file=sys.stderr)
        return 1

    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(f"Payload/{app.name}/", b"")
        for item in sorted(app.rglob("*")):
            if item.is_dir():
                continue
            arc = "Payload/" + item.relative_to(app.parent).as_posix()
            zf.write(item, arc)
    digest = hashlib.sha256(out.read_bytes()).hexdigest()
    out.with_suffix(out.suffix + ".sha256").write_text(
        f"{digest}  {out.name}\n", encoding="utf-8"
    )
    print(f"wrote {out} ({out.stat().st_size} B)")
    print(f"sha256 {digest}")
    return 0


def check(ipa: Path) -> int:
    if not ipa.is_file():
        print(f"missing: {ipa}", file=sys.stderr)
        return 1
    with zipfile.ZipFile(ipa) as zf:
        bad = zf.testzip()
        if bad is not None:
            print(f"bad CRC entry: {bad}", file=sys.stderr)
            return 1
        names = zf.namelist()
        apps = sorted({
            "/".join(n.split("/")[:2]) + "/"
            for n in names
            if n.startswith("Payload/") and len(n.split("/")) >= 2 and n.split("/")[1].endswith(".app")
        })
        if len(apps) != 1:
            print(f"expected one Payload/*.app/, found {apps}", file=sys.stderr)
            return 1
        root = apps[0]
        info_name = root + "Info.plist"
        if info_name not in names:
            print("missing Info.plist", file=sys.stderr)
            return 1
        plist = plistlib.loads(zf.read(info_name))
        exe = plist.get("CFBundleExecutable")
        exe_name = root + exe
        if exe_name not in names:
            print(f"missing executable entry {exe_name}", file=sys.stderr)
            return 1
        info = zf.getinfo(exe_name)
        magic = zf.read(exe_name)[:4]
        if magic not in (MACHO_ARM64, MACHO_ARM64_32, MACHO_FAT):
            print(f"unexpected Mach-O magic: {magic.hex()}", file=sys.stderr)
            return 1
        mode = info.external_attr >> 16
        if not (mode & stat.S_IXUSR):
            print("executable bit missing in zip metadata", file=sys.stderr)
            return 1
        print(f"OK: {ipa} ({ipa.stat().st_size} B)")
        print(f"  bundle id: {plist.get('CFBundleIdentifier')}")
        print(f"  version:   {plist.get('CFBundleShortVersionString')} ({plist.get('CFBundleVersion')})")
        print(f"  exe:       {exe_name}  magic={magic.hex()}")
        print(f"  assets:    Assets.car={'yes' if (root + 'Assets.car') in names else 'no'}  icon={plist.get('CFBundleIconName')}")
        print(f"  sha256:    {hashlib.sha256(ipa.read_bytes()).hexdigest()}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build/check unsigned iOS IPA")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--app", help="path to built .app bundle")
    group.add_argument("--check", help="verify an .ipa")
    parser.add_argument("--out", default="dist/KoiCheat-unsigned.ipa")
    args = parser.parse_args(argv)
    if args.check:
        return check(Path(args.check))
    return package(Path(args.app), Path(args.out))


if __name__ == "__main__":
    raise SystemExit(main())

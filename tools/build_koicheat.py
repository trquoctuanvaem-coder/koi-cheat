#!/usr/bin/env python3
"""Deterministic KoiCheat payload builder & .koi packager.

Builds:
  - dist/HeroSkin_1.<tag>.bytes (via tools/build_skin1.py)
  - dist/HeroSkin_2.<tag>.bytes (via tools/build_skin2.py, live skin enabled by default)
Packages both into ios/KoiCheat/Resources/koicheat.koi (or --out) via koipkg.build_package
and verifies the resulting .koi package via koipkg.parse_package.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent
DEFAULT_OUT = "ios/KoiCheat/Resources/koicheat.koi"
TARGET_SKIN1_REL = "Documents/Resources/1.64.1/Thanos/HeroSkin_1.bytes"
TARGET_SKIN2_REL = "Documents/Resources/1.64.1/Thanos/HeroSkin_2.bytes"

sys.path.insert(0, str(HERE))
import heroskin_codec as hc  # noqa: E402
from koipkg import build_package, parse_package, sha256_hex  # noqa: E402


def _clean_build_env() -> dict[str, str]:
    env = os.environ.copy()
    for var in ("KOI_NO_MENU", "KOI_NO_LIVE", "KOI_NO_CD", "KOI_HOOK2"):
        env.pop(var, None)
    return env


def build_skins(tag: str) -> tuple[Path, Path]:
    dist_dir = REPO_ROOT / "dist"
    dist_dir.mkdir(parents=True, exist_ok=True)
    env = _clean_build_env()

    subprocess.run(
        [sys.executable, str(HERE / "build_skin1.py"), tag],
        cwd=str(REPO_ROOT),
        env=env,
        check=True,
    )
    subprocess.run(
        [sys.executable, str(HERE / "build_skin2.py"), tag],
        cwd=str(REPO_ROOT),
        env=env,
        check=True,
    )

    skin1 = dist_dir / f"HeroSkin_1.{tag}.bytes"
    skin2 = dist_dir / f"HeroSkin_2.{tag}.bytes"
    if not skin1.is_file():
        raise FileNotFoundError(f"missing built payload: {skin1}")
    if not skin2.is_file():
        raise FileNotFoundError(f"missing built payload: {skin2}")
    return skin1, skin2


def package_koicheat(
    skin1_path: Path,
    skin2_path: Path,
    out_path: Path,
    tag: str,
    *,
    name: str = "KoiCheat 2.5",
    version: str = "1.64.1",
    author: str = "koi",
    note: str | None = None,
) -> Path:
    blob1 = skin1_path.read_bytes()
    blob2 = skin2_path.read_bytes()

    # Sanity-check AES wrapper decryption for both stems before packaging.
    hc.decrypt(blob1, "HeroSkin_1")
    hc.decrypt(blob2, "HeroSkin_2")

    manifest = {
        "id": f"koi-{tag}-{version}",
        "name": name,
        "version": version,
        "author": author,
        "createdAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "note": note or f"HeroSkin_1.{tag} + HeroSkin_2.{tag} -> Thanos/HeroSkin_{{1,2}}.bytes",
        "files": [
            {
                "path": TARGET_SKIN1_REL,
                "mode": "replace",
                "size": len(blob1),
                "sha256": sha256_hex(blob1),
            },
            {
                "path": TARGET_SKIN2_REL,
                "mode": "replace",
                "size": len(blob2),
                "sha256": sha256_hex(blob2),
            },
        ],
    }

    pkg_bytes = build_package(manifest, [blob1, blob2])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(pkg_bytes)

    parsed_manifest, parsed_blobs = parse_package(out_path.read_bytes())
    if parsed_blobs != [blob1, blob2]:
        raise RuntimeError("verification failed: packaged blobs do not match inputs")
    if [f["path"] for f in parsed_manifest["files"]] != [TARGET_SKIN1_REL, TARGET_SKIN2_REL]:
        raise RuntimeError("verification failed: manifest paths mismatch")
    return out_path


def build_koicheat(
    tag: str,
    out_path: Path,
    *,
    name: str = "KoiCheat 2.5",
    version: str = "1.64.1",
    author: str = "koi",
    note: str | None = None,
) -> Path:
    skin1, skin2 = build_skins(tag)
    return package_koicheat(
        skin1,
        skin2,
        out_path,
        tag,
        name=name,
        version=version,
        author=author,
        note=note,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build HeroSkin_{1,2} and package koicheat.koi")
    parser.add_argument("--tag", default="fix1", help="build tag for HeroSkin_<N>.<tag>.bytes (default: fix1)")
    parser.add_argument("--out", default=DEFAULT_OUT, help=f"output .koi path (default: {DEFAULT_OUT})")
    parser.add_argument("--name", default="KoiCheat 2.5", help="manifest display name")
    parser.add_argument("--version", default="1.64.1", help="manifest game/package version")
    parser.add_argument("--author", default="koi", help="manifest author")
    parser.add_argument("--note", default=None, help="manifest note override")
    args = parser.parse_args(argv)

    out_path = REPO_ROOT / DEFAULT_OUT if args.out == DEFAULT_OUT else Path(args.out)
    pkg = build_koicheat(
        args.tag,
        out_path,
        name=args.name,
        version=args.version,
        author=args.author,
        note=args.note,
    )
    data = pkg.read_bytes()
    print(f"OK: {pkg} ({len(data)} B, sha256 {sha256_hex(data)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

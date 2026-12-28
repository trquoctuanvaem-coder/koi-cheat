#!/usr/bin/env python3
"""Build the built-in probe payload (dist/probe.koi).

The probe writes a single harmless text file inside the Liên Quân data
container: Documents/KoiCheat/probe.txt. It proves the hotd0g grant + write
pipeline works on device without touching any game file.
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from koipkg import build_package, sha256_hex  # noqa: E402

PROBE_PATH = "Documents/KoiCheat/probe.txt"
PROBE_TEXT = (
    "KoiCheat probe payload\n"
    "package: probe-1\n"
    "written via hotd0g sandbox escape\n"
)


def make_probe(out: Path) -> Path:
    blob = PROBE_TEXT.encode("utf-8")
    manifest = {
        "id": "probe-1",
        "name": "KoiCheat Probe",
        "version": "1.0.0",
        "author": "koi",
        "note": "Ghi 1 file text vao Documents/KoiCheat/probe.txt de kiem chung pipeline.",
        "createdAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "files": [
            {
                "path": PROBE_PATH,
                "mode": "replace",
                "size": len(blob),
                "sha256": sha256_hex(blob),
            }
        ],
    }
    pkg = build_package(manifest, [blob])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(pkg)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the KoiCheat probe package")
    parser.add_argument("--out", default="dist/probe.koi", help="output .koi path")
    args = parser.parse_args(argv)
    path = make_probe(Path(args.out))
    print(f"wrote {path} ({path.stat().st_size} B)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

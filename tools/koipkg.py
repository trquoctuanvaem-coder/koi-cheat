#!/usr/bin/env python3
"""KoiCheat payload package (.koi) reader/writer.

Format (little-endian):
    magic     8 bytes   b"KOIPKG1\\0"
    version   u32       1
    mlen      u32       len(manifest JSON, UTF-8)
    manifest  bytes     JSON
    blobs     ...       file contents in manifest["files"] order
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path
from typing import Any

MAGIC = b"KOIPKG1\x00"
FORMAT_VERSION = 1
HEADER = struct.Struct("<8sII")


class KoiPackageError(ValueError):
    pass


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def is_safe_relpath(path: str) -> bool:
    """Relative to the game data container; no absolute paths, no traversal."""
    if not path or path.startswith("/") or "\\" in path or "\x00" in path:
        return False
    parts = path.split("/")
    return all(part not in ("", ".", "..") for part in parts)


def build_package(manifest: dict[str, Any], blobs: list[bytes]) -> bytes:
    """Validate and serialize a package."""
    files = manifest.get("files")
    if not isinstance(files, list):
        raise KoiPackageError("manifest.files must be a list")
    if len(files) != len(blobs):
        raise KoiPackageError("blobs count != manifest.files count")

    for entry, blob in zip(files, blobs):
        if not isinstance(entry, dict):
            raise KoiPackageError("file entry must be an object")
        path = entry.get("path", "")
        if not is_safe_relpath(path):
            raise KoiPackageError(f"unsafe path: {path!r}")
        if entry.get("mode") not in ("replace", "add"):
            raise KoiPackageError(f"unsupported mode for {path}: {entry.get('mode')!r}")
        if entry.get("size") != len(blob):
            raise KoiPackageError(f"size mismatch for {path}")
        if entry.get("sha256") != sha256_hex(blob):
            raise KoiPackageError(f"sha256 mismatch for {path}")

    manifest = {"formatVersion": FORMAT_VERSION, **manifest}
    raw = json.dumps(manifest, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    out = bytearray(HEADER.pack(MAGIC, FORMAT_VERSION, len(raw)))
    out += raw
    for blob in blobs:
        out += blob
    return bytes(out)


def parse_package(data: bytes) -> tuple[dict[str, Any], list[bytes]]:
    """Parse and fully verify a package. Returns (manifest, blobs)."""
    if len(data) < HEADER.size:
        raise KoiPackageError("truncated header")
    magic, version, mlen = HEADER.unpack_from(data, 0)
    if magic != MAGIC:
        raise KoiPackageError("bad magic (expected KOIPKG1)")
    if version != FORMAT_VERSION:
        raise KoiPackageError(f"unsupported format version {version}")
    if HEADER.size + mlen > len(data):
        raise KoiPackageError("truncated manifest")
    try:
        manifest = json.loads(data[HEADER.size:HEADER.size + mlen].decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise KoiPackageError(f"bad manifest JSON: {exc}") from exc
    if not isinstance(manifest, dict) or not isinstance(manifest.get("files"), list):
        raise KoiPackageError("manifest missing files list")
    if manifest.get("formatVersion") != FORMAT_VERSION:
        raise KoiPackageError("manifest formatVersion mismatch")

    offset = HEADER.size + mlen
    blobs: list[bytes] = []
    for entry in manifest["files"]:
        path = entry.get("path", "")
        if not is_safe_relpath(path):
            raise KoiPackageError(f"unsafe path: {path!r}")
        size = entry.get("size")
        if not isinstance(size, int) or size < 0:
            raise KoiPackageError(f"bad size for {path}")
        end = offset + size
        if end > len(data):
            raise KoiPackageError(f"truncated blob for {path}")
        blob = data[offset:end]
        if sha256_hex(blob) != entry.get("sha256"):
            raise KoiPackageError(f"sha256 mismatch for {path}")
        blobs.append(blob)
        offset = end
    if offset != len(data):
        raise KoiPackageError(f"trailing bytes: {len(data) - offset}")
    return manifest, blobs


def _cmd_info(args: argparse.Namespace) -> int:
    data = Path(args.package).read_bytes()
    manifest, blobs = parse_package(data)
    print(f"file: {args.package}")
    print(f"id: {manifest.get('id')}  name: {manifest.get('name')}  version: {manifest.get('version')}")
    print(f"author: {manifest.get('author')}  createdAt: {manifest.get('createdAt')}")
    print(f"note: {manifest.get('note')}")
    print(f"files: {len(manifest['files'])}")
    for entry, blob in zip(manifest["files"], blobs):
        print(f"  [{entry['mode']}] {entry['path']}  {len(blob)} B  {entry['sha256'][:16]}…")
    print("OK")
    return 0


def _cmd_verify(args: argparse.Namespace) -> int:
    data = Path(args.package).read_bytes()
    parse_package(data)
    print(f"OK: {args.package} ({len(data)} B, sha256 {sha256_hex(data)})")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="KoiCheat .koi package tool")
    sub = parser.add_subparsers(dest="command", required=True)
    info = sub.add_parser("info", help="inspect a package")
    info.add_argument("package")
    info.set_defaults(func=_cmd_info)
    verify = sub.add_parser("verify", help="verify checksums")
    verify.add_argument("package")
    verify.set_defaults(func=_cmd_verify)
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (OSError, KoiPackageError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

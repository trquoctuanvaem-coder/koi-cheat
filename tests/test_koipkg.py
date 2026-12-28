"""Unit tests for the .koi package format."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from koipkg import (  # noqa: E402
    KoiPackageError,
    build_package,
    parse_package,
    sha256_hex,
)


def make_manifest(blobs: list[bytes], paths: list[str] | None = None) -> dict:
    paths = paths or [f"Documents/KoiCheat/f{i}.bin" for i in range(len(blobs))]
    return {
        "id": "test-1",
        "name": "Test",
        "version": "1.0.0",
        "author": "koi",
        "note": "",
        "createdAt": "2026-12-27T00:00:00Z",
        "files": [
            {"path": p, "mode": "replace", "size": len(b), "sha256": sha256_hex(b)}
            for p, b in zip(paths, blobs)
        ],
    }


class KoiPackageTests(unittest.TestCase):
    def test_roundtrip(self) -> None:
        blobs = [b"hello koi", bytes(range(256)) * 4]
        manifest = make_manifest(blobs)
        raw = build_package(manifest, blobs)
        parsed, parsed_blobs = parse_package(raw)
        self.assertEqual(parsed["id"], "test-1")
        self.assertEqual(parsed_blobs, blobs)

    def test_magic_is_koipkg1(self) -> None:
        raw = build_package(make_manifest([b"x"]), [b"x"])
        self.assertEqual(raw[:8], b"KOIPKG1\x00")

    def test_bad_magic(self) -> None:
        raw = bytearray(build_package(make_manifest([b"x"]), [b"x"]))
        raw[0] = ord("X")
        with self.assertRaises(KoiPackageError):
            parse_package(bytes(raw))

    def test_checksum_mismatch(self) -> None:
        raw = bytearray(build_package(make_manifest([b"abc"]), [b"abc"]))
        raw[-1] ^= 0xFF
        with self.assertRaises(KoiPackageError):
            parse_package(bytes(raw))

    def test_trailing_garbage(self) -> None:
        raw = build_package(make_manifest([b"abc"]), [b"abc"]) + b"junk"
        with self.assertRaises(KoiPackageError):
            parse_package(raw)

    def test_rejects_traversal(self) -> None:
        with self.assertRaises(KoiPackageError):
            build_package(make_manifest([b"x"], ["../escape.txt"]), [b"x"])
        with self.assertRaises(KoiPackageError):
            build_package(make_manifest([b"x"], ["/abs/path"]), [b"x"])
        with self.assertRaises(KoiPackageError):
            build_package(make_manifest([b"x"], ["Documents/../../etc/x"]), [b"x"])

    def test_empty_package(self) -> None:
        raw = build_package(make_manifest([]), [])
        manifest, blobs = parse_package(raw)
        self.assertEqual(blobs, [])
        self.assertEqual(manifest["files"], [])


if __name__ == "__main__":
    unittest.main()

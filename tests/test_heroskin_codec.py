"""Tests for the HeroSkin wrapper codec."""
from __future__ import annotations

import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from heroskin_codec import (  # noqa: E402
    AES_WRAP_MAGIC,
    BASE_KEY,
    IFIX_MAGIC,
    decrypt,
    derive_key,
    encrypt,
    java_hash32,
)


class HeroSkinCodecTests(unittest.TestCase):
    def test_key_derivation(self) -> None:
        self.assertEqual(java_hash32("HeroSkin_1"), java_hash32("HeroSkin_1"))
        self.assertEqual(len(derive_key("HeroSkin_1")), 16)
        self.assertEqual(len(BASE_KEY), 16)

    def test_roundtrip(self) -> None:
        plain = struct.pack("<Q", IFIX_MAGIC) + b"ifake-IFix-payload" * 8
        for stem in ("HeroSkin_1", "HeroSkin_2", "HeroSkin_99"):
            blob = encrypt(plain, stem)
            magic, length = struct.unpack_from("<II", blob, 0)
            self.assertEqual(magic, AES_WRAP_MAGIC)
            self.assertEqual(length, len(plain))
            self.assertEqual((len(blob) - 8) % 16, 0)
            self.assertEqual(decrypt(blob, stem), plain)

    def test_wrong_stem_fails_length_check(self) -> None:
        plain = b"A" * 32
        blob = encrypt(plain, "HeroSkin_1")
        # A wrong stem yields random padding -> either unpadding fails or length differs.
        with self.assertRaises(Exception):
            decrypt(blob, "HeroSkin_2")


if __name__ == "__main__":
    unittest.main()

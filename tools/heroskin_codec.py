#!/usr/bin/env python3
"""Codec for Liên Quân "Thanos/HeroSkin_N.bytes" resource files.

These files are InjectFix hotfix binaries inside an AES wrapper:

    off 0  u32 LE  magic = 0x00674A22
    off 4  u32 LE  plaintext length
    off 8  ...     AES-128-CBC (zero IV, PKCS7 padded) ciphertext

Key derivation (per file stem, e.g. "HeroSkin_1"):

    h = java_hash32(stem.upper())          # standard 31*h + c, u32 wrap
    key = (LE32(h) repeated 4 times) XOR BASE_KEY

Plaintext begins with the InjectFix magic 0x1FD45F460E2CDBD0.

Usage:
    python tools/heroskin_codec.py info    path/HeroSkin_1.bytes
    python tools/heroskin_codec.py decrypt path/HeroSkin_1.bytes out.bin
    python tools/heroskin_codec.py encrypt path/plain.bin out/HeroSkin_1.bytes --stem HeroSkin_1
"""
from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

AES_WRAP_MAGIC = 0x00674A22
IFIX_MAGIC = 0x1FD45F460E2CDBD0
BASE_KEY = bytes.fromhex("9964b1b06b038d7fb77db6a754908b73")


def java_hash32(text: str) -> int:
    h = 0
    for ch in text:
        h = (h * 31 + ord(ch)) & 0xFFFFFFFF
    return h


def derive_key(stem: str) -> bytes:
    repeated = struct.pack("<I", java_hash32(stem.upper())) * 4
    return bytes(a ^ b for a, b in zip(repeated, BASE_KEY))


def _cipher():
    from cryptography.hazmat.primitives import padding as sym_padding
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    return sym_padding, Cipher, algorithms, modes


def decrypt(blob: bytes, stem: str) -> bytes:
    if len(blob) < 16 or (len(blob) - 8) % 16 != 0:
        raise ValueError("blob too short or not block-aligned")
    magic, length = struct.unpack_from("<II", blob, 0)
    if magic != AES_WRAP_MAGIC:
        raise ValueError(f"bad wrapper magic: 0x{magic:08x}")
    sym_padding, Cipher, algorithms, modes = _cipher()
    dec = Cipher(algorithms.AES(derive_key(stem)), modes.CBC(b"\x00" * 16)).decryptor()
    padded = dec.update(blob[8:]) + dec.finalize()
    unpadder = sym_padding.PKCS7(128).unpadder()
    plain = unpadder.update(padded) + unpadder.finalize()
    if len(plain) != length:
        raise ValueError(f"length mismatch: {len(plain)} != {length}")
    return plain


def encrypt(plain: bytes, stem: str) -> bytes:
    sym_padding, Cipher, algorithms, modes = _cipher()
    padder = sym_padding.PKCS7(128).padder()
    padded = padder.update(plain) + padder.finalize()
    enc = Cipher(algorithms.AES(derive_key(stem)), modes.CBC(b"\x00" * 16)).encryptor()
    ciphertext = enc.update(padded) + enc.finalize()
    return struct.pack("<II", AES_WRAP_MAGIC, len(plain)) + ciphertext


def _cmd_info(args: argparse.Namespace) -> int:
    blob = Path(args.path).read_bytes()
    magic, length = struct.unpack_from("<II", blob, 0)
    print(f"file: {args.path}")
    print(f"size: {len(blob)}  wrapper magic: 0x{magic:08x}  plain len: {length}")
    stem = args.stem or Path(args.path).stem
    try:
        plain = decrypt(blob, stem)
    except Exception as exc:  # noqa: BLE001
        print(f"decrypt failed (stem={stem!r}): {exc}")
        return 1
    head = plain[:8]
    if len(plain) >= 8:
        inner = struct.unpack_from("<Q", plain, 0)[0]
        print(f"injfix magic: 0x{inner:016x}  {'OK' if inner == IFIX_MAGIC else 'MISMATCH'}")
        print(f"head text: {plain[8:40]!r}")
    return 0


def _cmd_decrypt(args: argparse.Namespace) -> int:
    blob = Path(args.path).read_bytes()
    plain = decrypt(blob, args.stem or Path(args.path).stem)
    Path(args.out).write_bytes(plain)
    print(f"ok: {args.out} ({len(plain)} B)")
    return 0


def _cmd_encrypt(args: argparse.Namespace) -> int:
    if not args.stem:
        print("--stem is required for encrypt (e.g. HeroSkin_1)", file=sys.stderr)
        return 2
    plain = Path(args.path).read_bytes()
    blob = encrypt(plain, args.stem)
    Path(args.out).write_bytes(blob)
    print(f"ok: {args.out} ({len(blob)} B)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="HeroSkin .bytes AES wrapper codec")
    sub = parser.add_subparsers(dest="command", required=True)

    info = sub.add_parser("info")
    info.add_argument("path")
    info.add_argument("--stem", default=None)
    info.set_defaults(func=_cmd_info)

    dec = sub.add_parser("decrypt")
    dec.add_argument("path")
    dec.add_argument("out")
    dec.add_argument("--stem", default=None)
    dec.set_defaults(func=_cmd_decrypt)

    enc = sub.add_parser("encrypt")
    enc.add_argument("path")
    enc.add_argument("out")
    enc.add_argument("--stem", required=True)
    enc.set_defaults(func=_cmd_encrypt)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())

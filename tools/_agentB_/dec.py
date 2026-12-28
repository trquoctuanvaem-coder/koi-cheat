#!/usr/bin/env python3
"""Decode game resource wrapper: 4-byte magic 0xef004a22 (zstd+dict) or 0x00674a22 (AES-CBC, stem key), u32 plain len, payload.
Usage: python dec.py in out [stem]
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import heroskin_codec as hc

TMP = Path(__file__).resolve().parent / 'tmp'
_DICT = None


def get_dict():
    global _DICT
    if _DICT is None:
        import zstandard as zstd
        _DICT = zstd.ZstdCompressionDict((TMP / 'bytesDict.plain').read_bytes())
    return _DICT


def decode(raw: bytes, stem: str) -> bytes:
    import zstandard as zstd
    if raw[:4] == b'MSES':
        return raw
    if len(raw) >= 8 and raw[:2] == b'"J':
        magic, n = struct.unpack_from('<II', raw, 0)
        if magic == 0x00674A22:
            return hc.decrypt(raw, stem)
        if magic == 0xEF004A22:
            dec = zstd.ZstdDecompressor(dict_data=get_dict())
            return dec.decompress(raw[8:], max_output_size=n)
        raise ValueError(f'unknown wrapper magic 0x{magic:08x}')
    raise ValueError(f'unknown magic {raw[:8].hex()}')


if __name__ == '__main__':
    src = Path(sys.argv[1]); dst = Path(sys.argv[2])
    stem = sys.argv[3] if len(sys.argv) > 3 else src.stem
    out = decode(src.read_bytes(), stem)
    dst.write_bytes(out)
    print('ok', dst, len(out), out[:32])

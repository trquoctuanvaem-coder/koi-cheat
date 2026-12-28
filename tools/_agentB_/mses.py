#!/usr/bin/env python3
"""MSES databin reader (decrypted Config/Databin .bytes format v7)."""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import heroskin_codec as hc


def decrypt_databin(raw: bytes, stem: str) -> bytes:
    if raw[:4] == b'MSES':
        return raw
    if raw[:4] == b'"J\x00\xef' or raw[:4] == b'"J\x00g':
        pass
    if raw[:3] == b'"J\x00':
        tag = raw[3]
        if tag == 0x67:
            return hc.decrypt(raw, stem)
        if tag == 0xef:
            import zstandard as zstd
            blen = struct.unpack_from('<I', raw, 4)[0]
            dict_bytes = (Path(__file__).parent / 'tmp' / 'bytesDict.plain').read_bytes()
            zd = zstd.ZstdCompressionDict(dict_bytes)
            return zstd.ZstdDecompressor(dict_data=zd).decompress(raw[8:], max_output_size=blen)
    raise ValueError(f'unknown header {raw[:8].hex()}')


def parse_mses(d: bytes):
    assert d[:4] == b'MSES', d[:8]
    ver, h8, hC = struct.unpack_from('<III', d, 4)
    row_count = hC
    off = struct.unpack_from('<I', d, 0x84)[0]
    rows = []
    for i in range(row_count):
        if off + 12 > len(d):
            raise ValueError(f'truncated header of row {i} at {off}')
        size, key, slen = struct.unpack_from('<III', d, off)
        end = off + 4 + size
        s = d[off + 12:off + 12 + slen]
        tail = d[off + 12 + slen:end]
        rows.append((key, s, tail))
        off = end
    return dict(version=ver, h8=h8, count=row_count, md5=d[0x60:0x80].decode('ascii', 'replace'), rows=rows, end=off, total=len(d))


if __name__ == '__main__':
    p = Path(sys.argv[1])
    d = decrypt_databin(p.read_bytes(), p.stem)
    info = parse_mses(d)
    print({k: v for k, v in info.items() if k != 'rows'}, 'end', info['end'], 'total', info['total'])
    for i, (key, s, tail) in enumerate(info['rows'][:int(sys.argv[2]) if len(sys.argv) > 2 else 15]):
        print(i, key, hex(key), s[:60], len(tail), tail[:64].hex())

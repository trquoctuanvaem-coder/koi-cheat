#!/usr/bin/env python3
"""Parser for the game's Lua 5.3-derived bytecode (128-byte signature prefix,
custom header format byte 1, one-byte/varint string lengths, opcode table remapped).

We parse the container structure and constants/debug info; instruction words are
kept raw (opcode mapping is remapped in this build).
"""
import struct
import sys
from pathlib import Path

MAGIC = b'\x1bLuaS'


class R:
    def __init__(self, b):
        self.b = b
        self.o = 0

    def u8(self):
        v = self.b[self.o]
        self.o += 1
        return v

    def u32(self):
        v = struct.unpack_from('<I', self.b, self.o)[0]
        self.o += 4
        return v

    def u64(self):
        v = struct.unpack_from('<Q', self.b, self.o)[0]
        self.o += 8
        return v

    def f64(self):
        v = struct.unpack_from('<d', self.b, self.o)[0]
        self.o += 8
        return v

    def n(self, k):
        v = self.b[self.o:self.o + k]
        self.o += k
        return v

    def size(self):
        b0 = self.u8()
        if b0 < 0xFF:
            return b0
        # 0xff marker + u32 size for long strings
        return self.u32()

    def string(self):
        # size byte = len + 1; only len bytes are stored (no terminator)
        n = self.size()
        if n == 0:
            return b''
        return self.n(n - 1)


def parse_proto(r):
    src_flag = r.u8()
    if src_flag == 0:
        source = None
    elif src_flag == 1:
        source = r.string()
    else:
        raise ValueError(f'bad source flag {src_flag} at {r.o-1}')
    linedefined = r.u32()
    lastlinedefined = r.u32()
    numparams = r.u8()
    is_vararg = r.u8()
    maxstacksize = r.u8()
    ncode = r.u32()
    code = list(struct.unpack_from(f'<{ncode}I', r.b, r.o))
    r.o += 4 * ncode
    nconst = r.u32()
    consts = []
    for _ in range(nconst):
        t = r.u8()
        if t == 0:
            consts.append(('nil', None))
        elif t == 1:
            consts.append(('bool', r.u8()))
        elif t == 3:
            consts.append(('flt', r.f64()))
        elif t == 0x13:
            consts.append(('int', r.u64()))
        elif t == 4 or t == 0x14:
            consts.append(('str', r.string()))
        else:
            raise ValueError(f'bad const type 0x{t:02x} at {r.o-1} in proto line {linedefined}')
    nup = r.u32()
    ups = [r.n(2) for _ in range(nup)]
    nproto = r.u32()
    protos = [parse_proto(r) for _ in range(nproto)]
    # debug: lineinfo entries are 4-byte ints; no abslineinfo block
    nline = r.u32()
    lineinfo = list(struct.unpack_from(f'<{nline}I', r.b, r.o))
    r.o += 4 * nline
    absline = []
    nloc = r.u32()
    locvars = []
    for _ in range(nloc):
        s = r.string()
        a = r.u32()
        b = r.u32()
        locvars.append((s, a, b))
    nupn = r.u32()
    upnames = [r.string() for _ in range(nupn)]
    return dict(source=source, linedefined=linedefined, lastlinedefined=lastlinedefined,
                numparams=numparams, is_vararg=is_vararg, maxstacksize=maxstacksize,
                code=code, consts=consts, upvalues=ups, protos=protos,
                lineinfo=lineinfo, absline=absline, locvars=locvars, upnames=upnames)


def parse_chunk(blob):
    i = blob.find(MAGIC)
    if i < 0:
        raise ValueError('no Lua 5.3 bytecode signature')
    # header = 32 bytes after the magic start
    r = R(blob[i + 32:])
    root = parse_proto(r)
    return root, i, r.o, len(blob) - (i + 32)


def walk(p, depth=0, path='main'):
    yield path, p, depth
    for n, c in enumerate(p['protos']):
        yield from walk(c, depth + 1, f'{path}.{n}')


def main():
    if len(sys.argv) < 2:
        print('usage: lua53.py <file.lua.bytes | decrypted.bin> [--consts]')
        return
    blob = Path(sys.argv[1]).read_bytes()
    try:
        root, i, used, total = parse_chunk(blob)
    except Exception as e:
        print('FAIL', sys.argv[1], e)
        return
    print(f'OK prefix={i} parsed={used}/{total} protos={sum(1 for _ in walk(root))}')
    if '--consts' in sys.argv:
        for path, p, d in walk(root):
            strs = [c[1].decode('utf-8', 'replace') for c in p['consts'] if c[0] == 'str']
            ups = [u.decode('utf-8', 'replace') for u in p['upnames']]
            print(f'{"  "*d}{path} lines {p["linedefined"]}-{p["lastlinedefined"]} ncode={len(p["code"])} ups={ups} consts={strs[:20]}')


if __name__ == '__main__':
    main()

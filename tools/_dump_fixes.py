#!/usr/bin/env python3
"""Compact annotated dump of selected fixes from an IFix plain binary."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import ifix_codec as ic
import ifix_asm

REV = {v: k for k, v in ifix_asm.OPINDEX.items()}


def tn(b, i):
    if isinstance(i, int) and 0 <= i < len(b.extern_types):
        return b.extern_types[i].split(',')[0].strip()
    return str(i)


def short(b, i):
    return tn(b, i).split('.')[-1]


def dump(b, idx, out):
    fi = b.fix_infos[idx]
    ins = b.methods[fi.method_id].insns
    print('=== fix', idx, short(b, fi.sig.decl_type) + '.' + fi.sig.name,
          'params', [short(b, p) for p in fi.sig.params], 'len', len(ins), file=out)
    for k, (c, a) in enumerate(ins):
        op = REV.get(c)
        note = ''
        if op == 'Ldstr':
            note = ' ; ' + repr(b.intern_strings[a])
        elif op == 'CallExtern':
            n = a >> 16
            e = a & 0xffff
            if e < len(b.extern_methods):
                em = b.extern_methods[e]
                ps = ','.join(short(b, p) for p in em.params)
                note = f' ; {n}|{short(b, em.decl_type)}::{em.name}({ps})'
        elif op in ('Ldfld', 'Stfld', 'Ldflda', 'Ldsfld', 'Stsfld'):
            if a < len(b.fields):
                f = b.fields[a]
                note = f' ; {short(b, f.decl_type)}::{f.name}'
        elif op == 'Call':
            note = f' ; VM#{a}'
        elif op in ('Ldc_I4', 'Ldc_R4'):
            note = f' ; val={a}'
        elif op in ('Newobj', 'Initobj', 'Castclass', 'Isinst', 'Box'):
            note = f' ; {short(b, a)}'
        print(f'{k:04d} {str(op):14s} {a:8d}{note}', file=out)


if __name__ == '__main__':
    b = ic.parse(Path(sys.argv[1]).read_bytes())
    idxs = [int(x) for x in sys.argv[2].split(',')]
    for i in idxs:
        dump(b, i, sys.stdout)

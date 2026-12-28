#!/usr/bin/env python3
"""Annotated disasm of IFix plain binary methods."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import ifix_codec as ic
import ifix_asm

REV = {v: k for k, v in ifix_asm.OPINDEX.items()}

def tname(b, i):
    try: return b.extern_types[i].split(',')[0]
    except Exception: return f'?{i}'

def dump(b, mid, out=print):
    m = b.methods[mid]
    out(f'; method #{mid}: {len(m.insns)} insns')
    for i, (code, arg) in enumerate(m.insns):
        op = REV.get(code, f'?{code}')
        note = ''
        if op == 'CallExtern':
            narg = arg >> 16; ext = arg & 0xffff
            if ext < len(b.extern_methods):
                em = b.extern_methods[ext]
                ps = ','.join(tname(b, p) for p in em.params)
                note = f'; ext#{ext} narg={narg} {tname(b, em.decl_type)}::{em.name}({ps})'
            else:
                note = f'; ext#{ext}'
        elif op == 'Call':
            note = f'; vm#{arg}'
        elif op in ('Ldfld', 'Stfld', 'Ldflda', 'Ldsfld', 'Stsfld'):
            if arg < len(b.fields):
                f = b.fields[arg]
                note = f'; field#{arg} {tname(b, f.decl_type)}::{f.name} new={f.is_new}'
        elif op == 'Ldstr':
            if arg < len(b.intern_strings):
                note = f'; str#{arg} {b.intern_strings[arg]!r}'
        elif op in ('Newobj', 'Initobj', 'Newarr', 'Box', 'Castclass', 'Isinst', 'Ldftn', 'Ldvirtftn'):
            if op in ('Newobj', 'Ldftn'):
                # for Newobj operand might be ext method
                if op == 'Newobj' and arg < len(b.extern_methods):
                    em = b.extern_methods[arg]
                    note = f'; ctor ext#{arg} {tname(b, em.decl_type)}::{em.name}'
                else:
                    note = f'; {arg} {tname(b, arg)}'
            else:
                note = f'; {arg} {tname(b, arg)}'
        out(f'{i:04d}: {op:16s} {arg:<8d} {note}')

if __name__ == '__main__':
    fn = sys.argv[1]
    b = ic.parse(Path(fn).read_bytes())
    for a in sys.argv[2:]:
        if a.startswith('m'):
            for part in a[1:].split(','):
                dump(b, int(part))
        elif a.startswith('fix'):
            for part in a[3:].split(','):
                fi = int(part.lstrip('fix'))
                f = b.fix_infos[fi]
                m = f.sig
                print(f'=== FIX {fi} -> vm {f.method_id} {tname(b,m.decl_type)}::{m.name} params={[tname(b,p) for p in m.params]}')
                dump(b, f.method_id)

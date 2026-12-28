import sys
sys.path.insert(0, 'tools')
import metadata_parser as mp
m = mp.Metadata(mp.DEFAULT_META)
target = 6927
for t in m.types:
    for fi, fname, ftype, ftok in m.fields_of(t):
        if ftype == target:
            print('FIELD', t.index, t.fullname, '::', fname, 'static?', ftok)
    for md in m.methods_of(t):
        if md.return_type == target:
            ps = ', '.join(p[1] for p in m.params_of(md))
            print('METHOD', t.index, t.fullname, '::', md.name + '(' + ps + ') flags', hex(md.flags))

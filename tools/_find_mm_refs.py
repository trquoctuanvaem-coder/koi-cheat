import sys
sys.path.insert(0, 'tools')
import metadata_parser as mp
m = mp.Metadata(mp.DEFAULT_META)
for target in (49604, 7061):
    print('=== target', target)
    for t in m.types:
        for fi, fname, ftype, ftok in m.fields_of(t):
            if ftype == target:
                print('FIELD', t.index, t.fullname, '::', fname)
        for md in m.methods_of(t):
            if md.return_type == target:
                print('METHOD', t.index, t.fullname, '::', md.name, hex(md.flags))

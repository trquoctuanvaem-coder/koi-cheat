import sys
from pathlib import Path

path = sys.argv[1]
keys = sys.argv[2].split(',')
for i, l in enumerate(Path(path).read_text(encoding='utf-8').splitlines(), 1):
    if any(k in l for k in keys):
        print(i, l[:190])

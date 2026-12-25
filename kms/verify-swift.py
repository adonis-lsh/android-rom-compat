from pathlib import Path
import hashlib
for line in Path('logs/gfx-swift.txt').read_text().splitlines():
    digest,url=line.split()
    lib=Path('cache/gfx/egl')/url.split('%23')[-1]
    if hashlib.sha256(lib.read_bytes()).hexdigest()!=digest:raise ValueError(lib)

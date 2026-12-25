"""Bind a saved screenshot to one complete HWC scanout by its RGB pixel hash."""
from pathlib import Path
from PIL import Image
import hashlib,sys,re
p=Path(sys.argv[1])
e=Path(sys.argv[2])
im=Image.open(p)
digest=hashlib.sha256(im.convert("RGBA").tobytes()).hexdigest()
print(p.name,im.size,"opaque RGBA",digest)
for record in e.read_text().splitlines():
    if re.match(r'^\d+ \d+ '+digest+r' ',record):
        print("Frame matched",record)
        break
else:sys.exit("No opaque match. Display RGB conversion may have dropped a nonopaque alpha channel.")

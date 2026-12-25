"""Bind a saved screenshot to one complete HWC scanout by its RGB pixel hash."""
from pathlib import Path
from PIL import Image
import hashlib,sys,re
p=Path(sys.argv[1])
e=Path(sys.argv[2])
im=Image.open(p)
digest=hashlib.sha256(im.convert("RGBA").tobytes()).hexdigest()
print(p.name,im.size,"opaque RGBA",digest)
records=e.read_text().splitlines()
for record in records:
    if re.match(r'^\d+ \d+ '+digest+r' ',record):
        print("Frame matched",record)
        break
else:
    rgb=hashlib.sha256(im.convert("RGB").tobytes()).hexdigest()
    for record in records:
        if re.match(r'^\d+ \d+ [0-9a-f]{64} ',record) and record.endswith(" rgb="+rgb):
            print("RGB matched, alpha unverified",record)
            break
    else:sys.exit("No matching opaque RGBA or saved RGB digest.")

"""Single click on the reviewed Settings screen on a new offline lab panel."""
from pathlib import Path
from PIL import Image
import os, re, sys, time, hashlib, stat
d=Path(sys.argv[1])
if not re.fullmatch('/dev/shm/panel[.][a-zA-Z0-9]+',str(d)) or d.is_symlink() or d.stat().st_uid!=os.getuid():
    raise ValueError('Lab panel required')
ref=Image.open('logs/screens/settings.png').convert('RGB')
if hashlib.sha256(ref.convert('RGBA').tobytes()).hexdigest()!='b321d97ca8fce2db0710e987fca12eb520832b88de0cddac84861e308cfc50c3':
    raise ValueError('Unreviewed reference')
def compare(im):
    # Skip only the clock in the status bar.
    return im.size==ref.size and all(im.crop(box).tobytes()==ref.crop(box).tobytes()
        for box in [(0,40,960,600),(125,0,960,40)])
last=None
end=time.monotonic()+710
while time.monotonic()<end:
    time.sleep(.15)
    screen=d/'screen.png'
    if not screen.exists() or not (d/'tap').exists():continue
    stamp=screen.stat().st_mtime_ns
    if stamp==last:continue
    last=stamp
    if abs(time.time_ns()-stamp)>2_000_000_000:continue
    im=Image.open(screen).convert('RGB')
    if not compare(im):continue
    if (d/'input').read_text().strip()!='Touch online' or not stat.S_ISFIFO((d/'tap').lstat().st_mode):
        raise ValueError('Not an unused panel')
    if screen.stat().st_mtime_ns!=stamp:continue
    with (d/'selection').open('x') as log:
        print(time.time(),'matched Settings except clock, sending 125 297',file=log,flush=True)
        fd=os.open(d/'tap',os.O_WRONLY|os.O_NONBLOCK)
        os.write(fd,b'125 297\n')
        os.close(fd)
    im.save(d/'before.png')
    print((d/'selection').read_text())
    break
else:sys.exit('Menu did not match, no tap')

"""Collect synthetic display frames over a dedicated, local output-only QEMU port."""
import socket,sys,hashlib,time
from pathlib import Path
from PIL import Image
d=Path(sys.argv[1])
w,h=map(int,sys.argv[2:4])
s=socket.socket(socket.AF_UNIX)
s.bind(str(d/'panel'))
s.listen(1)
c,_=s.accept()
print("Display connected",flush=True)
f=c.makefile('rb')
last=None
index=0
while True:
    magic=f.read(8)
    if not magic:break
    if magic==b'X10A-ONL':
        assert f.read(4)==b'INE\n'
        print('HWC online',flush=True)
        continue
    if magic.startswith(b'CALLS'):
        print('HWC call mask',int(magic[5:]),flush=True)
        continue
    if magic.startswith(b'STAGE'):
        print('Output state',int(magic[5:]),flush=True)
        continue
    if magic!=b'X10ARGBA':raise ValueError(magic)
    data=f.read(w*h*4)
    if len(data)!=w*h*4:break
    sha=hashlib.sha256(data).hexdigest()
    if sha==last:continue
    last=sha
    index+=1
    screen=Image.frombytes('RGBA',(w,h),data).convert('RGB')
    screen.save(d/'next.png',compress_level=1)
    (d/'next.png').replace(d/'screen.png')
    if index%5==1:screen.resize((w*2//5,h*2//5)).save(d/f'view-{(index//5)%24}.png')
    print(int(time.time()),index,sha,screen.getbbox(),"rgb="+hashlib.sha256(screen.tobytes()).hexdigest(),flush=True)

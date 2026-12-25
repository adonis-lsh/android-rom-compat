"""Private local QEMU board touch connector. No automatic actions."""
import os,socket,struct,sys
from pathlib import Path
d=Path(sys.argv[1])
w,h=map(int,sys.argv[2:4])
s=socket.socket(socket.AF_UNIX)
s.bind(str(d/'wire'))
s.listen(1)
c,_=s.accept()
f=c.makefile('rb')
if f.readline()!=b'READY\n':sys.exit('No touch device')
print('Touch online',flush=True)
os.mkfifo(d/'tap',0o600)
with os.fdopen(os.open(d/'tap',os.O_RDWR),'r') as pipe:
    for line in pipe:
        x,y=map(int,line.split())
        if not (0<=x<w and 0<=y<h):raise ValueError('Panel range')
        c.sendall(struct.pack('<cHH',b'T',x,y))
        if f.readline()!=b'UP\n':sys.exit('No release event')
        print('Touch released',x,y,flush=True)

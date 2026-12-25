import sys
import socket,time,subprocess
from pathlib import Path
from PIL import Image
ppm=Path('cache/kms.ppm')
ppm.unlink(missing_ok=True)
exited=False
with subprocess.Popen(['bash','kms/run.sh',*sys.argv[1:]],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) as p:
    for line in p.stdout:
        print(line,end='',flush=True)
        if line.strip()=="frame exit=0":exited=True
        if line.startswith('FRAME_READY'):
            time.sleep(1)
            with socket.socket(socket.AF_UNIX) as s:
                s.settimeout(3)
                s.connect('cache/kms.sock')
                s.recv(4096)
                s.sendall(b'screendump cache/kms.ppm\n')
                time.sleep(.8)
    assert p.wait()==0
assert exited and ppm.is_file(), "guest failed or no scanout captured"
im=Image.open(ppm).convert('RGB')
assert im.size==(800,1280),im.size
im.save('cache/kms.png')
palette=[bytes.fromhex(x) for x in ('ef5350','ffca28','26a69a','4285f4')]
expected=b''.join(b'\xff'*3 if x<8 or x>=792 or y<8 or y>=1272 else palette[(x//200+y//320)%4] for y in range(1280) for x in range(800))
assert im.tobytes()==expected
print('PASS 800x1280: 1024000 RGB pixels match QEMU scanout')

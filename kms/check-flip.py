import sys
from pathlib import Path
import socket, subprocess, statistics, time
from PIL import Image
mode=sys.argv[1] if len(sys.argv)>1 else 'flip'
held=[]
ipc_pass=False
hwc_pass=False
if mode=='hwc-test':from scene_ref import reference
frames=[]
captures=[]
exited=False
with subprocess.Popen(['bash','kms/run.sh',mode],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) as p:
    for line in p.stdout:
        print(line,end='',flush=True)
        if line.strip()=='frame exit=0':exited=True
        if line.startswith('FLIP '):
            frames.append(tuple(map(int,line.split()[1:])))
        if line.startswith('HWC2 PASS presents=122 fences=122'):hwc_pass=True
        if line.startswith('IPC PASS pending=122 acquire=122 release=122 events=122'):ipc_pass=True
        hold=line.startswith('HELD ')
        if not hold and not line.startswith('CAPTURE '):continue
        i=int(line.split()[1])
        ppm=Path('cache/flip.ppm')
        ppm.unlink(missing_ok=True)
        time.sleep(.35)
        with socket.socket(socket.AF_UNIX) as s:
            s.settimeout(2)
            s.connect('cache/kms.sock')
            s.recv(4096)
            s.sendall(b'screendump cache/flip.ppm\n')
            for attempt in range(100):
                if ppm.exists() and ppm.stat().st_size>=800*1280*3+16:break
                time.sleep(.015)
            else:raise TimeoutError("incomplete scanout")
        im=Image.open(ppm).convert('RGB')
        back=bytes.fromhex('155e75' if i%2 else '352660')
        row=b''.join((bytes.fromhex('ffc857') if j==i%8 else back)*100 for j in range(8))
        assert im.size==(800,1280) and im.tobytes()==(reference(i) if mode=="hwc-test" else row*1280)
        (held if hold else captures).append(i)
        label='held' if hold else str(i)
        im.save(f'cache/{mode}-{label}.png')
        print('PIXELS PASS',label,flush=True)
    assert p.wait()==0 and exited
if mode=='ipc':assert held==[1] and ipc_pass
assert captures==[1,2,122]
if mode=="hwc-test":
    assert held==[1] and hwc_pass
    print("PASS HWC2 captures and held frame")
    sys.exit(0)
assert [x[0] for x in frames]==list(range(1,123))
assert frames[0][1]!=frames[1][1] and all(x[1]==frames[i%2][1] for i,x in enumerate(frames))
intervals=[y[4]-x[4] for x,y in zip(frames[2:],frames[3:])]
print('PASS flip events=122 subsequent=120 captures=',captures,'distinct DRM sequences=',len(set(x[2] for x in frames)))
print('guest callback intervals us min/median/max',min(intervals),statistics.median(intervals),max(intervals))

"""Verify the recorded offline X10A tap sequence. No device or network required."""
from pathlib import Path
from PIL import Image
from hashlib import sha256
import re

def require(condition, detail):
    if not condition:raise SystemExit('Evidence mismatch: '+detail)

def log(suffix):
    return Path('logs/noir-avd-later'+suffix+'.txt').read_text().splitlines()

require('init: PropSet [sys.boot_completed]=[1] Done' in log(''),'boot')
require(not any("Service 'zygote' " in s and 'signal 9' in s for s in log('')),'Zygote restart')
require(any('com.xiaomi.mico.settings/.bigscreen.BigSettingActivity' in s for s in log('-inspect')),'Settings')
print('Boot completed; stock Settings task recorded')
taps=[s.split() for s in log('-tap')]
require(log('-input')==['Touch online']+['Touch released '+x+' '+y for _,_,x,y in taps],'touch acknowledgments')
require([t[1:] for t in taps[-2:]]==[['settings','125','297'],['recheck','449','504']],'targets')
frames={}
for line in log('-display'):
    m=re.match(r'^(\d+) (\d+) ([a-f0-9]{64}) ',line)
    if m:frames[int(m[2])]=(int(m[1]),m[3])
for name,indices in [('settings',[73]),('checking',[75,77]),('recheck',[76,78])]:
    im=Image.open('logs/screens/later-'+name+'.png')
    digest=sha256(im.convert('RGBA').tobytes()).hexdigest()
    require(all(frames[i][1]==digest for i in indices),name)
    print(name,indices,digest)
for tap,i,j in [(taps[-2],73,75),(taps[-1],76,77)]:
    require(frames[i][0]<=int(tap[0])<=frames[j][0],'tap order')
    print('Tap',tap[2:],tap[0],'before frame',j)
def events(name):
    lines=log('-'+name)
    return lines[lines.index('RomUpdateEngineCallback.onStatusUpdate, status = 0'):]
before,first,end=map(events,['before','first','delta'])
require(before.count('handleCheckUpdate')==1 and 'MSG_CHECK_UPDATE will be sent after 0 ms' not in before,'background')
for a,b in [(before,first),(first,end)]:
    require(b[:len(a)]==a,'event continuity')
    chunk=b[len(a):]
    require(chunk[:2]==['MSG_CHECK_UPDATE will be sent after 0 ms','handleCheckUpdate'],'immediate check')
    require(chunk.count('UnknownHostException')==3 and chunk.count('null http response')==3,'offline result')
    print('Immediate check, 3 DNS failures, no HTTP result')
print('PASS offline UI evidence only. No release metadata or payload received.')

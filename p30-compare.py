"""Cross-check P30 sources, reconstructed V39 DTBO 6 and isolated linker logs."""
import hashlib
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

p = Path('cache/p30')
v = Path('cache/st03')
dts = p / 'ums9230-teclast-p30.dts'
assert dts.read_bytes() == (p / ('user-' + dts.name)).read_bytes()
print('P30 DTS SHA256', hashlib.sha256(dts.read_bytes()).hexdigest())
print('patch count', len(list(p.glob('*.patch'))))

def cells(node, key):
    out = subprocess.check_output(['fdtget', '-t', 'u', v/'board6.dtb', node, key])
    return list(map(int, out.split()))

gpu = dts.read_text().split('&gpu {')[1].split('&gpu_thermal')[0]
freq = list(map(int, re.findall(r'opp-hz = /bits/ 64 <(\d+)>;', gpu)))
stock = [x*1000 for x in cells('/soc/mm/gpu@23100000', 'operating-points')[::2]]
print('P30 / V39 GPU Hz', freq, stock, 'equal', freq == stock)

patch = next(p.glob('0001-*.patch')).read_text()
mode = re.search(r'\.clock = 76800,\s*\+\s*\.hdisplay = 800,.*?\.vtotal = \d+', patch, re.S)[0]
m = dict((k, int(val)) for k, val in re.findall(r'\.(\w+) = (\d+)', mode))
lcd = '/lcds/lcd_jd9365da_mipi_FM961_CF13/display-timings/timing0'
for board, clock in [('P30', m['clock']*1000), ('V39 CF13', cells(lcd,'clock-frequency')[0])]:
    totals = []
    for axis in 'hv':
        if board == 'P30':
            edges = [0]+[m[axis+s] for s in ('display','sync_start','sync_end','total')]
            parts = [b-a for a,b in zip(edges,edges[1:])]
        else:
            parts = [cells(lcd,axis+s)[0] for s in ('active','front-porch','sync-len','back-porch')]
        totals.append(sum(parts))
        print(board, axis, 'active/front/sync/back', parts)
    print(board, clock, 'Hz /', totals, '= %.3f Hz' % (clock/totals[0]/totals[1]))

ucm = (p/'user-HiFi.conf').read_text()
print('P30 PCM', sorted(set(re.findall(r'(\w+PCM) "([^"]+)"',ucm))))
pcm = ET.parse(v/'odm/etc/audio_pcm.xml')
for direction in ('playback','record'):
    print('V39', direction, pcm.find(direction+'/mm_normal').attrib)
route = ET.parse(v/'odm/etc/audio_route.xml')
print('V39 speaker', [x.get('name') for x in route.findall('./devices/speaker/on/ctl')])
pn = set(re.findall(r"name='([^']+)'",ucm))
vn = {x.get('name') for x in route.iter('ctl') if x.get('name')}
print('UCM vs route XML control counts',len(pn),len(vn),'exact overlap',sorted(pn & vn))
for obj in ['vendor_dlkm/lib/modules/mali_kbase.ko','vendor/lib64/egl/libGLES_mali.so']:
    data = subprocess.check_output(['strings',v/obj],text=True,errors='replace')
    print(obj,[s for s in data.splitlines() if re.match(r'^(version=|r\d\dp\d|/dev/mali)',s)][:6])
for variant in ('original','relr'):
    log = Path('logs/p30-'+variant+'.txt').read_text()
    assert 'BOARD DONE' in log
    for kind in ('CONTROL','TEST'):
        cases = re.findall('^'+kind+r' ([^\n]+)\n(.*?)^exit=(\d+)',log,re.M|re.S)
        print(variant,kind,'passed',sum(code=='0' for _,_,code in cases),'of',len(cases))
        for name,detail,code in cases:
            if code!='0': print(name,detail.strip()[:140])

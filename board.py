"""Reconstruct possible board trees from the supplied V39 vendor boot and DTBO."""
from pathlib import Path
from struct import unpack_from as u
import hashlib,subprocess as sp,re
p=Path('cache/st03')
b=(p/'vendor_boot.img').read_bytes()
o=(p/'dtbo_a_fixed.bin').read_bytes()
for x in (b,o): print('sha256',hashlib.sha256(x).hexdigest())
assert b[:8]==b'VNDRBOOT'
v,page,_,_,ram=u('<5I',b,8)
hdr,n=u('<II',b,2096)
start=((hdr+page-1)//page+(ram+page-1)//page)*page
dt=b[start:start+n]
print('vendor boot',v,'dtb offset',start,'size',n,'magic',dt[:8].hex())
base=p/'base.dtb'
if dt[:4]==bytes.fromhex("d7b7ab1e"):
    count,entry=u(">II",dt,16)
    assert count==1
    length,at=u(">II",dt,entry)
    dt=dt[at:at+length]
    print("base DTB bytes",length,"offset in table",at)
base.write_bytes(dt)
def dts(f):
    s=sp.check_output(['dtc','-q','-q','-I','dtb','-O','dts',f]).decode()
    f.with_suffix('.dts').write_text(s)
    return s
dts(base)
magic,size,hdr,step,count,off=u('>6I',o)
assert magic==0xd7b7ab1e
for i in range(count):
    length,at,board=u('>3I',o,off+i*step)
    overlay=p/f'{i}.dtbo'
    overlay.write_bytes(o[at:at+length])
    dest=p/f'board{i}.dtb'
    r=sp.run(['fdtoverlay','-i',base,'-o',dest,overlay],capture_output=True)
    if r.returncode:print(i,r.stderr.decode()[:140]);continue
    s=dts(dest)
    print(i,hex(board),re.findall('model = "([^"]+)',s)[:1],re.findall('gsl_name = "([^"]+)',s))
m=p/'vendor_dlkm/lib/modules'
loaded={x.replace('-','_').split('.')[0] for x in (m/'modules.load').read_text().splitlines()}
aliases=dict(re.findall(r'^alias of:N\*T\*C(\S+) (\S+)$',(m/'modules.alias').read_text(),re.M))
for f in [p/'vendor/build.prop',p/'odm/etc/build.prop']:
    for l in f.read_text().splitlines():
        if l.startswith(('ro.soc.','ro.board.platform=','ro.product.board=','ro.product.odm.model=','ro.vendor.wcn.hardware.product=')):print(l)
print('Candidate 6 only. Ancestor status is inherited. Alias and boot list are static evidence.')
s=(p/'board6.dts').read_text()
stack=[]
items=[]
for line in s.splitlines():
    line=line.strip()
    if line.endswith(' {'):
        stack.append([line[:-2],'okay',[]])
    elif line.startswith('status = '):
        stack[-1][1]=line.split('"')[1]
    elif line.startswith('compatible = '):
        stack[-1][2]=re.findall('"([^"]+)"',line)
    elif line=='};':
        items.append(list(stack))
        stack.pop()
for chain in items:
    name,status,compat=chain[-1]
    for c in compat:
        if not re.search('gsl|gpio-keys|sc2355|mali|sharkl6-backlight|sensor-|sensorhub|pdm|sc2730-audio|voice_wakeup|vibra|dpu|marlin|wcn_bt|sc27xx-fgu|sc2730-typec|qogirl6-gsp',c):continue
        driver=aliases.get(c,'-')
        print(name,c,'enabled-by-DT' if all(n[1] in ['okay','ok'] for n in chain) else 'unavailable',driver,'listed' if driver in loaded else '-')
for l in s.splitlines():
    if re.match(r'\s*(linux,code|gsl_name|max_[xy]|TP_MAX_[XY]|[xy]_reverse|xy_swap|sprd,max-brightness-level) = ',l):print(l.strip())
for f in [p/'vendor/usr/keylayout/gpio-keys.kl',Path('cache/tree/system/usr/keylayout/Generic.kl')]:
    print(f)
    for l in f.read_text().splitlines():
        if re.match(r'key\s+(114|115|116|582|583|0x247)\s',l):print(l)

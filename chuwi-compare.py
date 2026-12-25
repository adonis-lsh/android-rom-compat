import struct,hashlib
from pathlib import Path
base=Path('cache/chuwi')
v=Path('cache/st03')
u=struct.unpack_from
sha=lambda b:hashlib.sha256(b).hexdigest()
f=(base/'prefix').open('rb')
buf=f.read(150000)
count,table=u('<II',buf,1076)
def part(key):
    for j in range(count):
        pos=table+j*2580
        name=buf[pos+516:pos+1028].decode('utf-16le').split('\0')[0]
        if name!=key:continue
        n,_,_,at=u('<4I',buf,pos+1540)
        f.seek(at)
        b=f.read(n)
        assert len(b)==n
        print(name,at,n,sha(b))
        return b
    raise KeyError(key)
def desc(b):
    assert b[:4]==b'AVB0'
    d,n=u('>QQ',b,96)
    start=256+u('>Q',b,12)[0]+d
    while start < 256+u('>Q',b,12)[0]+d+n:
        tag,size=u('>QQ',b,start)
        block=b[start:start+16+size]
        assert len(block)==16+size
        if tag==1:
            l,s,r=u('>III',block,104)
            print('hashtree',block[180:180+l],u('>Q',block,20)[0],block[180+l+s:180+l+s+r].hex(),sha(block))
            yield block
        start+=16+size
def verify(path,block):
    size=u(">Q",block,20)[0]
    data,tree=u(">II",block,44)
    alg=block[72:104].rstrip(b"\0").decode()
    l,s,r=u(">III",block,104)
    salt=block[180+l:180+l+s]
    expected=block[180+l+s:180+l+s+r]
    print(alg,size,data,tree,s,r)
    assert data==tree==4096 and size%data==0 and r==32 and alg=="sha256"
    with path.open("rb") as source:
        level=b"".join(hashlib.sha256(salt+source.read(data)).digest() for _ in range(size//data))
    while len(level)>r:
        level=b"".join(hashlib.sha256(salt+level[i:i+tree].ljust(tree,b"\0")).digest() for i in range(0,len(level),tree))
    print(path,"computed",level.hex(),"match",level==expected)
for key in ['vendor','odm']:
    path=v/(key+'_a.img')
    with path.open('rb') as stream:
        stream.seek(-64,2)
        ft=stream.read()
        assert ft[:4]==b'AVBf'
        at,n=u('>QQ',ft,20)
        stream.seek(at)
        local=list(desc(stream.read(n)))
    foreign=list(desc(part('vbmeta_'+key+'.img')))
    print(key,'matching descriptors',bool(local) and local==foreign)
    verify(path,foreign[0])
def dtb(b):
    assert b[:8]==b'VNDRBOOT'
    _,page,_,_,ram=u('<5I',b,8)
    hdr,n=u('<II',b,2096)
    p=((hdr+page-1)//page+(ram+page-1)//page)*page
    return b[p:p+n]
a=part('vendor_boot.img')
b=(v/'vendor_boot.img').read_bytes()
print('V39 vendor_boot',sha(b),'identical',a==b)
for x in [a,b]:print('DTB table',len(dtb(x)),sha(dtb(x)))
print('DTB table identical',bool(dtb(a)) and dtb(a)==dtb(b))
raw=dtb(a)
size,at=u('>II',raw,u('>I',raw,20)[0])
(base/'chuwi.dtb').write_bytes(raw[at:at+size])
import re,subprocess
def statuses(path):
    src=subprocess.check_output(['dtc','-q','-q','-I','dtb','-O','dts',path],text=True)
    stack=[]
    result={}
    for line in src.splitlines():
        x=line.strip()
        if x.endswith('{'):stack.append(x[:-2])
        elif x=='};':stack.pop()
        elif x.startswith('status ='):result['/'+ '/'.join(stack[1:])]=x
    return result
left,right=statuses(base/'chuwi.dtb'),statuses(v/'base.dtb')
for node in sorted(left.keys() & right.keys()):
    if left[node]!=right[node]:print(node,left[node],right[node])
boot=part('boot-gki.img')
assert boot.startswith(b'ANDROID!')
print(re.search(rb'Linux version 5[ -~]+',boot)[0].decode()[:72])
from collections import Counter
print(Counter(m[0].decode() for file in (v/'vendor_dlkm').rglob('*.ko') for m in re.finditer(rb'vermagic=[ -~]+',file.read_bytes())))

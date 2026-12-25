"""Sample a public Xiaomi full payload over HTTPS. Supports ext4 with shallow extent trees."""
import sys, urllib.request, urllib.parse, re, struct, functools, hashlib, lzma, bz2
from payload_io import fields, many, check

url=sys.argv[1]
if not re.fullmatch(r'https://cdn\.cnbj1\.fds\.api\.mi-img\.com/xiaoqiang/rom/[a-zA-Z0-9]+/payload_[0-9.]+_[a-f0-9]+\.bin',url):
    raise SystemExit('Expected public Xiaomi full payload URL')
print(url)
received=0
def read(pos,n):
    global received
    if not 0<n<=16*1024*1024 or received+n>64*1024*1024: raise ValueError('range budget')
    end=pos+n-1
    with urllib.request.urlopen(urllib.request.Request(url,headers={'Range':f'bytes={pos}-{end}'}),timeout=35) as r:
        check(r.status,206)
        check(r.headers['Content-Range'].split('/')[0],f'bytes {pos}-{end}')
        raw=r.read(n+1)
    check(len(raw),n)
    received+=n
    print('range',pos,n,hashlib.sha256(raw).hexdigest(),flush=True)
    return raw

magic,version,n,sig=struct.unpack('>4sQQI',read(0,24))
check((magic,version),(b'CrAU',2))
m=read(24,n)
block=dict(fields(m)).get(3,4096)
start=24+n+sig
parts=many(m,13)
print('partitions',[dict(fields(p))[1].decode() for p in parts])
part=next(p for p in parts if dict(fields(p))[1]==b'system')
if 6 in dict(fields(part)): raise ValueError('source image required')
extents=[]
ops=many(part,8)
for i,op in enumerate(ops):
    offset=0
    for ex in many(op,6):
        e=dict(fields(ex))
        extents.append((e[1]*block,(e[1]+e[2])*block,i,offset))
        offset+=e[2]*block
@functools.lru_cache(maxsize=12)
def unpack(i):
    d=dict(fields(ops[i]))
    raw=read(start+d.get(2,0),d[3])
    check(hashlib.sha256(raw).digest(),d[8])
    return {0:bytes,1:bz2.decompress,8:lzma.decompress}[d[1]](raw)
def region(pos,length):
    for lo,hi,i,offset in extents:
        if lo<=pos and pos+length<=hi:
            data=unpack(i)
            j=offset+pos-lo
            check(len(data[j:j+length]),length)
            return data[j:j+length]
    raise ValueError('unsupported extent boundary')
def num(buf,i,n=4): return int.from_bytes(buf[i:i+n],'little')
sb=region(1024,1024)
check(num(sb,56,2),0xef53)
bs=1024<<num(sb,24)
check(bs,4096)
def inode(ino):
    group,index=divmod(ino-1,num(sb,40))
    desc=max(32,num(sb,254,2))
    gd=region(bs+group*desc,desc)
    table=num(gd,8)+((num(gd,40)<<32) if desc>=64 else 0)
    size=num(sb,88,2)
    return region(table*bs+index*size,size)
def content(ino):
    node=inode(ino)
    size=num(node,4)
    if not 0<size<=1024*1024: raise ValueError('file size')
    check(num(node,40,2),0xf30a)
    check(num(node,46,2),0)
    chunks=[]
    for j in range(num(node,42,2)):
        off=52+12*j
        check(num(node,off),len(chunks))
        phys=num(node,off+8)+(num(node,off+6,2)<<32)
        for k in range(num(node,off+4,2)):
            chunks.append(region((phys+k)*bs,bs))
    return b''.join(chunks)[:size]
def directory(ino):
    data=content(ino)
    result={}
    j=0
    while j+8<=len(data):
        length=num(data,j+4,2)
        if length<8: raise ValueError('bad directory')
        result[data[j+8:j+8+data[j+6]]]=num(data,j)
        j+=length
    return result
root=directory(2)
folder=root if b'build.prop' in root else directory(root[b'system'])
props=content(folder[b'build.prop'])
print('build.prop sha256',hashlib.sha256(props).hexdigest())
for line in props.decode().splitlines():
    if line.startswith(('ro.build.version.sdk=','ro.build.version.release=','ro.product.model=','ro.build.fingerprint=','ro.build.date.utc=')):
        print(line)
print('received',received)

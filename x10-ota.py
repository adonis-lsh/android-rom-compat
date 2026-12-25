"""Download X10A 2.11.3 and check all full OTA partitions."""
from pathlib import Path
from collections import Counter
import hashlib, subprocess, struct
from payload_io import fields, many, check, digest, extract

url='https://cdn.cnbj1.fds.api.mi-img.com/xiaoqiang/rom/x10a/payload_2.11.3_0a62c.bin'
root=Path('cache/x10a')
root.mkdir(exist_ok=True,parents=True)
full=root/'payload.bin'
print(url)
if not full.exists():
    tmp=full.with_suffix('.part')
    subprocess.run(['curl','-fsSL','--max-time','600',url,'-o',str(tmp)],check=True)
    tmp.replace(full)
check(full.stat().st_size,812814159)
with full.open('rb') as f:
    md5=hashlib.file_digest(f,'md5').hexdigest()
    print('CDN MD5',md5)
    check(md5,'e38b275dc327d01a38613bb60e80a62c')
digest(full)
with full.open('rb') as f:
    magic,version,n,sig=struct.unpack('>4sQQI',f.read(24))
    check((magic,version),(b'CrAU',2))
    m=f.read(n)
    print(magic,version,n,sig)
parts={}
for part in many(m,13):
    p=dict(fields(part))
    name=p[1].decode()
    if not name.isalnum() or name in parts or 6 in p:
        raise ValueError(name)
    info=dict(fields(p[7]))
    ops=many(part,8)
    kinds=Counter(dict(fields(o))[1] for o in ops)
    print(name,info[1],dict(kinds))
    if set(kinds)-{0,1,8}:
        raise ValueError(kinds)
    parts[name]=(info,ops)
for name in sorted(parts,key=lambda k:parts[k][0][1]):
    info,ops=parts[name]
    dest=root/(name+'.img')
    if dest.exists() and digest(dest)==info[2]:
        continue
    extract(dest,full,24+n+sig,dict(fields(m)).get(3,4096),info,ops)
print('All partition SHA256 values match manifest')

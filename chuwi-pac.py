from bs4 import BeautifulSoup
from pathlib import Path
import subprocess,struct,zlib,zipfile,hashlib
base=Path('cache/chuwi')
for tail in sorted(base.glob('*.tail')):
    i,=zipfile.ZipFile(tail).infolist()
    print(i.filename,i.file_size,i.compress_size,hex(i.CRC),flush=True)
f=next(base.glob('*20240621.html'))
link=BeautifulSoup(f.read_bytes(),'html.parser').select_one('a#downloadButton')['href']
def get(start,n):
    data=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','60','--max-filesize',str(n),'--range',f'{start}-{start+n-1}',link])
    assert len(data)==n,(start,len(data))
    return data
data=get(0,1024*1024)
assert data[:4]==b'PK\x03\x04'
off=30+sum(struct.unpack_from('<HH',data,26))
dec=zlib.decompressobj(-15)
buf=dec.decompress(data[off:],8*1024*1024)
(base/'pac-head').write_bytes(buf)
count,table=struct.unpack_from('<II',buf,1076)
files={}
for j in range(count):
    pos=table+j*2580
    assert struct.unpack_from('<I',buf,pos)[0]==2580
    name=buf[pos+516:pos+1028].decode('utf-16le').split('\0')[0]
    length,_,_,at=struct.unpack_from('<4I',buf,pos+1540)
    if name:files[name]=(at,at+length)
print('PAC',count,files['super.img'],flush=True)
end=files['vbmeta_odm.img'][1]
assert end<300000000
chunk=4*1024**2
with (base/'prefix').open('wb') as out:
    out.write(buf)
    out.write(dec.decompress(dec.unconsumed_tail))
    cursor=len(data)
    while out.tell()<end:
        out.write(dec.decompress(get(cursor,chunk)))
        cursor+=chunk
        print('progress',cursor,out.tell(),flush=True)
print('ZIP prefix length',cursor)

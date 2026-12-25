"""Inspect raw Android super metadata slot 0 and extract selected linear partitions."""
import argparse, hashlib, struct, pathlib
a=argparse.ArgumentParser()
a.add_argument('image',type=pathlib.Path)
a.add_argument('parts',nargs='*')
args=a.parse_args()
def checked(buf,offset):
    end=offset+32
    if hashlib.sha256(buf[:offset]+bytes(32)+buf[end:]).digest()!=buf[offset:end]:
        raise ValueError('bad metadata checksum')
def unpack(fmt,data,start=0):
    return struct.unpack_from('<'+fmt,data,start)
with args.image.open('rb') as f:
    f.seek(4096)
    g=f.read(4096)
    magic,n=unpack('II',g)
    if magic!=0x616c4467 or not 52<=n<=4096: raise ValueError('expected raw super')
    checked(g[:n],8)
    cap,slots,block=unpack('III',g,40)
    f.seek(12288)
    magic,major,minor,n=unpack('IHHI',f.read(12))
    if magic!=0x414c5030 or major!=10 or not 128<=n<=min(cap,4096): raise ValueError('bad header')
    f.seek(12288)
    h=f.read(n)
    checked(h,12)
    size,=unpack('I',h,44)
    if size+n>min(cap,16777216): raise ValueError('oversized table')
    t=f.read(size)
    if hashlib.sha256(t).digest()!=h[48:80]: raise ValueError('bad table checksum')
    print('LP',major,minor,'metadata slots',slots,'logical block',block)
    def table(i,fmt):
        start,count,width=unpack('III',h,80+i*12)
        if width<struct.calcsize('<'+fmt) or start+count*width>len(t): raise ValueError('invalid table')
        return [unpack(fmt,t,start+j*width) for j in range(count)]
    ext=table(1,'QIQI')
    devices=table(3,'QIIQ36sI')
    for d in devices: print('device',d[4].rstrip(b'\0'),d[3])
    need=set(args.parts)
    for name,attr,first,count,group in table(0,'36sIIII'):
        name=name.rstrip(b'\0').decode('ascii')
        if first+count>len(ext): raise ValueError('missing extent')
        runs=ext[first:first+count]
        print(name,sum(r[0]*512 for r in runs),'bytes, extents (offset,length)',[(r[2]*512,r[0]*512) for r in runs])
        if name not in need: continue
        if not name.replace('_','').isalnum() or not count: raise ValueError(name)
        with args.image.with_name(name+'.img').open('xb') as out:
            for sectors,kind,sector,dev in runs:
                if kind or dev or (sector+sectors)*512>min(devices[0][3],args.image.stat().st_size):
                    raise ValueError('expected complete linear extent on device 0')
                f.seek(sector*512)
                left=sectors*512
                while left:
                    data=f.read(min(left,1048576))
                    if not data: raise EOFError
                    out.write(data)
                    left-=len(data)
        need.remove(name)
    if need: raise ValueError(need)

"""Verify public OTA metadata. Optionally download and unpack X08A system."""
import base64, bz2, hashlib, json, lzma, struct, subprocess, sys
from pathlib import Path
from collections import Counter

root = Path('cache/cdn')
root.mkdir(parents=True, exist_ok=True)
source = 'https://raw.githubusercontent.com/azwhikaru/OpenMico_php/3bac0e63362fa29b1d721a7ed1eb073f81369a18/data/firmwares.json'

def get(name, url, *args):
    path = root / name
    if not path.exists():
        tmp = path.with_suffix('.part')
        subprocess.run(['curl','-fsSL','--max-time','300',*args,url,'-o',str(tmp)],check=True)
        tmp.replace(path)
    return path

def fields(data):
    def varint():
        v = 0
        for shift in range(0,70,7):
            c = next(it)
            v |= (c & 127) << shift
            if c < 128:
                return v
        raise ValueError('bad varint')
    from io import BytesIO
    buf = BytesIO(data)
    it = iter(lambda: buf.read(1)[0], None)
    while buf.tell() < len(data):
        k = varint()
        if k % 8 == 0:
            v = varint()
        elif k % 8 == 2:
            n = varint()
            v = buf.read(n)
            if len(v) != n:
                raise ValueError('short field')
        else:
            raise ValueError(k)
        yield k >> 3, v

def many(msg, key):
    return [v for k,v in fields(msg) if k == key]

def check(actual, expected):
    if actual != expected:
        raise ValueError((actual, expected))

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1048576), b''):
            h.update(block)
    print(path, path.stat().st_size, h.hexdigest())
    return h.digest()

def extract(title, full, start, size, info, ops):
    dest = root/f'x08a.{title}.img'
    with full.open('rb') as f, dest.open('wb') as out:
        out.truncate(info[1])
        for op in ops:
            d = dict(fields(op))
            f.seek(start + d.get(2,0))
            raw = f.read(d.get(3,0))
            if d[1] in (6,7):
                continue
            data = {0:bytes,1:bz2.decompress,8:lzma.decompress}[d[1]](raw)
            pos = 0
            for ex in many(op,6):
                e = dict(fields(ex))
                out.seek(e[1]*size)
                n = e[2]*size
                chunk = data[pos:pos+n]
                if chunk.count(0) != n:
                    out.write(chunk)
                pos += n
            check(pos,len(data))
    check(digest(dest),info[2])

print(source)
for row in json.loads(get('fw', source).read_text()):
    url = row['link']
    extra = json.loads(row['extra'])
    print(row['hardware'], row['version'], url)
    name = url.split('/')[-1]
    head = get(name,url,'-r','0-150000','-D',str(root/(name+'.h')),'--max-filesize','2000000').read_bytes()
    headers = (root/(name+'.h')).read_text().lower()
    cr = [l for l in headers.splitlines() if l.startswith('content-range:')][-1]
    print(cr)
    check(cr.split('/')[-1], extra['FILE_SIZE'])
    magic, version, length, sig = struct.unpack('>4sQQI',head[:24])
    check((magic,version),(b'CrAU',2))
    end = 24+length
    check(end,int(extra['METADATA_SIZE']))
    h = hashlib.sha256(head[:end])
    check(h.digest(),base64.b64decode(extra['METADATA_HASH']))
    print('CrAU v2 metadata SHA256 OK', h.hexdigest())
    manifest = head[24:end]
    for part in many(manifest,13):
        p = dict(fields(part))
        title = p[1].decode()
        info = dict(fields(p[7]))
        ops = many(part,8)
        print(title, info[1], 'old_info',6 in p,'op_types',dict(Counter(dict(fields(o))[1] for o in ops)))
        if '--system' in sys.argv and title in ('system','vendor') and row['hardware']=='X08A':
            full = get('x08a.full',url)
            check(digest(full),base64.b64decode(extra['FILE_HASH']))
            extract(title,full,end+sig,dict(fields(manifest)).get(3,4096),info,ops)
